#!/usr/bin/env python3
"""Pre-synthesis text/prosody guard and post-alignment acoustic audit for Chinese medical narration."""

from __future__ import annotations

import argparse
import array
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

ANNOTATION_RE = re.compile(r"<([^<>|]+)\|([^<>|]+)>")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
DOUBLE_PUNCT_RE = re.compile(r"([。！？；：，])\s*[。！？；：，]|、、")
DANGLING_ORDINAL_END_RE = re.compile(r"[：；，。]?\s*第[一二三四五六七八九十两\d]+[。！？]$")
COND_OPEN_END_RE = re.compile(r"(如果|若|哪怕|一旦|只要|虽然|即使|当)[^。！？]{2,}[。]$")
CLAUSE_CONT_START_RE = re.compile(
    r"^(或者|或是|也要|也会|也能|还要|就会|才能|而是|而且|否则|以免)"
)
CLAUSE_SOFT_CONT_RE = re.compile(r"^(一旦|千万别|要防|说明|提示|再|更|并)")
MIXED_ORDINAL_RE = re.compile(r"；\s*第[二三四五六七八九十]")
UNANNOTATED_ASCII_RE = re.compile(r"[A-Za-z]+")
UNANNOTATED_DIGIT_RE = re.compile(r"\d+")


def zh_len(text: str) -> int:
    return len(CJK_RE.findall(text))


def strip_annotations(text: str) -> str:
    return ANNOTATION_RE.sub(lambda m: m.group(1), text)


def mask_annotated_spans(text: str) -> str:
    return ANNOTATION_RE.sub("", text)


def validate_narration_beats(
    beats: list[dict[str, Any]],
    *,
    normalize: bool = False,
) -> dict[str, Any]:
    """Validate narration beats for broken splits, typo punctuation, and unnormalized tokens.

    Errors represent structural defects that directly degrade TTS prosody or cause
    hallucinated tail syllables and should block synthesis before loading heavy models.
    Warnings highlight long unpunctuated clauses or over-fragmented episodes.
    """
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if not isinstance(beats, list) or not beats:
        return {
            "errors": [{"beat": None, "code": "empty_beats", "message": "旁白声段列表为空"}],
            "warnings": [],
            "stats": {"beats": 0, "avg_zh": 0.0},
        }

    zh_counts: list[int] = []
    clause_lengths: list[int] = []

    for idx, beat in enumerate(beats):
        bid = str(beat.get("id") or f"B{idx + 1:02d}")
        raw_text = str(beat.get("text") or "").strip()
        tts = str(beat.get("tts_text", raw_text)).strip()
        if not raw_text:
            errors.append({"beat": bid, "code": "empty_text", "message": f"{bid} 旁白正文为空"})
            continue

        zlen = zh_len(raw_text)
        zh_counts.append(zlen)

        # 1. Double or malformed Chinese punctuation (e.g. `。。`, `？？`, `，。`)
        m_dp = DOUBLE_PUNCT_RE.search(raw_text)
        if m_dp:
            errors.append({
                "beat": bid,
                "code": "double_punctuation",
                "snippet": m_dp.group(0),
                "message": f"{bid} 存在重复或畸形标点 {m_dp.group(0)!r}，易诱发模型尾音幻觉停顿",
            })

        # 2. Dangling ordinal number trapped at the end of a beat (`：第一。`, `；第二。`)
        m_ord = DANGLING_ORDINAL_END_RE.search(raw_text)
        if m_ord and not re.search(r"(永远|排|拿|得|占|列|居|稳居|位居)第[一二三四五六七八九十两\d]+[。！？]$", raw_text):
            errors.append({
                "beat": bid,
                "code": "dangling_ordinal_end",
                "snippet": m_ord.group(0),
                "message": f"{bid} 句尾残留悬空序号 {m_ord.group(0)!r}，严禁把列举序号切在声段末尾",
            })

        # 2b. tts_text must reduce back to the exact editorial text after stripping <词|拼音>
        if strip_annotations(tts) != raw_text:
            errors.append({
                "beat": bid,
                "code": "tts_text_mismatch",
                "snippet": tts[:60],
                "message": f"{bid} 的 tts_text 去掉 <词|拼音> 注音后与正文 text 不一致；请保留同一正文并使用 <词|拼音> 标注读音",
            })

        # 3. Unannotated digits/ASCII inside Chinese text when normalize=False
        if not normalize and zlen > 0:
            unannotated = mask_annotated_spans(tts)
            bad_digits = UNANNOTATED_DIGIT_RE.findall(unannotated)
            bad_ascii = UNANNOTATED_ASCII_RE.findall(unannotated)
            if bad_digits or bad_ascii:
                errors.append({
                    "beat": bid,
                    "code": "unannotated_ascii_or_digit_no_norm",
                    "digits": bad_digits,
                    "ascii": bad_ascii,
                    "message": (
                        f"{bid} 在 normalize=false 下存在未转写/未注音的数字或英文"
                        f" {bad_digits + bad_ascii}，需改写中文或加 <词|音素> 注音"
                    ),
                })

        # 4. Adjacent beat broken mid-sentence split
        if idx < len(beats) - 1:
            next_beat = beats[idx + 1]
            next_id = str(next_beat.get("id") or f"B{idx + 2:02d}")
            next_text = str(next_beat.get("text") or "").strip()
            next_zlen = zh_len(next_text)
            next_hard_cont = bool(CLAUSE_CONT_START_RE.match(next_text))
            next_soft_cont = bool(CLAUSE_SOFT_CONT_RE.match(next_text))
            cond_dangling = bool(
                COND_OPEN_END_RE.search(raw_text)
                and zlen < 35
                and (next_hard_cont or next_soft_cont or "，" not in raw_text or next_zlen <= 18)
            )
            isolated_de_head = bool(
                re.search(r"(的|地)[。]$", raw_text)
                or (re.search(r"^(只有|除了|包括)[^，。！？]{2,14}[。]$", raw_text) and next_zlen <= 32)
            )
            if next_hard_cont or cond_dangling or isolated_de_head:
                errors.append({
                    "beat": f"{bid}->{next_id}",
                    "code": "broken_mid_sentence_split",
                    "snippet": f"{raw_text} /// {next_text}",
                    "message": f"{bid} 与 {next_id} 存在半句强拆或条件从句落底切断，应合并为一个完整语义声段",
                })

        # 5. Soft warnings: overlong clauses & fragmentation
        clauses = [c.strip() for c in re.split(r"[，。！？；：]", raw_text) if c.strip()]
        for cl in clauses:
            cl_zh = zh_len(cl)
            clause_lengths.append(cl_zh)
            if cl_zh > 16:
                warnings.append({
                    "beat": bid,
                    "code": "overlong_clause",
                    "zh_len": cl_zh,
                    "snippet": cl,
                    "message": f"{bid} 含 {cl_zh} 字超长无标点分句（建议 <=16 字，加逗号明确气口）",
                })

        if len(beats) >= 3 and 0 < zlen < 15:
            warnings.append({
                "beat": bid,
                "code": "fragmented_short_beat",
                "zh_len": zlen,
                "snippet": raw_text,
                "message": f"{bid} 仅 {zlen} 汉字，属于短碎补丁声段，易导致段间语速与音调跳变",
            })

        if MIXED_ORDINAL_RE.search(raw_text):
            warnings.append({
                "beat": bid,
                "code": "mixed_ordinal_item",
                "snippet": raw_text,
                "message": f"{bid} 单段内以分号黏连多个列举序号，建议按完整语义条拆分",
            })

    avg_zh = round(sum(zh_counts) / max(1, len(zh_counts)), 2) if zh_counts else 0.0
    if len(beats) >= 8 and avg_zh < 24.0:
        warnings.append({
            "beat": "episode",
            "code": "over_fragmented_episode",
            "avg_zh": avg_zh,
            "beats": len(beats),
            "message": f"整集共 {len(beats)} 个声段且平均仅 {avg_zh} 字/段，存在按字数机械切碎旁白风险（建议 5–7 个完整自然段）",
        })

    return {
        "schema": "narration_text_guard/v1",
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "beats": len(beats),
            "avg_zh": avg_zh,
            "max_clause_zh": max(clause_lengths) if clause_lengths else 0,
            "error_count": len(errors),
            "warning_count": len(warnings),
        },
    }


def _read_pcm_ffmpeg(path: Path, rate: int = 24000) -> array.array:
    payload = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(rate), "-ac", "1", "-c:a", "pcm_s16le", "-f", "s16le", "-"],
        stderr=subprocess.PIPE,
    )
    samples = array.array("h")
    samples.frombytes(payload)
    return samples


def audit_narration_acoustics(
    receipt_path: Path,
    alignment_path: Path | None = None,
    wav_path: Path | None = None,
) -> dict[str, Any]:
    """Audit synthesized narration beats for hallucinated tails, mid-clause pauses, and rate/loudness jumps."""
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    beats = receipt.get("beats", [])
    proj_dir = receipt_path.parent.parent
    if alignment_path is None:
        cand = receipt_path.parent / "alignment/alignment.json"
        alignment_path = cand if cand.is_file() else None
    if wav_path is None:
        raw_audio = Path(str(receipt.get("audio") or ""))
        if not raw_audio.is_absolute():
            raw_audio = proj_dir / raw_audio
        if raw_audio.is_file():
            wav_path = raw_audio
        else:
            for name in ("narration-normalized.wav", "narration.wav"):
                cand = receipt_path.parent / name
                if cand.is_file():
                    wav_path = cand
                    break

    flags: list[dict[str, Any]] = []
    al_map: dict[str, dict[str, Any]] = {}
    if alignment_path and alignment_path.is_file():
        al_data = json.loads(alignment_path.read_text(encoding="utf-8"))
        al_map = {str(b["id"]): b for b in al_data.get("beats", [])}

        for b in beats:
            ab = al_map.get(str(b["id"]))
            if not ab:
                continue
            words = [w for seg in ab.get("segments", []) for w in seg.get("words", [])]
            for wi in range(1, len(words)):
                gap = float(words[wi]["start"]) - float(words[wi - 1]["end"])
                pw = str(words[wi - 1].get("word", "")).strip()
                nw = str(words[wi].get("word", "")).strip()
                is_punct = pw.endswith(("。", "！", "？", "，", "；", "：", ",", ".", "!", "?"))
                if gap >= 0.70 and wi >= len(words) - 3:
                    flags.append({
                        "beat": b["id"],
                        "code": "tail_hallucination_gap",
                        "gap_seconds": round(gap, 3),
                        "tail_words": "".join(str(x.get("word", "")) for x in words[wi:]),
                    })
                elif gap >= 0.48 and not is_punct:
                    flags.append({
                        "beat": b["id"],
                        "code": "unexpected_internal_pause",
                        "gap_seconds": round(gap, 3),
                        "context": f"{pw} [PAUSE {gap:.2f}s] {nw}",
                    })

    beat_metrics: list[dict[str, Any]] = []
    inter_gaps: list[float] = []
    if wav_path and wav_path.is_file():
        rate = 24000
        samples = _read_pcm_ffmpeg(wav_path, rate)
        win = int(rate * 0.01)
        prev_tail_s: float | None = None
        prev_end_s: float | None = None
        for b in beats:
            st_i = max(0, int(round(float(b["start"]) * rate)))
            en_i = min(len(samples), int(round(float(b["end"]) * rate)))
            seg = samples[st_i:en_i]
            if len(seg) < win * 3:
                continue
            env = [
                math.sqrt(sum(x * x for x in seg[i : i + win]) / win)
                for i in range(0, len(seg) - win + 1, win)
            ]
            peak = max(env) if env else 0.0
            thr = max(30.0, peak * 0.035)
            head = next((i for i, v in enumerate(env) if v > thr), len(env))
            tail = next((i for i, v in enumerate(reversed(env)) if v > thr), len(env))
            head_s = round(head * 0.01, 3)
            tail_s = round(tail * 0.01, 3)
            dur = len(seg) / rate
            speech_s = max(0.05, dur - head_s - tail_s)
            zlen = zh_len(str(b.get("text", "")))
            mid = env[head : max(head, len(env) - tail)]
            active = [v for v in mid if v > thr]
            rms_db = round(20.0 * math.log10(max(1.0, sum(active) / max(1, len(active))) / 32768.0), 2)
            speech_rate = round(zlen / speech_s, 3)
            beat_metrics.append({
                "id": b["id"],
                "zh": zlen,
                "dur": round(dur, 3),
                "head_sil_s": head_s,
                "tail_sil_s": tail_s,
                "speech_rate_zh_per_s": speech_rate,
                "rms_db": rms_db,
            })
            if prev_tail_s is not None and prev_end_s is not None:
                inserted = max(0.0, float(b["start"]) - prev_end_s)
                real_gap = round(prev_tail_s + inserted + head_s, 3)
                inter_gaps.append(real_gap)
                if real_gap < 0.18 or real_gap > 0.65:
                    flags.append({
                        "beat": f"->{b['id']}",
                        "code": "inter_beat_pause_outlier",
                        "audible_gap_s": real_gap,
                    })
            prev_tail_s = tail_s
            prev_end_s = float(b["end"])

        if len(beat_metrics) >= 3:
            rates = [m["speech_rate_zh_per_s"] for m in beat_metrics if m["zh"] >= 8]
            rms_vals = [m["rms_db"] for m in beat_metrics]
            if len(rates) >= 2:
                mean_r = sum(rates) / len(rates)
                std_r = math.sqrt(sum((x - mean_r) ** 2 for x in rates) / len(rates))
                rate_span = round(max(rates) - min(rates), 3)
                rate_cv = round(std_r / max(0.01, mean_r), 3)
                if rate_span > 1.25 or rate_cv > 0.10:
                    flags.append({
                        "beat": "episode",
                        "code": "speech_rate_outlier",
                        "rate_span_zh_per_s": rate_span,
                        "rate_cv": rate_cv,
                    })
            if len(rms_vals) >= 2:
                rms_span = round(max(rms_vals) - min(rms_vals), 2)
                if rms_span > 3.2:
                    flags.append({
                        "beat": "episode",
                        "code": "beat_loudness_outlier",
                        "rms_span_db": rms_span,
                    })

    summary: dict[str, Any] = {
        "beats_measured": len(beat_metrics),
        "flag_count": len(flags),
        "avg_audible_gap_s": round(sum(inter_gaps) / len(inter_gaps), 3) if inter_gaps else None,
        "max_audible_gap_s": max(inter_gaps) if inter_gaps else None,
        "min_audible_gap_s": min(inter_gaps) if inter_gaps else None,
    }
    if beat_metrics:
        rates = [m["speech_rate_zh_per_s"] for m in beat_metrics if m["zh"] >= 8]
        rms_vals = [m["rms_db"] for m in beat_metrics]
        if rates:
            mean_r = sum(rates) / len(rates)
            std_r = math.sqrt(sum((x - mean_r) ** 2 for x in rates) / len(rates))
            summary["rate_span_zh_per_s"] = round(max(rates) - min(rates), 3)
            summary["rate_cv"] = round(std_r / max(0.01, mean_r), 3)
        if rms_vals:
            summary["rms_span_db"] = round(max(rms_vals) - min(rms_vals), 2)

    return {
        "schema": "narration_acoustic_audit/v1",
        "receipt": str(receipt_path),
        "status": "needs_audio_review" if flags else "passed",
        "summary": summary,
        "flags": flags,
        "beats": beat_metrics,
        "note": "Structural & acoustic locator only; human listening stays authoritative.",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--narration", type=Path, help="Pre-synthesis JSON (narration.json) to validate")
    mode.add_argument("--audit-project", type=Path, help="Synthesized episode directory for acoustic audit")
    ap.add_argument("--normalize", action="store_true", help="Indicate TTS text normalization is enabled")
    ap.add_argument("--strict-warnings", action="store_true")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()

    if args.narration:
        beats = json.loads(args.narration.read_text(encoding="utf-8")).get("beats", [])
        report = validate_narration_beats(beats, normalize=args.normalize)
        failed = bool(report["errors"]) or (args.strict_warnings and bool(report["warnings"]))
    else:
        proj = args.audit_project.resolve()
        rec_p = proj / "audio/narration_beats.json"
        report = audit_narration_acoustics(rec_p)
        failed = False

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
