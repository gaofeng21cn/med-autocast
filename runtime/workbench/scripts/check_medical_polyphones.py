#!/usr/bin/env python3
"""Pre-synthesis Chinese Medical Polyphone & Pronunciation Guard for Med Auto Cast.

Scans narration scripts before Stage 3 TTS synthesis (VoxCPM2 / IndexTTS / Edge TTS)
to flag high-frequency medical heteronyms (多音字) with their canonical clinical pinyin,
preventing embarrassing zero-shot TTS mispronunciations.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

# Canonical medical Mandarin pronunciation rules: phrase -> (expected_pinyin, common_wrong_reading_note)
MEDICAL_POLYPHONE_LEXICON: dict[str, tuple[str, str]] = {
    "血常规": ("xuè cháng guī", "书面医学词读 xuè，勿读 xiě"),
    "高血压": ("gāo xuè yā", "读 xuè，勿读 xiě"),
    "血糖": ("xuè táng", "读 xuè，勿读 xiě"),
    "血脂": ("xuè zhī", "读 xuè，勿读 xiě"),
    "血管": ("xuè guǎn", "读 xuè，勿读 xiě"),
    "血栓": ("xuè shuān", "读 xuè，勿读 xiě"),
    "便血": ("biàn xiě", "单字口语性排血常读 xiě 或按审音统读核定"),
    "咯血": ("kǎ xiě", "严禁读成 luò xuè！咯此处读 kǎ"),
    "冠状动脉": ("guān zhuàng dòng mài", "冠读阴平 guān，严禁读 guàn"),
    "冠心病": ("guān xīn bìng", "冠读阴平 guān，严禁读 guàn"),
    "综合征": ("zōng hé zhēng", "征读阴平 zhēng，且勿写作症"),
    "处方": ("chǔ fāng", "处读上声 chǔ，勿读 chù"),
    "处置": ("chǔ zhì", "处读上声 chǔ，勿读 chù"),
    "便秘": ("biàn mì", "便读 biàn，秘读 mì（勿读 bì）"),
    "大腹便便": ("dà fù pián pián", "便便此处读 pián pián，勿读 biàn"),
    "尿频": ("niào pín", "临床统读 niào，非口语 suī"),
    "糖尿": ("táng niào", "读 niào"),
    "粘连": ("zhān lián", "医学粘连读 zhān，勿读 nián"),
    "黏膜": ("nián mó", "读 nián mó"),
    "甲亢": ("jiǎ kàng", "亢读 kàng"),
    "调理": ("tiáo lǐ", "调读 tiáo，勿读 diào"),
    "心率": ("xīn lǜ", "率读 lǜ"),
    "发生率": ("fā shēng lǜ", "率读 lǜ"),
    "细菌": ("xì jūn", "菌读阴平 jūn，勿读 jùn"),
    "真菌": ("zhēn jūn", "菌读阴平 jūn，勿读 jùn"),
    "创伤": ("chuāng shāng", "创读阴平 chuāng，勿读 chuàng"),
    "重创": ("zhòng chuāng", "创读阴平 chuāng"),
    "妊娠": ("rèn shēn", "妊读 rèn，娠读 shēn（勿读 chén）"),
    "瘙痒": ("sào yǎng", "瘙读去声 sào，勿读 sāo"),
    "龋齿": ("qǔ chǐ", "龋读上声 qǔ，勿读 yǔ"),
    "睑板腺": ("jiǎn bǎn xiàn", "睑读 jiǎn，勿读 liǎn"),
    "踝关节": ("huái guān jié", "踝读 huái，勿读 guǒ"),
}


def scan_narration_polyphones(text: str) -> dict[str, Any]:
    hits: list[dict[str, Any]] = []
    lines = text.splitlines()
    for line_no, line in enumerate(lines, 1):
        for phrase, (pinyin, note) in MEDICAL_POLYPHONE_LEXICON.items():
            if phrase in line:
                hits.append(
                    {
                        "line": line_no,
                        "phrase": phrase,
                        "canonical_pinyin": pinyin,
                        "note": note,
                        "context": line.strip()[:120],
                    }
                )
    return {
        "schema": "med_autocast.polyphone_precheck.v1",
        "ok": True,
        "hit_count": len(hits),
        "unique_phrases": sorted({h["phrase"] for h in hits}),
        "hits": hits,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan medical narration script for high-risk Chinese polyphones")
    parser.add_argument("--script", required=True, type=Path, help="Path to narration text or markdown file")
    args = parser.parse_args(argv)
    rep = scan_narration_polyphones(args.script.read_text(encoding="utf-8"))
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
