#!/usr/bin/env python3
"""Thin medical DomainPack delegator to `opl-autocast` unified `app_contribution.py`."""
from __future__ import annotations

from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from _engine_locator import activate_medical_domain_env  # noqa: E402


def main() -> int:
    engine_root = activate_medical_domain_env()
    target = engine_root / "runtime/native_helpers/app_contribution.py"
    ns = runpy.run_path(str(target), run_name="__med_autocast_delegate__")
    return int(ns["main"]())


if __name__ == "__main__":
    raise SystemExit(main())
