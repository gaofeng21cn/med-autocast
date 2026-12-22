#!/usr/bin/env python3
"""Thin medical DomainPack workspace helper delegating to `opl-autocast`."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
from types import ModuleType

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from _engine_locator import activate_medical_domain_env  # noqa: E402


def _load_upstream_helper() -> ModuleType:
    engine_root = activate_medical_domain_env()
    upstream = engine_root / "runtime/native_helpers/opl_autocast.py"
    spec = importlib.util.spec_from_file_location("_upstream_opl_autocast", upstream)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load {upstream}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_UP = _load_upstream_helper()
ContractError = _UP.ContractError
local_path = _UP.local_path
mapping = _UP.mapping
prepare_workspace = _UP.prepare_workspace
inspect_workspace = _UP.inspect_workspace
project_knowledge_locator = _UP.project_knowledge_locator
query_assets = _UP.query_assets
query_animation_assets = _UP.query_animation_assets
query_external_assets = _UP.query_external_assets
query_animation_reference = _UP.query_animation_reference
preflight = _UP.preflight


def main() -> int:
    return int(_UP.main())


if __name__ == "__main__":
    raise SystemExit(main())
