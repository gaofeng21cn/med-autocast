#!/usr/bin/env python3
"""Persistent lazy-loading VoxCPM2 HTTP daemon with multi-worker CUDA isolation and auto VRAM yield.

Design invariants:
- The FastAPI parent process holds ZERO CUDA memory.
- Up to `--workers N` isolated `voxcpm_worker.py --daemon-worker` subprocesses spawn lazily on demand,
  each owning its own compiled CUDA graphs (`torch.compile` + TorchInductor FX cache) and 8-entry
  `prompt_cache` LRU (0.00s reference reload across episodes/batches).
- Background watchdog (every 15s) automatically unloads idle workers when:
  1) idle >= `--idle-unload-sec` (default 180s), OR
  2) external/gaming GPU VRAM usage (`foreign_vram_mib`) exceeds `--yield-foreign-vram-mib` (default 4096 MiB), OR
  3) GPU temperature >= `--max-temp-c` (default 82°C).
- `POST /unload` immediately releases all idle workers (or `?force=1` kills busy ones too).
- `POST /synthesize-shard?format=tar-flac|tar|json` executes a shard and streams back all produced
  audio in one HTTP response (`tar-flac` uses lossless FLAC for ~40-50% smaller wire payload).
- `POST /gc-runs` triggers TTL + size-cap garbage collection of stale `<runtime_root>/runs/*` dirs.
"""

from __future__ import annotations

import argparse
import asyncio
import concurrent.futures as _cf
import io
import json
import os
import pathlib
import queue
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import threading
import time
import urllib.parse
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, Response
import uvicorn

try:
    import _opl_audio_codec as _audio_codec  # type: ignore
except Exception:
    _audio_codec = None  # type: ignore


def _encode_wav_to_flac_bytes(wav_path: pathlib.Path) -> bytes:
    if _audio_codec is not None:
        return _audio_codec.wav_file_to_flac_bytes(wav_path)
    import soundfile as sf  # type: ignore

    data, sr = sf.read(str(wav_path), dtype="int16")
    buf = io.BytesIO()
    sf.write(buf, data, sr, format="FLAC", subtype="PCM_16")
    return buf.getvalue()

import hashlib

APP = FastAPI(title="opl-voxcpm-daemon", version="1.3.0")
_GPU_TELEMETRY_LOCK = threading.Lock()
_GPU_TELEMETRY_CACHE: dict[str, Any] = {"ts": 0.0, "owned": frozenset(), "data": None}
_HOST_VITALS_LOCK = threading.Lock()
_HOST_VITALS_CACHE: dict[str, Any] = {"ts": 0.0, "data": None}
_MANIFEST_HASH_LOCK = threading.Lock()
_MANIFEST_FILE_CACHE: dict[str, tuple[int, int, str]] = {}

RUNTIME_MANIFEST_FILES: tuple[str, ...] = (
    "voxcpm_worker.py",
    "voxcpm_daemon.py",
    "_opl_audio_codec.py",
    "one_take_continuity.py",
    "chinese_prosody_lexicon.py",
    "narration_text_guard.py",
)


def _fast_file_sha256(path: pathlib.Path) -> str | None:
    try:
        st = path.stat()
    except OSError:
        return None
    key = str(path)
    with _MANIFEST_HASH_LOCK:
        hit = _MANIFEST_FILE_CACHE.get(key)
        if hit is not None and hit[0] == st.st_mtime_ns and hit[1] == st.st_size:
            return hit[2]
    h = hashlib.sha256()
    try:
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                h.update(chunk)
    except OSError:
        return None
    dg = h.hexdigest()
    with _MANIFEST_HASH_LOCK:
        _MANIFEST_FILE_CACHE[key] = (st.st_mtime_ns, st.st_size, dg)
    return dg


def _compute_runtime_manifest(runtime_root: pathlib.Path, worker_py: pathlib.Path) -> dict[str, Any]:
    files_sha: dict[str, str | None] = {}
    search_dirs = [runtime_root, worker_py.parent]
    for fname in RUNTIME_MANIFEST_FILES:
        dg = None
        for d in search_dirs:
            cand = d / fname
            if cand.is_file():
                dg = _fast_file_sha256(cand)
                if dg:
                    break
        files_sha[fname] = dg
    anchors_sha: dict[str, str] = {}
    if runtime_root.is_dir():
        for wp in sorted(runtime_root.glob("*.wav")):
            wdg = _fast_file_sha256(wp)
            if wdg:
                anchors_sha[wp.name] = wdg
    agg = hashlib.sha256(
        json.dumps({"files": files_sha, "anchors": anchors_sha}, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return {
        "runtime_manifest_sha256": agg,
        "runtime_files_sha256": files_sha,
        "anchors_sha256": anchors_sha,
    }


def _is_wsl2_dxg() -> bool:
    if pathlib.Path("/dev/dxg").exists():
        return True
    try:
        return "microsoft" in os.uname().release.lower()
    except AttributeError:
        return False


def _resolve_default_device(requested: str) -> str:
    req = (requested or "auto").strip().lower()
    if req and req != "auto":
        return req
    if sys.platform == "darwin":
        return "mps"
    return "cuda"


def _query_host_vitals(min_interval_sec: float = 15.0) -> dict[str, Any]:
    now_m = time.monotonic()
    with _HOST_VITALS_LOCK:
        cached = _HOST_VITALS_CACHE.get("data")
        if isinstance(cached, dict) and (now_m - float(_HOST_VITALS_CACHE.get("ts") or 0.0)) < min_interval_sec:
            return dict(cached)
    load1 = 0.0
    try:
        load1 = round(os.getloadavg()[0], 2)
    except OSError:
        pass
    mem_tot_gib = 0.0
    mem_used_gib = 0.0
    meminfo = pathlib.Path("/proc/meminfo")
    if meminfo.is_file():
        try:
            kv: dict[str, int] = {}
            for ln in meminfo.read_text(encoding="utf-8").splitlines():
                if ":" in ln:
                    k, rest = ln.split(":", 1)
                    toks = rest.strip().split()
                    if toks and toks[0].isdigit():
                        kv[k.strip()] = int(toks[0])
            tot_kb = kv.get("MemTotal", 0)
            avail_kb = kv.get("MemAvailable", kv.get("MemFree", 0))
            if tot_kb > 0:
                mem_tot_gib = round(tot_kb / (1024.0 * 1024.0), 1)
                mem_used_gib = round(max(0, tot_kb - avail_kb) / (1024.0 * 1024.0), 1)
        except Exception:
            pass
    games: list[str] = []
    idle_sec = 999999
    if _is_wsl2_dxg():
        cache_p = pathlib.Path("/tmp/opl_win_gaming_probe_cache.json")
        now_t = time.time()
        loaded_g = False
        if cache_p.is_file():
            try:
                cdoc = json.loads(cache_p.read_text(encoding="utf-8"))
                if (now_t - float(cdoc.get("ts") or 0.0)) < 60.0:
                    idle_sec = int(cdoc.get("idle_sec", 999999))
                    games = list(cdoc.get("games") or [])
                    loaded_g = True
            except Exception:
                pass
        if not loaded_g:
            tl_exe = pathlib.Path("/mnt/c/Windows/System32/tasklist.exe")
            mk = (
                "cs2.exe", "dota2.exe", "cyberpunk2077.exe", "eldenring.exe",
                "b1-win64-shipping.exe", "genshinimpact.exe", "starrail.exe",
                "zenlesszonezero.exe", "wuthering waves.exe", "valorant-win64-shipping.exe",
                "league of legends.exe", "overwatch.exe", "apex_legends.exe",
                "helldivers2.exe", "baldur", "palworld", "monsterhunter",
                "gtav.exe", "rdr2.exe", "forzahorizon", "tslgame.exe", "cod.exe",
                "pathofexile", "diablo iv.exe", "marvel-win64-shipping.exe",
                "stalker2", "civilizationvii", "kingdomcome", "playnite.fullscreenapp.exe",
            )
            if tl_exe.is_file():
                try:
                    cp_t = subprocess.run([str(tl_exe), "/FO", "CSV", "/NH"], capture_output=True, timeout=2.5, check=False)
                    for ln in cp_t.stdout.decode("utf-8", "ignore").lower().splitlines():
                        ps = ln.split('"')
                        if len(ps) >= 2 and any(g in ps[1] for g in mk):
                            games.append(ps[1])
                except Exception:
                    pass
            try:
                cache_p.write_text(json.dumps({"ts": now_t, "idle_sec": idle_sec, "games": sorted(set(games))[:4]}), encoding="utf-8")
            except Exception:
                pass
    out = {
        "cpu_load1": load1,
        "mem_total_gib": mem_tot_gib,
        "mem_used_gib": mem_used_gib,
        "idle_sec": idle_sec,
        "games": sorted(set(games))[:4],
    }
    with _HOST_VITALS_LOCK:
        _HOST_VITALS_CACHE["ts"] = time.monotonic()
        _HOST_VITALS_CACHE["data"] = dict(out)
    return out


def _query_gpu_telemetry(owned_pids: set[int], *, device: str = "cuda", min_interval_sec: float = 25.0) -> dict[str, Any]:
    if device != "cuda":
        return {
            "gpu_name": "Apple Silicon MPS" if device == "mps" else device.upper(),
            "temp_c": 0,
            "total_vram_mib": 65536 if device == "mps" else 0,
            "used_vram_mib": 0,
            "worker_vram_mib": 0,
            "foreign_vram_mib": 0,
        }
    now_m = time.monotonic()
    owned_key = frozenset(owned_pids)
    with _GPU_TELEMETRY_LOCK:
        cached = _GPU_TELEMETRY_CACHE.get("data")
        age = now_m - float(_GPU_TELEMETRY_CACHE.get("ts") or 0.0)
        eff_ttl = min_interval_sec if owned_pids else max(min_interval_sec, 45.0)
        if isinstance(cached, dict) and age < eff_ttl and _GPU_TELEMETRY_CACHE.get("owned") == owned_key:
            return dict(cached)
    info: dict[str, Any] = {
        "gpu_name": None,
        "temp_c": 0,
        "total_vram_mib": 0,
        "used_vram_mib": 0,
        "worker_vram_mib": 0,
        "foreign_vram_mib": 0,
    }
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,temperature.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
        if r.returncode == 0 and r.stdout.strip():
            parts = [p.strip() for p in r.stdout.splitlines()[0].split(",")]
            info["gpu_name"] = parts[0]
            if len(parts) > 1 and parts[1].replace(".", "", 1).isdigit():
                info["temp_c"] = int(float(parts[1]))
            if len(parts) > 2 and parts[2].replace(".", "", 1).isdigit():
                info["used_vram_mib"] = int(float(parts[2]))
            if len(parts) > 3 and parts[3].replace(".", "", 1).isdigit():
                info["total_vram_mib"] = int(float(parts[3]))
    except Exception:
        return info

    try:
        ra = subprocess.run(
            ["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
        worker_mib = 0
        foreign_mib = 0
        if ra.returncode == 0:
            for ln in ra.stdout.splitlines():
                cols = [c.strip() for c in ln.split(",")]
                if len(cols) < 2 or not cols[0].isdigit():
                    continue
                pid = int(cols[0])
                mem = int(float(cols[1])) if cols[1].replace(".", "", 1).isdigit() else 0
                if pid in owned_pids:
                    worker_mib += mem
                else:
                    foreign_mib += mem
        info["worker_vram_mib"] = worker_mib
        info["foreign_vram_mib"] = foreign_mib
    except Exception:
        info["foreign_vram_mib"] = max(0, info["used_vram_mib"] - info["worker_vram_mib"])
    with _GPU_TELEMETRY_LOCK:
        _GPU_TELEMETRY_CACHE["ts"] = time.monotonic()
        _GPU_TELEMETRY_CACHE["owned"] = owned_key
        _GPU_TELEMETRY_CACHE["data"] = dict(info)
    return info


class WorkerSlot:
    def __init__(self, slot_id: int, proc: subprocess.Popen[str], worker_sha256: str | None = None) -> None:
        self.slot_id = slot_id
        self.proc = proc
        self.worker_sha256 = worker_sha256
        self.busy = False
        self.last_used = time.monotonic()
        self.ready_info: dict[str, Any] = {}
        self.io_lock = threading.Lock()

    @property
    def pid(self) -> int:
        return int(self.proc.pid)

    def alive(self) -> bool:
        return self.proc.poll() is None

    def send_and_recv(self, payload: dict[str, Any], timeout: float) -> dict[str, Any]:
        with self.io_lock:
            if not self.alive() or self.proc.stdin is None or self.proc.stdout is None:
                raise RuntimeError(f"worker slot {self.slot_id} dead")
            self.proc.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
            self.proc.stdin.flush()
            res_q: queue.Queue[str | None] = queue.Queue(maxsize=1)

            def _reader() -> None:
                try:
                    line = self.proc.stdout.readline()  # type: ignore[union-attr]
                    res_q.put(line)
                except Exception:
                    res_q.put(None)

            th = threading.Thread(target=_reader, daemon=True)
            th.start()
            try:
                line = res_q.get(timeout=timeout)
            except queue.Empty as exc:
                raise TimeoutError(f"worker slot {self.slot_id} timed out after {timeout:.0f}s") from exc
            if not line:
                raise RuntimeError(f"worker slot {self.slot_id} EOF")
            return json.loads(line)

    def terminate(self, grace_sec: float = 2.5) -> None:
        if not self.alive():
            return
        try:
            if self.proc.stdin and not self.proc.stdin.closed:
                self.proc.stdin.write(json.dumps({"cmd": "shutdown"}) + "\n")
                self.proc.stdin.flush()
        except Exception:
            pass
        try:
            self.proc.wait(timeout=grace_sec)
            return
        except subprocess.TimeoutExpired:
            pass
        try:
            os.killpg(os.getpgid(self.proc.pid), signal.SIGTERM)
        except Exception:
            try:
                self.proc.terminate()
            except Exception:
                pass
        try:
            self.proc.wait(timeout=2.0)
            return
        except subprocess.TimeoutExpired:
            pass
        try:
            os.killpg(os.getpgid(self.proc.pid), signal.SIGKILL)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass
        try:
            self.proc.wait(timeout=2.0)
        except Exception:
            pass


class WorkerPool:
    def __init__(
        self,
        *,
        runtime_root: pathlib.Path,
        model_root: pathlib.Path,
        max_workers: int,
        optimize: bool,
        idle_unload_sec: float,
        max_temp_c: int,
        yield_foreign_vram_mib: int,
        reject_foreign_vram_mib: int,
        runs_ttl_hours: float = 24.0,
        runs_max_gib: float = 4.0,
        device: str = "cuda",
        worker_py: pathlib.Path | None = None,
    ) -> None:
        self.runtime_root = runtime_root
        self.model_root = model_root
        self.device = _resolve_default_device(device)
        self.worker_py = (worker_py or (runtime_root / "voxcpm_worker.py")).resolve()
        self.venv_py = runtime_root / ".venv/bin/python"
        self.max_workers = max(1, int(max_workers))
        self.optimize = bool(optimize)
        self.idle_unload_sec = float(idle_unload_sec)
        self.max_temp_c = int(max_temp_c)
        self.yield_foreign_vram_mib = int(yield_foreign_vram_mib)
        self.reject_foreign_vram_mib = int(reject_foreign_vram_mib)
        self.runs_ttl_hours = float(runs_ttl_hours)
        self.runs_max_gib = float(runs_max_gib)

        self._lock = threading.Lock()
        self._cond = threading.Condition(self._lock)
        self._slots: list[WorkerSlot] = []
        self._next_slot_id = 0
        self._last_activity = time.monotonic()
        self._active_run_dirs: dict[str, int] = {}
        self._last_gc_at = 0.0
        self._last_gc_report: dict[str, Any] = {"reclaimed_mib": 0.0, "removed_dirs": 0}
        self._stop = threading.Event()
        self._watchdog = threading.Thread(target=self._watchdog_loop, name="voxcpm-watchdog", daemon=True)
        self._watchdog.start()

    def mark_run_dirs_active(self, dirs: set[str]) -> None:
        if not dirs:
            return
        with self._lock:
            for d in dirs:
                self._active_run_dirs[d] = self._active_run_dirs.get(d, 0) + 1

    def unmark_run_dirs_active(self, dirs: set[str]) -> None:
        if not dirs:
            return
        with self._lock:
            for d in dirs:
                cnt = self._active_run_dirs.get(d, 0) - 1
                if cnt <= 0:
                    self._active_run_dirs.pop(d, None)
                else:
                    self._active_run_dirs[d] = cnt

    def gc_runs_dir(self, *, grace_sec: float = 1800.0) -> dict[str, Any]:
        runs_root = self.runtime_root / "runs"
        if not runs_root.is_dir():
            report = {"ok": True, "removed_dirs": 0, "reclaimed_mib": 0.0, "remaining_mib": 0.0}
            self._last_gc_report = report
            return report
        now_ts = time.time()
        ttl_sec = max(0.0, self.runs_ttl_hours * 3600.0)
        cap_bytes = max(0, int(self.runs_max_gib * (1024**3)))
        target_bytes = int(cap_bytes * 0.80)
        with self._lock:
            active_names = {pathlib.Path(d).name for d in self._active_run_dirs}
        entries: list[tuple[pathlib.Path, int, float, bool]] = []
        for child in runs_root.iterdir():
            if not child.is_dir() or child.is_symlink():
                continue
            newest_mtime = 0.0
            total_sz = 0
            try:
                newest_mtime = child.stat().st_mtime
                for root_s, _dirs, files in os.walk(child):
                    for fn in files:
                        fp = os.path.join(root_s, fn)
                        try:
                            st = os.stat(fp)
                            total_sz += st.st_size
                            if st.st_mtime > newest_mtime:
                                newest_mtime = st.st_mtime
                        except OSError:
                            continue
            except OSError:
                continue
            protected = (child.name in active_names) or ((now_ts - newest_mtime) < grace_sec)
            entries.append((child, total_sz, newest_mtime, protected))

        removed = 0
        reclaimed = 0
        kept: list[tuple[pathlib.Path, int, float, bool]] = []
        for child, sz, mt, protected in entries:
            if not protected and ttl_sec > 0 and (now_ts - mt) >= ttl_sec:
                try:
                    shutil.rmtree(child)
                    removed += 1
                    reclaimed += sz
                    continue
                except OSError:
                    pass
            kept.append((child, sz, mt, protected))

        remaining = sum(sz for _, sz, _, _ in kept)
        if cap_bytes > 0 and remaining > cap_bytes:
            kept.sort(key=lambda item: item[2])
            for child, sz, _mt, protected in kept:
                if remaining <= target_bytes:
                    break
                if protected:
                    continue
                try:
                    shutil.rmtree(child)
                    removed += 1
                    reclaimed += sz
                    remaining = max(0, remaining - sz)
                except OSError:
                    pass

        report = {
            "ok": True,
            "removed_dirs": removed,
            "reclaimed_mib": round(reclaimed / (1024**2), 2),
            "remaining_mib": round(remaining / (1024**2), 2),
            "ttl_hours": self.runs_ttl_hours,
            "max_gib": self.runs_max_gib,
        }
        self._last_gc_report = report
        return report

    def _owned_pids_locked(self) -> set[int]:
        return {s.pid for s in self._slots if s.alive()}

    def _prune_dead_locked(self) -> None:
        self._slots = [s for s in self._slots if s.alive()]

    def _spawn_worker_locked(self) -> WorkerSlot:
        env = dict(os.environ)
        cache_dir = pathlib.Path(env.get("TORCHINDUCTOR_CACHE_DIR") or (pathlib.Path.home() / ".cache/opl_voxcpm_inductor"))
        cache_dir.mkdir(parents=True, exist_ok=True)
        env.setdefault("TORCHINDUCTOR_FX_GRAPH_CACHE", "1")
        env.setdefault("TORCHINDUCTOR_AUTOGRAD_CACHE", "1")
        env.setdefault("TORCHINDUCTOR_CACHE_DIR", str(cache_dir))
        env.setdefault("TRITON_DEFAULT_FP_FUSION", "1")
        env.setdefault("TORCHINDUCTOR_COMPILE_THREADS", "1")
        env.setdefault("OMP_NUM_THREADS", "4")
        env.setdefault("MKL_NUM_THREADS", "4")
        if _is_wsl2_dxg():
            env.setdefault("TORCHINDUCTOR_CUDAGRAPHS", "0")
        env.setdefault("PYTHONDONTWRITEBYTECODE", "1")
        env.setdefault("PYTHONUNBUFFERED", "1")

        slot_id = self._next_slot_id
        self._next_slot_id += 1
        cmd = [
            str(self.venv_py),
            "-u",
            str(self.worker_py),
            "--daemon-worker",
            "--model-root",
            str(self.model_root),
            "--device",
            self.device,
            "--optimize",
            "1" if self.optimize else "0",
        ]
        w_sha = _fast_file_sha256(self.worker_py)
        log_path = pathlib.Path(f"/tmp/opl-voxcpm-worker-{slot_id}.log")
        log_fh = open(log_path, "ab", buffering=0)
        proc = subprocess.Popen(
            cmd,
            cwd=str(self.runtime_root),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=log_fh,
            text=True,
            encoding="utf-8",
            env=env,
            start_new_session=True,
            bufsize=1,
        )
        log_fh.close()
        slot = WorkerSlot(slot_id, proc, worker_sha256=w_sha)
        return slot

    def _wait_ready(self, slot: WorkerSlot, timeout: float = 180.0) -> None:
        res_q: queue.Queue[str | None] = queue.Queue(maxsize=1)

        def _read_first() -> None:
            try:
                res_q.put(slot.proc.stdout.readline())  # type: ignore[union-attr]
            except Exception:
                res_q.put(None)

        th = threading.Thread(target=_read_first, daemon=True)
        th.start()
        try:
            line = res_q.get(timeout=timeout)
        except queue.Empty as exc:
            slot.terminate(grace_sec=1.0)
            raise RuntimeError(f"voxcpm worker slot {slot.slot_id} init timed out after {timeout:.0f}s") from exc
        if not line:
            slot.terminate(grace_sec=1.0)
            raise RuntimeError(f"voxcpm worker slot {slot.slot_id} exited before ready")
        doc = json.loads(line)
        if doc.get("event") != "ready":
            slot.terminate(grace_sec=1.0)
            raise RuntimeError(f"voxcpm worker slot {slot.slot_id} unexpected init frame: {doc}")
        slot.ready_info = doc

    def acquire_slot(self, wait_timeout: float = 3600.0) -> tuple[WorkerSlot, bool]:
        """Acquire an idle worker (spawning lazily up to `max_workers`). Returns `(slot, newly_spawned)`."""
        deadline = time.monotonic() + wait_timeout
        spawn_slot: WorkerSlot | None = None
        cur_w_sha = _fast_file_sha256(self.worker_py)
        stale_to_kill: list[WorkerSlot] = []
        with self._cond:
            for s in list(self._slots):
                if not s.busy and cur_w_sha and s.worker_sha256 and s.worker_sha256 != cur_w_sha:
                    stale_to_kill.append(s)
                    self._slots.remove(s)
        for s in stale_to_kill:
            s.terminate(grace_sec=1.0)
        with self._cond:
            while True:
                self._prune_dead_locked()
                for s in self._slots:
                    if not s.busy:
                        s.busy = True
                        self._last_activity = time.monotonic()
                        return s, False
                if len(self._slots) < self.max_workers:
                    spawn_slot = self._spawn_worker_locked()
                    spawn_slot.busy = True
                    self._slots.append(spawn_slot)
                    self._last_activity = time.monotonic()
                    break
                rem = deadline - time.monotonic()
                if rem <= 0:
                    raise TimeoutError("All VoxCPM2 daemon workers busy until timeout")
                self._cond.wait(timeout=min(1.0, rem))

        assert spawn_slot is not None
        try:
            self._wait_ready(spawn_slot)
            return spawn_slot, True
        except Exception:
            with self._cond:
                self._slots = [s for s in self._slots if s is not spawn_slot]
                self._cond.notify_all()
            raise

    def release_slot(self, slot: WorkerSlot, *, failed: bool = False) -> None:
        if failed:
            slot.terminate(grace_sec=1.0)
        with self._cond:
            if failed or not slot.alive():
                self._slots = [s for s in self._slots if s is not slot]
            else:
                slot.busy = False
                slot.last_used = time.monotonic()
            self._last_activity = time.monotonic()
            self._cond.notify_all()

    def unload(self, *, force: bool = False) -> dict[str, Any]:
        to_kill: list[WorkerSlot] = []
        with self._cond:
            self._prune_dead_locked()
            keep: list[WorkerSlot] = []
            for s in self._slots:
                if force or not s.busy:
                    to_kill.append(s)
                else:
                    keep.append(s)
            self._slots = keep
            self._cond.notify_all()
        for s in to_kill:
            s.terminate()
        return {"unloaded": len(to_kill), "killed_pids": [s.pid for s in to_kill], "remaining": len(self._slots)}

    def health_snapshot(self) -> dict[str, Any]:
        with self._lock:
            self._prune_dead_locked()
            owned = self._owned_pids_locked()
            loaded = len(self._slots)
            busy = sum(1 for s in self._slots if s.busy)
            idle_s = max(0.0, time.monotonic() - self._last_activity)
        gpu = _query_gpu_telemetry(owned, device=self.device)
        vitals = _query_host_vitals()
        manifest = _compute_runtime_manifest(self.runtime_root, self.worker_py)
        return {
            "ok": True,
            "version": "1.3.0",
            "host": socket.gethostname(),
            "device": self.device,
            "workers_max": self.max_workers,
            "workers_loaded": loaded,
            "workers_busy": busy,
            "worker_pids": sorted(owned),
            "optimize": self.optimize,
            "idle_seconds": round(idle_s, 1),
            "idle_unload_sec": self.idle_unload_sec,
            "formats": ["json", "tar", "tar-flac"],
            "runs_gc": {
                "ttl_hours": self.runs_ttl_hours,
                "max_gib": self.runs_max_gib,
                **self._last_gc_report,
            },
            **manifest,
            **vitals,
            **gpu,
        }

    def _watchdog_loop(self) -> None:
        start_mono = time.monotonic()
        while not self._stop.wait(15.0):
            try:
                now_mono = time.monotonic()
                if (self._last_gc_at == 0.0 and (now_mono - start_mono) >= 30.0) or (now_mono - self._last_gc_at) >= 600.0:
                    self._last_gc_at = now_mono
                    rep = self.gc_runs_dir()
                    if rep.get("removed_dirs"):
                        print(f"[voxcpm-daemon gc] removed={rep['removed_dirs']} reclaimed={rep['reclaimed_mib']} MiB", flush=True)
                with self._lock:
                    self._prune_dead_locked()
                    if not self._slots:
                        continue
                    owned = self._owned_pids_locked()
                    any_busy = any(s.busy for s in self._slots)
                    idle_s = now_mono - self._last_activity
                if any_busy:
                    continue
                if idle_s >= self.idle_unload_sec:
                    print(f"[voxcpm-daemon watchdog] idle {idle_s:.0f}s >= {self.idle_unload_sec:.0f}s; unloading VRAM", flush=True)
                    self.unload(force=False)
                    continue
                gpu = _query_gpu_telemetry(owned, device=self.device)
                if int(gpu.get("foreign_vram_mib") or 0) > self.yield_foreign_vram_mib:
                    print(f"[voxcpm-daemon watchdog] foreign VRAM {gpu['foreign_vram_mib']} MiB > {self.yield_foreign_vram_mib}; yielding GPU", flush=True)
                    self.unload(force=False)
                    continue
                if int(gpu.get("temp_c") or 0) >= self.max_temp_c:
                    print(f"[voxcpm-daemon watchdog] GPU temp {gpu['temp_c']}C >= {self.max_temp_c}C; cooling unload", flush=True)
                    self.unload(force=False)
            except Exception as exc:
                print(f"[voxcpm-daemon watchdog] warn: {exc!r}", flush=True)

    def shutdown(self) -> None:
        self._stop.set()
        self.unload(force=True)


POOL: WorkerPool | None = None


@APP.get("/healthz")
def healthz() -> JSONResponse:
    assert POOL is not None
    return JSONResponse(POOL.health_snapshot())


@APP.post("/unload")
def unload_endpoint(force: int = Query(default=0)) -> JSONResponse:
    assert POOL is not None
    res = POOL.unload(force=bool(force))
    return JSONResponse({"ok": True, **res})


@APP.post("/gc-runs")
def gc_runs_endpoint(grace_sec: float = Query(default=1800.0)) -> JSONResponse:
    assert POOL is not None
    return JSONResponse(POOL.gc_runs_dir(grace_sec=max(0.0, grace_sec)))


@APP.post("/synthesize-shard")
async def synthesize_shard(request: Request, format: str = Query(default="json")) -> Response:
    assert POOL is not None
    job = await request.json()
    if not isinstance(job, dict) or not job.get("beats"):
        raise HTTPException(status_code=400, detail="missing beats")
    return await asyncio.to_thread(_synthesize_shard_sync, job, format)


def _synthesize_shard_sync(job: dict[str, Any], format: str) -> Response:
    assert POOL is not None

    # Safety check before spawning or dispatching onto GPU
    snap = POOL.health_snapshot()
    if int(snap.get("temp_c") or 0) >= POOL.max_temp_c:
        raise HTTPException(status_code=503, detail=f"gpu_temp_high({snap['temp_c']}C)")
    if int(snap.get("foreign_vram_mib") or 0) > POOL.reject_foreign_vram_mib:
        raise HTTPException(status_code=503, detail=f"foreign_vram_busy({snap['foreign_vram_mib']}MiB)")

    # Resolve model_root / reference defaults onto daemon's local runtime_root
    job["device"] = POOL.device
    job.setdefault("runtime_root", str(POOL.runtime_root))
    job.setdefault("model_root", str(POOL.model_root))
    rt_prof = dict(job.get("runtime_profile") or {})
    rt_prof["optimize"] = POOL.optimize
    job["runtime_profile"] = rt_prof

    active_dirs: set[str] = set()
    for beat in job.get("beats") or []:
        if isinstance(beat, dict) and beat.get("output"):
            active_dirs.add(str(pathlib.Path(str(beat["output"])).parent))
    POOL.mark_run_dirs_active(active_dirs)

    slot, spawned = POOL.acquire_slot()
    failed = False
    t0 = time.perf_counter()
    try:
        req_id = uuid.uuid4().hex[:12]
        resp = slot.send_and_recv({"cmd": "synthesize", "req_id": req_id, "job": job}, timeout=3600.0)
        receipt = resp.get("receipt") or {"ok": False, "error": f"bad_worker_resp:{resp}"}
        if not receipt.get("ok"):
            raise HTTPException(status_code=500, detail=str(receipt.get("error") or "synthesis_failed"))
        receipt["worker_slot"] = slot.slot_id
        receipt["worker_spawned"] = spawned
        receipt["wall_seconds"] = round(time.perf_counter() - t0, 3)

        fmt_low = format.lower().strip()
        if fmt_low in ("tar", "tar-flac"):
            out_paths = [pathlib.Path(p) for p in (receipt.get("outputs") or []) if pathlib.Path(p).is_file()]
            raw_wav_bytes = sum(fp.stat().st_size for fp in out_paths)
            buf = io.BytesIO()
            audio_codec = "wav"
            if fmt_low == "tar-flac":
                def _enc_one(fp: pathlib.Path) -> tuple[str, bytes, bool]:
                    try:
                        return f"{fp.stem}.flac", _encode_wav_to_flac_bytes(fp), True
                    except Exception:
                        return fp.name, fp.read_bytes(), False

                with _cf.ThreadPoolExecutor(max_workers=min(4, max(1, len(out_paths)))) as enc_pool:
                    encoded_items = list(enc_pool.map(_enc_one, out_paths))
                if encoded_items and all(ok_flac for _, _, ok_flac in encoded_items):
                    audio_codec = "flac"
                with tarfile.open(fileobj=buf, mode="w") as tf:
                    for arc_name, payload_bytes, _ in encoded_items:
                        info = tarfile.TarInfo(name=arc_name)
                        info.size = len(payload_bytes)
                        info.mtime = int(time.time())
                        tf.addfile(info, io.BytesIO(payload_bytes))
            else:
                with tarfile.open(fileobj=buf, mode="w") as tf:
                    for fp in out_paths:
                        tf.add(fp, arcname=fp.name)
            wire_bytes = buf.getvalue()
            compact_receipt = {k: v for k, v in receipt.items() if k not in ("outputs", "beats")}
            compact_receipt["audio_codec"] = audio_codec
            compact_receipt["raw_wav_bytes"] = raw_wav_bytes
            compact_receipt["wire_bytes"] = len(wire_bytes)
            hdr_val = urllib.parse.quote(json.dumps(compact_receipt, ensure_ascii=False))
            return Response(
                content=wire_bytes,
                media_type="application/x-tar",
                headers={"X-Opl-Voxcpm-Receipt": hdr_val},
            )
        return JSONResponse(receipt)
    except HTTPException:
        raise
    except Exception as exc:
        failed = True
        raise HTTPException(status_code=500, detail=repr(exc)) from exc
    finally:
        POOL.unmark_run_dirs_active(active_dirs)
        POOL.release_slot(slot, failed=failed)


def main() -> None:
    global POOL
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=18940)
    ap.add_argument("--runtime-root", type=pathlib.Path, default=pathlib.Path.home() / "ai/voxcpm-remote")
    ap.add_argument("--model-root", type=pathlib.Path, default=None)
    ap.add_argument("--worker-py", type=pathlib.Path, default=None)
    ap.add_argument("--device", default=os.environ.get("OPL_VOXCPM_DEVICE", "auto"))
    default_w = "1" if (_is_wsl2_dxg() or sys.platform == "darwin") else "2"
    default_opt = "0" if sys.platform == "darwin" else "1"
    ap.add_argument("--workers", type=int, default=int(os.environ.get("OPL_VOXCPM_WORKERS", default_w)))
    ap.add_argument("--optimize", type=int, default=int(os.environ.get("OPL_VOXCPM_OPTIMIZE", default_opt)))
    ap.add_argument("--idle-unload-sec", type=float, default=float(os.environ.get("OPL_VOXCPM_IDLE_UNLOAD_SEC", "180")))
    ap.add_argument("--max-temp-c", type=int, default=82)
    ap.add_argument("--yield-foreign-vram-mib", type=int, default=4096)
    ap.add_argument("--reject-foreign-vram-mib", type=int, default=6144)
    ap.add_argument("--runs-ttl-hours", type=float, default=float(os.environ.get("OPL_VOXCPM_RUNS_TTL_HOURS", "24")))
    ap.add_argument("--runs-max-gib", type=float, default=float(os.environ.get("OPL_VOXCPM_RUNS_MAX_GIB", "4.0")))
    args = ap.parse_args()

    eff_workers = args.workers
    eff_opt = bool(args.optimize)
    if _is_wsl2_dxg():
        if eff_workers > 1 and os.environ.get("OPL_VOXCPM_ALLOW_MULTI_WORKER_WSL", "0").strip() != "1":
            print(f"[voxcpm-daemon] WSL2 /dev/dxg detected: clamping workers {eff_workers} -> 1 to prevent WDDM FECS multi-context deadlock", flush=True)
            eff_workers = 1

    rt_root = args.runtime_root.resolve()
    m_root = args.model_root.resolve() if args.model_root else (rt_root / "models/VoxCPM2")
    w_py = args.worker_py.resolve() if args.worker_py else (
        (rt_root / "voxcpm_worker.py") if (rt_root / "voxcpm_worker.py").is_file() else pathlib.Path(__file__).with_name("voxcpm_worker.py")
    )
    POOL = WorkerPool(
        runtime_root=rt_root,
        model_root=m_root,
        max_workers=eff_workers,
        optimize=eff_opt,
        idle_unload_sec=args.idle_unload_sec,
        max_temp_c=args.max_temp_c,
        yield_foreign_vram_mib=args.yield_foreign_vram_mib,
        reject_foreign_vram_mib=args.reject_foreign_vram_mib,
        runs_ttl_hours=args.runs_ttl_hours,
        runs_max_gib=args.runs_max_gib,
        device=args.device,
        worker_py=w_py,
    )

    def _on_term(signum: int, _frame: Any) -> None:
        if POOL is not None:
            POOL.shutdown()
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, _on_term)
    signal.signal(signal.SIGINT, _on_term)

    try:
        uvicorn.run(APP, host=args.host, port=args.port, log_level="warning")
    finally:
        if POOL is not None:
            POOL.shutdown()


if __name__ == "__main__":
    main()
