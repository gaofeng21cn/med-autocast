#!/usr/bin/env python3
"""Thin medical CLI wrapper injecting `med-autocast/domain_pack.json` into `opl_autocast_ctl.py`."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

HELPER_DIR = Path(__file__).resolve().parents[1] / "native_helpers"
if str(HELPER_DIR) not in sys.path:
    sys.path.insert(0, str(HELPER_DIR))

from _engine_locator import DOMAIN_PACK_JSON, activate_medical_domain_env  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    engine_root = activate_medical_domain_env()
    ctl = engine_root / "runtime/cli/opl_autocast_ctl.py"
    raw_args = list(sys.argv[1:] if argv is None else argv)
    env = dict(os.environ)
    env["OPL_DOMAIN_PACK"] = str(DOMAIN_PACK_JSON)
    env["OPL_DOMAIN_PACK_PATH"] = str(DOMAIN_PACK_JSON)
    env.setdefault("OPL_PACKAGE_ID", "med-autocast")
    env.setdefault("OPL_EXPECTED_PACKAGE_ID", "med-autocast")
    timeout_s = max(30, int(os.environ.get("OPL_CTL_TIMEOUT_SEC", "3600")))
    cp = subprocess.run([sys.executable, str(ctl), *raw_args], env=env, timeout=timeout_s, check=False)
    return int(cp.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
