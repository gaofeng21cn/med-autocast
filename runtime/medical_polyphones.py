#!/usr/bin/env python3
"""Medical heteronym & clinical pronunciation precheck delegating lexicon rules to `opl-autocast`."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

HELPER_DIR = Path(__file__).resolve().parent / "native_helpers"
if str(HELPER_DIR) not in sys.path:
    sys.path.insert(0, str(HELPER_DIR))

from _engine_locator import activate_medical_domain_env  # noqa: E402


def scan_narration_polyphones(text: str) -> dict[str, Any]:
    activate_medical_domain_env()
    from breeze_homophone_compiler import HOMOPHONE_LEXICON
    from chinese_prosody_lexicon import POLYPHONE_LEXICON

    hits: list[dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for phrase, (py, _tchar, auto_tier1, note) in POLYPHONE_LEXICON.items():
            if phrase in line:
                rep_info = HOMOPHONE_LEXICON.get(phrase)
                hits.append({
                    "line": line_no,
                    "phrase": phrase,
                    "canonical_pinyin": py.lower(),
                    "breeze_homophone": rep_info[0] if rep_info else phrase,
                    "auto_annotate_tier1": auto_tier1,
                    "note": note,
                    "context": line.strip()[:120],
                })
    return {
        "schema": "med_autocast.polyphone_precheck.v1",
        "ok": True,
        "hit_count": len(hits),
        "unique_phrases": sorted({h["phrase"] for h in hits}),
        "hits": hits,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--script", required=True, type=Path)
    args = ap.parse_args(argv)
    print(json.dumps(scan_narration_polyphones(args.script.read_text(encoding="utf-8")), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
