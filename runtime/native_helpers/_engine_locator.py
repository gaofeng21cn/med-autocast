#!/usr/bin/env python3
"""Dynamic lock-free locator for the unified `opl-autocast` engine."""
from __future__ import annotations

import os
from pathlib import Path
import sys

PACK_ROOT = Path(__file__).resolve().parents[2]
DOMAIN_PACK_JSON = PACK_ROOT / "domain_pack.json"


def resolve_autocast_engine_root() -> Path:
    candidates: list[Path] = []
    env_root = os.environ.get("OPL_AUTOCAST_ROOT", "").strip()
    if env_root:
        candidates.append(Path(env_root).expanduser())
    for parent in PACK_ROOT.parents:
        candidates.append(parent / "opl-autocast")
    home = Path.home()
    candidates.extend([
        home / "workspace/opl-autocast",
        home / ".opl/packages/opl-autocast",
    ])
    for cand in candidates:
        if (cand / "opl-package.json").is_file() and (cand / "runtime/native_helpers/app_contribution.py").is_file():
            return cand.resolve()
    raise FileNotFoundError(
        "opl-autocast engine not found; set OPL_AUTOCAST_ROOT or install opl-autocast sibling package"
    )


def activate_medical_domain_env() -> Path:
    engine_root = resolve_autocast_engine_root()
    os.environ.setdefault("OPL_DOMAIN_PACK_PATH", str(DOMAIN_PACK_JSON))
    os.environ.setdefault("OPL_EXPECTED_PACKAGE_ID", "med-autocast")
    for sub in ("runtime/native_helpers", "runtime/workbench/scripts"):
        p = str(engine_root / sub)
        if p not in sys.path:
            sys.path.insert(0, p)
    return engine_root
