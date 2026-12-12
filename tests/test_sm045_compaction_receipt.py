from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "runtime" / "workbench" / "scripts"))

from workbench_core import delivery_layout as dl  # noqa: E402


class TestWave5CompactionReceiptOrdering(unittest.TestCase):
    def _fake_runner(self, argv, **kwargs):
        out_idx = argv.index("-o") + 1
        out_path = Path(argv[out_idx])
        in_path = Path(argv[out_idx - 2])
        if "-d" in argv:
            # Exact round-trip decode back to original RIFF payload stored in fake flac
            raw = in_path.read_bytes()
            assert raw.startswith(b"FLACFAKE:")
            out_path.write_bytes(raw[len(b"FLACFAKE:") :])
        else:
            out_path.write_bytes(b"FLACFAKE:" + in_path.read_bytes())

    def test_wav_source_is_never_unlinked_if_receipt_persistence_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vdir = Path(tmp) / "v1"
            vdir.mkdir()
            wav = vdir / "ep01.wav"
            wav.write_bytes(b"RIFF\x24\x00\x00\x00WAVEfmt mock-pcm-bytes")

            with mock.patch.object(dl, "_write_json_durable", side_effect=OSError("disk full writing receipt")):
                with self.assertRaises(OSError):
                    dl.compact_archived_wav_files(
                        vdir,
                        runner=self._fake_runner,
                        which=lambda _: "/usr/bin/flac",
                    )

            self.assertTrue(wav.is_file(), "Source WAV must remain intact when receipt write fails")

    def test_receipt_is_persisted_and_verified_before_wav_unlink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vdir = Path(tmp) / "v1"
            vdir.mkdir()
            wav = vdir / "ep01.wav"
            wav.write_bytes(b"RIFF\x24\x00\x00\x00WAVEfmt mock-pcm-bytes")
            receipt_file = vdir / "storage-compaction.json"

            orig_unlink = Path.unlink
            observed_receipt_at_unlink: list[bool] = []

            def checked_unlink(path_self: Path, *args, **kwargs):
                if path_self == wav:
                    observed_receipt_at_unlink.append(receipt_file.is_file())
                    data = json.loads(receipt_file.read_text(encoding="utf-8"))
                    self.assertEqual(len(data["records"]), 1)
                return orig_unlink(path_self, *args, **kwargs)

            with mock.patch.object(Path, "unlink", autospec=True, side_effect=checked_unlink):
                receipt = dl.compact_archived_wav_files(
                    vdir,
                    runner=self._fake_runner,
                    which=lambda _: "/usr/bin/flac",
                )

            self.assertIsNotNone(receipt)
            self.assertEqual(observed_receipt_at_unlink, [True])
            self.assertFalse(wav.exists())
            self.assertTrue((vdir / "ep01.flac").is_file())


if __name__ == "__main__":
    unittest.main()
