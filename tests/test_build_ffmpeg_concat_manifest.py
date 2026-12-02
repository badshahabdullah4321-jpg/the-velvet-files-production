from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from build_ffmpeg_concat_manifest import build_manifest  # noqa: E402


class ConcatManifestTests(unittest.TestCase):
    def test_builds_manifest_in_edit_order(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "b.mp4").write_bytes(b"b")
            (root / "a.mp4").write_bytes(b"a")
            edit = root / "edit.csv"
            with edit.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["order", "source_filename", "in_time", "out_time"])
                writer.writeheader()
                writer.writerow({"order": 2, "source_filename": "b.mp4", "in_time": "", "out_time": ""})
                writer.writerow({"order": 1, "source_filename": "a.mp4", "in_time": "1.5", "out_time": "4.0"})
            output = root / "out" / "concat.ffconcat"
            report = build_manifest(edit, root, output)
            self.assertEqual(report["result"], "PASS")
            content = output.read_text()
            self.assertLess(content.index("a.mp4"), content.index("b.mp4"))
            self.assertIn("inpoint 1.5", content)
            self.assertIn("outpoint 4.0", content)

    def test_rejects_missing_media(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            edit = root / "edit.csv"
            edit.write_text(
                "order,source_filename,in_time,out_time\n1,missing.mp4,,\n",
                encoding="utf-8"
            )
            report = build_manifest(edit, root, root / "concat.ffconcat")
            self.assertEqual(report["result"], "FAIL")
            self.assertTrue(any("not found" in error for error in report["errors"]))

    def test_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            outside = root.parent / "outside.mp4"
            outside.write_bytes(b"x")
            self.addCleanup(lambda: outside.unlink(missing_ok=True))
            edit = root / "edit.csv"
            edit.write_text(
                "order,source_filename,in_time,out_time\n1,../outside.mp4,,\n",
                encoding="utf-8"
            )
            report = build_manifest(edit, root, root / "concat.ffconcat")
            self.assertEqual(report["result"], "FAIL")
            self.assertTrue(any("escapes media root" in error for error in report["errors"]))


if __name__ == "__main__":
    unittest.main()
