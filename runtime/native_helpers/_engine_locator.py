#!/usr/bin/env python3
"""Dynamic lock-free locator for the unified `opl-autocast` engine."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys

PACK_ROOT = Path(__file__).resolve().parents[2]
DOMAIN_PACK_JSON = PACK_ROOT / "domain_pack.json"
_SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$")


def _is_valid_engine(cand: Path) -> bool:
    return (cand / "opl-package.json").is_file() and (cand / "runtime/native_helpers/app_contribution.py").is_file()


def _semver_key(name: str) -> tuple[int, int, int, str]:
    m = _SEMVER_RE.match(name)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), name) if m else (-1, -1, -1, name)


def _expand(base: Path) -> list[Path]:
    out = [base]
    if base.is_dir():
        children = sorted((c for c in base.iterdir() if c.is_dir()), key=lambda c: _semver_key(c.name), reverse=True)
        out.extend(children)
    return out


def _env_path(key: str) -> Path | None:
    raw = os.environ.get(key, "").strip()
    return Path(raw).expanduser() if raw else None


def resolve_autocast_engine_root() -> Path:
    bases: list[Path] = []
    for key in ("OPL_AUTOCAST_ROOT", "OPL_DEP_ROOT_OPL_AUTOCAST"):
        if (p := _env_path(key)) is not None:
            bases.append(p)
    if (roots_raw := os.environ.get("OPL_PACKAGE_ROOTS_JSON", "").strip()):
        try:
            mapped = (json.loads(roots_raw) or {}).get("opl-autocast")
            if isinstance(mapped, str) and mapped.strip():
                bases.append(Path(mapped.strip()).expanduser())
        except Exception:
            pass
    bases.extend(parent / "opl-autocast" for parent in PACK_ROOT.parents[:5])
    for key, rel in (
        ("OPL_PACKAGES_ROOT", "opl-autocast"),
        ("OPL_STATE_DIR", "packages/opl-autocast"),
        ("OPL_DATA_DIR", "opl/state/packages/opl-autocast"),
        ("OPL_FULL_RUNTIME_HOME", "modules/opl-autocast"),
    ):
        if (p := _env_path(key)) is not None:
            bases.append(p / rel)
    home = Path.home()
    if sys.platform == "darwin":
        bases.append(home / "Library/Application Support/OPL/state/packages/opl-autocast")
    elif os.name == "nt":
        bases.append((_env_path("LOCALAPPDATA") or home / "AppData/Local") / "OPL/state/packages/opl-autocast")
    else:
        bases.append((_env_path("XDG_STATE_HOME") or home / ".local/state") / "opl/packages/opl-autocast")
    bases.extend([home / "workspace/opl-autocast", home / ".opl/packages/opl-autocast"])
    for base in bases:
        for cand in _expand(base):
            if _is_valid_engine(cand):
                return cand.resolve()
    raise FileNotFoundError(
        "opl-autocast engine not found; set OPL_AUTOCAST_ROOT or install opl-autocast package"
    )


def activate_medical_domain_env() -> Path:
    engine_root = resolve_autocast_engine_root()
    os.environ.setdefault("OPL_DOMAIN_PACK", str(DOMAIN_PACK_JSON))
    os.environ.setdefault("OPL_DOMAIN_PACK_PATH", str(DOMAIN_PACK_JSON))
    os.environ.setdefault("OPL_EXPECTED_PACKAGE_ID", "med-autocast")
    os.environ.setdefault("OPL_PACKAGE_ID", "med-autocast")
    for sub in ("runtime/native_helpers", "runtime/workbench/scripts"):
        p = str(engine_root / sub)
        if p not in sys.path:
            sys.path.insert(0, p)
    return engine_root
