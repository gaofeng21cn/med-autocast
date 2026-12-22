#!/usr/bin/env python3
"""Thin medical DomainPack workbench tool runner delegating to `opl-autocast`."""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from _engine_locator import activate_medical_domain_env  # noqa: E402


def main() -> int:
    import os
    engine_root = activate_medical_domain_env()
    target = engine_root / "runtime/native_helpers/workbench_tool.py"
    timeout_s = max(30, int(os.environ.get("OPL_TOOL_TIMEOUT_SEC", "3600")))
    cp = subprocess.run([sys.executable, str(target), *sys.argv[1:]], timeout=timeout_s, check=False)
    return int(cp.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
