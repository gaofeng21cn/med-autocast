#!/usr/bin/env python3
"""Regression and concurrency tests for 4-thread parallel align+mix and ASR cue micro-overlap clamping."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "runtime/workbench/scripts"))

import batch_align_mix as bam  # noqa: E402
import paper_project as pp  # noqa: E402


class BatchAlignMixRegressionTests(unittest.TestCase):
    def test_clamp_cue_micro_overlaps_clamps_asr_jitter_and_preserves_strict_reject_for_real_overlap(self) -> None:
        cues = [
            {"start": 0.0, "end": 2.48, "text": "第一句"},
            {"start": 2.40, "end": 5.10, "text": "第二句"},  # 80ms micro-overlap <= 150ms
            {"start": 5.10, "end": 7.60, "text": "第三句"},
        ]
        clamped = pp.clamp_cue_micro_overlaps(cues, max_overlap=0.15)
        self.assertEqual(clamped, 1)
        self.assertEqual(cues[0]["end"], 2.4)

        severe = [
            {"start": 0.0, "end": 3.00, "text": "真实重叠"},
            {"start": 2.50, "end": 5.00, "text": "超过150ms不得掩盖"},
        ]
        self.assertEqual(pp.clamp_cue_micro_overlaps(severe, max_overlap=0.15), 0)
        self.assertEqual(severe[0]["end"], 3.0)

    def test_4thread_parallel_batch_deduplicates_targets_clamps_cues_and_resumes_idempotently(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp).resolve()
            projects: list[Path] = []
            for idx in range(4):
                p = ws / f"productions/s/ep{idx:02d}/v1"
                (p / "audio/alignment").mkdir(parents=True)
                (p / "audio/narration-normalized.wav").write_bytes(f"voice-{idx}".encode("utf-8"))
                (p / "score.json").write_text(
                    json.dumps({"duration": 10.0, "shots": [{"id": "S01", "start": 0.0, "end": 10.0}], "cues": []}),
                    encoding="utf-8",
                )
                (p / "project.json").write_text(
                    json.dumps({
                        "schema": "paper_project/v1",
                        "series_id": "s",
                        "episode_id": f"ep{idx:02d}",
                        "voice": "audio/narration-normalized.wav",
                        "score": "score.json",
                        "audio": "audio.wav",
                    }),
                    encoding="utf-8",
                )
                projects.append(p)

            active_threads = 0
            peak_threads = 0
            call_counts: dict[str, int] = {}
            guard = threading.Lock()

            def fake_runner(_ws: Path, proj: Path, subcmd: list[str], _timeout: int) -> dict:
                nonlocal active_threads, peak_threads
                cmd = subcmd[0]
                with guard:
                    active_threads += 1
                    peak_threads = max(peak_threads, active_threads)
                    call_counts[f"{proj.parent.name}:{cmd}"] = call_counts.get(f"{proj.parent.name}:{cmd}", 0) + 1
                try:
                    time.sleep(0.03)
                    v_sha = hashlib.sha256((proj / "audio/narration-normalized.wav").read_bytes()).hexdigest()
                    if cmd == "align":
                        bam.write_json_atomic(
                            proj / "audio/alignment/cues.proposed.json",
                            {
                                "voice_sha256": v_sha,
                                "cues": [
                                    {"start": 0.0, "end": 3.09, "text": "前句"},
                                    {"start": 3.00, "end": 6.20, "text": "后句"},
                                ],
                            },
                        )
                        return {"status": "proposed"}
                    if cmd == "retime":
                        return {"status": "retimed"}
                    if cmd == "captions":
                        args_ns = type(
                            "Args",
                            (),
                            {
                                "workspace": _ws,
                                "project": proj,
                                "cues": Path(subcmd[subcmd.index("--cues") + 1]),
                                "clamp_micro_overlap": float(subcmd[subcmd.index("--clamp-micro-overlap") + 1]),
                                "sync_captions_json": "--sync-captions-json" in subcmd,
                            },
                        )()
                        return pp.captions(args_ns)
                    if cmd == "mix":
                        (proj / "audio.wav").write_bytes(b"mixed-wav-" + proj.parent.name.encode("utf-8"))
                        s_sha = hashlib.sha256((proj / "score.json").read_bytes()).hexdigest()
                        a_sha = hashlib.sha256((proj / "audio.wav").read_bytes()).hexdigest()
                        bam.write_json_atomic(
                            proj / "audio/mix-receipt.json",
                            {"voice_sha256": v_sha, "score_sha256": s_sha, "audio_sha256": a_sha},
                        )
                        return {"status": "mixed", "audio": str(proj / "audio.wav")}
                    raise AssertionError(f"unexpected subcmd: {subcmd}")
                finally:
                    with guard:
                        active_threads -= 1

            summary_path = ws / "work/batch_summary.json"
            # Pass duplicate project paths intentionally to verify SM-R2 deduplication
            first = bam.run_batch_align_mix(
                ws,
                projects + [projects[0], projects[2]],
                workers=4,
                summary_output=summary_path,
                cli_runner=fake_runner,
            )
            self.assertEqual(first["status"], "complete")
            self.assertEqual(first["total_count"], 4)
            self.assertEqual(first["completed_count"], 4)
            self.assertEqual(first["skipped_count"], 0)
            self.assertEqual(first["failed_count"], 0)
            self.assertEqual(first["clamped_cues_total"], 4)
            self.assertGreaterEqual(peak_threads, 2, "4-worker pool must execute episodes concurrently")
            for idx in range(4):
                self.assertEqual(call_counts[f"ep{idx:02d}:align"], 1)
                self.assertTrue((projects[idx] / "captions.json").is_file())

            # Second run must skip all 4 verified episodes with zero subprocess re-invocations (SM-R4 idempotent resume)
            second = bam.run_batch_align_mix(
                ws,
                projects,
                workers=4,
                summary_output=summary_path,
                cli_runner=fake_runner,
            )
            self.assertEqual(second["completed_count"], 0)
            self.assertEqual(second["skipped_count"], 4)
            for idx in range(4):
                self.assertEqual(call_counts[f"ep{idx:02d}:align"], 1)


if __name__ == "__main__":
    unittest.main()
