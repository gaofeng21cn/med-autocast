#!/usr/bin/env python3
"""Load VoxCPM2 once and synthesize a private local narration job."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--job", type=Path, required=True)
    args = parser.parse_args()
    job = json.loads(args.job.read_text(encoding="utf-8"))

    runtime_profile = job.get("runtime_profile", {})
    # MPS reads these at initialization, so apply them before importing Torch.
    for key in ("low", "high"):
        ratio = runtime_profile.get(f"mps_{key}_watermark_ratio")
        if ratio is not None:
            os.environ[f"PYTORCH_MPS_{key.upper()}_WATERMARK_RATIO"] = str(float(ratio))
    if runtime_profile.get("normalize", False):
        raise ValueError("Cached VoxCPM generation requires normalize=false")
    started = time.perf_counter()

    import numpy as np
    import soundfile as sf
    import torch
    from voxcpm import VoxCPM

    device = job.get("device") or ("cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu"))
    model = VoxCPM.from_pretrained(
        job["model_root"],
        load_denoiser=bool(runtime_profile.get("load_denoiser", False)),
        optimize=bool(runtime_profile.get("optimize", False)),
        device=device,
    )
    reference = job["reference"]
    prompt_text = (job.get("prompt_text") or "").strip()
    prompt_wav = job.get("prompt_wav_path") or (reference if prompt_text else None)
    direction = job.get("direction", "Professional medical education narration, clear and composed.")
    seed = int(job.get("seed", 1601))
    settings = {
        "cfg_value": float(runtime_profile.get("cfg_value", 2.0)),
        "inference_timesteps": int(runtime_profile.get("inference_timesteps", 10)),
        "max_len": int(runtime_profile.get("max_len", 4096)),
        "retry_badcase": bool(runtime_profile.get("retry_badcase", False)),
    }
    if "retry_badcase_max_times" in runtime_profile:
        settings["retry_badcase_max_times"] = int(runtime_profile["retry_badcase_max_times"])
    if "retry_badcase_ratio_threshold" in runtime_profile:
        settings["retry_badcase_ratio_threshold"] = float(runtime_profile["retry_badcase_ratio_threshold"])

    def sync() -> None:
        if device.startswith("cuda") and torch.cuda.is_available():
            torch.cuda.synchronize()
        elif device.startswith("mps") and hasattr(torch, "mps") and torch.backends.mps.is_available():
            torch.mps.synchronize()

    if prompt_text and prompt_wav:
        prompt_cache = model.tts_model.build_prompt_cache(
            prompt_text=prompt_text,
            prompt_wav_path=prompt_wav,
            reference_wav_path=reference,
        )
    else:
        prompt_cache = model.tts_model.build_prompt_cache(reference_wav_path=reference)
    sync()
    print(json.dumps({"status": "model_and_reference_ready", "reference_encodings": 1,
                      "clone_mode": prompt_cache.get("mode", "reference"),
                      "seconds": round(time.perf_counter() - started, 3),
                      "device": device,
                      "mps_watermarks": {key: os.environ.get(f"PYTORCH_MPS_{key.upper()}_WATERMARK_RATIO")
                                         for key in ("low", "high")}}, ensure_ascii=False), flush=True)

    # Reuse the accelerator memory allocator across this batch; flushing it after each beat
    # did not lower driver memory in the Mac profile and slowed short takes.
    for beat in job["beats"]:
        started = time.perf_counter()
        torch.manual_seed(seed)
        np.random.seed(seed)
        sync()
        model_text = beat.get("model_text", beat.get("text", ""))
        prompt = f"({direction}){model_text}" if direction else model_text
        wav, _, _ = model.tts_model.generate_with_prompt_cache(
            target_text=prompt, prompt_cache=prompt_cache, **settings
        )
        audio = wav.squeeze(0).cpu().numpy()
        if not audio.size or not np.isfinite(audio).all() or np.max(np.abs(audio)) < 1e-6:
            raise ValueError(f"Invalid waveform for {beat['id']}")
        output = Path(beat["output"])
        output.parent.mkdir(parents=True, exist_ok=True)
        sample_rate = int(model.tts_model.sample_rate)
        pitch_shift_ratio = float(job.get("pitch_shift_ratio", 1.0))
        if abs(pitch_shift_ratio - 1.0) > 1e-4:
            raw_out = output.with_name(f".{output.stem}.raw{output.suffix}")
            sf.write(raw_out, audio, sample_rate)
            tempo = 1.0 / pitch_shift_ratio
            filt = f"asetrate={sample_rate}*{pitch_shift_ratio:.8f},aresample={sample_rate},atempo={tempo:.8f}"
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(raw_out), "-af", filt, "-c:a", "pcm_s16le", str(output)],
                check=True,
            )
            raw_out.unlink(missing_ok=True)
        else:
            sf.write(output, audio, sample_rate)
        del wav, audio
        sync()
        print(json.dumps({"beat": beat["id"], "status": "synthesized", "sample_rate": sample_rate,
                          "seconds": round(time.perf_counter() - started, 3)}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
