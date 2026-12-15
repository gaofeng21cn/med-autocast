from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PolyphoneAndGuiEnvContributionTests(unittest.TestCase):
    def test_medical_polyphone_scanner_flags_clinical_heteronyms(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            script_file = Path(tmp) / "narration.txt"
            script_file.write_text(
                "做完血常规发现高血压合并冠心病，冠脉造影前练习屏气；术后做踝泵防肺栓塞，排查咯血、肠粘连综合征、枸橼酸结石焯水与椎间盘腔隙伪影。\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                ["python3", str(ROOT / "runtime/workbench/scripts/check_medical_polyphones.py"), "--script", str(script_file)],
                capture_output=True,
                text=True,
                check=True,
            )
            rep = json.loads(proc.stdout)
            self.assertTrue(rep["ok"])
            for expected in (
                "血常规", "高血压", "冠心病", "冠脉", "屏气", "踝泵",
                "肺栓塞", "咯血", "粘连", "综合征", "枸橼酸", "焯水", "椎间盘", "腔隙", "伪影",
            ):
                self.assertIn(expected, rep["unique_phrases"])

    def test_app_contribution_survives_system_python_without_pyyaml(self) -> None:
        proc = subprocess.run(
            ["/usr/bin/python3", str(ROOT / "runtime/native_helpers/app_contribution.py")],
            cwd=ROOT,
            env={"HOME": os.environ.get("HOME", "/tmp"), "PATH": "/usr/bin:/bin"},
            input='{"operation":"read","ref":"med-autocast.workspace.v1#status","input":{}}',
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        body = json.loads(proc.stdout)
        self.assertEqual(body["state"], "unavailable")


if __name__ == "__main__":
    unittest.main()
