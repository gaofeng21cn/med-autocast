import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "runtime/native_helpers"))
sys.path.insert(0, str(REPO_ROOT / "runtime"))

from _engine_locator import DOMAIN_PACK_JSON, activate_medical_domain_env, resolve_autocast_engine_root  # noqa: E402
import medical_polyphones  # noqa: E402


class MedicalDomainPackTests(unittest.TestCase):
    def test_domain_pack_conforms_to_autocast_schema_and_clinical_theme(self) -> None:
        engine_root = activate_medical_domain_env()
        import domain_pack as dp_mod

        pack = dp_mod.load_domain_pack(DOMAIN_PACK_JSON)
        self.assertEqual(pack["schema"], "opl.autocast.domain_pack.v1")
        self.assertEqual(pack["id"], "medical")
        self.assertEqual(pack["package_id"], "med-autocast")
        self.assertEqual(pack["presenter"]["actor_id"], "dr_mie")
        self.assertEqual(pack["asset_library"]["package_id"], "mac-media-assets")
        self.assertEqual(pack["asset_library"]["catalog_format"], "jsonl")
        self.assertEqual(pack["cover_theme"]["palette_family"], "clinical")
        self.assertTrue((engine_root / "contracts/domain_pack.schema.json").is_file())

    def test_runtime_loc_strictly_under_500_lines(self) -> None:
        total_loc = sum(
            len(p.read_text(encoding="utf-8").splitlines())
            for p in (REPO_ROOT / "runtime").rglob("*.py")
        )
        self.assertLess(total_loc, 500)

    def test_medical_polyphone_delegation(self) -> None:
        rep = medical_polyphones.scan_narration_polyphones("患者出现高血压与冠心病症状，需排查幽门螺杆菌。")
        self.assertEqual(rep["schema"], "med_autocast.polyphone_precheck.v1")
        self.assertTrue(rep["ok"])

    def test_contract_a_digest_and_clinical_cover_delegation(self) -> None:
        ctl = REPO_ROOT / "runtime/cli/med_autocast_ctl.py"
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            spec_p = td_p / "ep.json"
            spec_p.write_text(
                json.dumps(
                    {
                        "series_id": "med_cardio_s01",
                        "series_display_name": "心血管循证科普",
                        "item_id": "01_bp",
                        "number": 1,
                        "title": "清晨血压峰值背后的交感神经机制",
                        "xhs_title": "清晨血压为什么高",
                        "segments": ["清晨觉醒后交感神经迅速激活，血管阻力随之上升。"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            cp = subprocess.run(
                [sys.executable, str(ctl), "compile-digest", "--spec", str(spec_p), "--domain-pack", str(DOMAIN_PACK_JSON)],
                capture_output=True,
                text=True,
                check=True,
            )
            out = json.loads(cp.stdout)
            self.assertIn("audio", out["stage_digests"])
            self.assertEqual(out["compliance_ok"], 1)

            cov_p = td_p / "clinical_cover.jpg"
            cp_cov = subprocess.run(
                [
                    sys.executable,
                    str(ctl),
                    "compose-cover",
                    "--series-id",
                    "med_cardio_s01",
                    "--episode-id",
                    "01_bp",
                    "--series-title",
                    "心血管循证科普",
                    "--number",
                    "1",
                    "--xhs-title",
                    "清晨血压为什么高",
                    "--allow-missing-cutouts",
                    "--output",
                    str(cov_p),
                    "--domain-pack",
                    str(DOMAIN_PACK_JSON),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            cov_res = json.loads(cp_cov.stdout)
            self.assertEqual(cov_res["domain_pack_id"], "medical")
            self.assertEqual(cov_res["cover_dimensions"], [1440, 1080])
            self.assertEqual(len(cov_res["cover_sha256"]), 64)

            cov_env_p = td_p / "clinical_cover_env.jpg"
            cp_cov_env = subprocess.run(
                [
                    sys.executable,
                    str(ctl),
                    "compose-cover",
                    "--series-id",
                    "med_cardio_s01",
                    "--episode-id",
                    "01_bp",
                    "--series-title",
                    "心血管循证科普",
                    "--number",
                    "1",
                    "--xhs-title",
                    "清晨血压为什么高",
                    "--allow-missing-cutouts",
                    "--output",
                    str(cov_env_p),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            cov_env_res = json.loads(cp_cov_env.stdout)
            self.assertEqual(cov_env_res["domain_pack_id"], "medical")

    def test_engine_locator_versioned_store_and_env_priority(self) -> None:
        from unittest import mock
        import _engine_locator as el

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            fake_home = root / "home"
            fake_home.mkdir()
            mac_ver = root / "packages/med-autocast/0.14.0"
            eng_old = root / "packages/opl-autocast/0.5.0"
            eng_new = root / "packages/opl-autocast/0.10.0"
            eng_override = root / "override/opl-autocast"
            for eng in (eng_old, eng_new, eng_override):
                (eng / "runtime/native_helpers").mkdir(parents=True)
                (eng / "opl-package.json").write_text("{}", encoding="utf-8")
                (eng / "runtime/native_helpers/app_contribution.py").write_text("", encoding="utf-8")
            mac_ver.mkdir(parents=True)

            base_env = {
                k: v for k, v in os.environ.items()
                if k not in {
                    "OPL_AUTOCAST_ROOT",
                    "OPL_DEP_ROOT_OPL_AUTOCAST",
                    "OPL_PACKAGE_ROOTS_JSON",
                    "OPL_PACKAGES_ROOT",
                    "OPL_STATE_DIR",
                    "OPL_DATA_DIR",
                    "OPL_FULL_RUNTIME_HOME",
                }
            }
            with (
                mock.patch.object(el, "PACK_ROOT", mac_ver),
                mock.patch.object(Path, "home", return_value=fake_home),
                mock.patch.dict(os.environ, base_env, clear=True),
            ):
                self.assertEqual(el.resolve_autocast_engine_root(), eng_new.resolve())

            with (
                mock.patch.object(el, "PACK_ROOT", mac_ver),
                mock.patch.object(Path, "home", return_value=fake_home),
                mock.patch.dict(
                    os.environ,
                    {**base_env, "OPL_PACKAGE_ROOTS_JSON": json.dumps({"opl-autocast": str(eng_override)})},
                    clear=True,
                ),
            ):
                self.assertEqual(el.resolve_autocast_engine_root(), eng_override.resolve())

            with (
                mock.patch.object(el, "PACK_ROOT", mac_ver),
                mock.patch.object(Path, "home", return_value=fake_home),
                mock.patch.dict(
                    os.environ,
                    {**base_env, "OPL_DEP_ROOT_OPL_AUTOCAST": str(eng_old)},
                    clear=True,
                ),
            ):
                self.assertEqual(el.resolve_autocast_engine_root(), eng_old.resolve())

    def test_miniapp_app_contribution_delegation_preserves_med_autocast_namespace(self) -> None:
        with tempfile.TemporaryDirectory() as ws:
            ws_p = Path(ws)
            (ws_p / "ep01").mkdir()
            (ws_p / "workbench.yaml").write_text(
                "schema: medical_video_workbench/v2\nseries:\n  s01:\n    title: 心血管系列\n    episodes:\n      ep01:\n        project: ep01\n        title: 第一集\n",
                encoding="utf-8",
            )
            (ws_p / "ep01/project.json").write_text(
                json.dumps({"series_id": "s01", "episode_id": "ep01", "title": "第一集"}),
                encoding="utf-8",
            )
            (ws_p / "ep01/score.json").write_text(
                json.dumps({"shots": [{"id": "S01", "start": 0.0, "end": 4.5}]}),
                encoding="utf-8",
            )
            env = dict(os.environ)
            env["OPL_PROFILE_WORKSPACE"] = str(ws_p)
            env["OPL_AUTOCAST_ROOT"] = str(resolve_autocast_engine_root())
            req = {
                "package_id": "med-autocast",
                "operation": "read",
                "ref": "med-autocast.workspace.v1#status",
                "input": {},
            }
            cp = subprocess.run(
                [sys.executable, str(REPO_ROOT / "runtime/native_helpers/app_contribution.py")],
                input=json.dumps(req),
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            resp = json.loads(cp.stdout)
            self.assertEqual(resp["state"], "ready")
            self.assertEqual(resp["data"]["schema"], "med_autocast_miniapp/v1")
            self.assertEqual(len(resp["data"]["items"]), 1)
            self.assertEqual(
                resp["data"]["items"][0]["actions"][0]["action_ref"],
                "med-autocast.workspace.v1#review.note",
            )


    def test_retired_clones_absent_and_mcp_launcher_delegates_to_engine_bundle(self) -> None:
        for retired in (
            "media-review",
            "contracts/animation_style_registry.json",
            "contracts/workflow.input.schema.json",
            "contracts/workflow.output.schema.json",
            "scripts/verify_media.py",
        ):
            self.assertFalse((REPO_ROOT / retired).exists(), retired)

        launcher = REPO_ROOT / "bin/med-autocast-media-review-mcp"
        self.assertTrue(launcher.is_file() and os.access(launcher, os.X_OK))
        engine_root = resolve_autocast_engine_root()
        self.assertTrue((engine_root / "media-review/server.bundle.mjs").is_file())


if __name__ == "__main__":
    unittest.main()
