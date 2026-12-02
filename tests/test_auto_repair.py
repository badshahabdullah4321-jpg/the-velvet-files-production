import tempfile
import unittest
from pathlib import Path
from tools.auto_repair import repair_srt_newlines

class AutoRepairTests(unittest.TestCase):
    def test_unknown_failure_never_changes_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "tests" / "test_editing_render.py"
            target.parent.mkdir()
            target.write_text("unchanged", encoding="utf-8")
            self.assertFalse(repair_srt_newlines(root, "random failure"))
            self.assertEqual(target.read_text(encoding="utf-8"), "unchanged")

    def test_known_srt_signature_repairs_only_exact_pattern(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "tests" / "test_editing_render.py"
            target.parent.mkdir()
            target.write_text('write_text("1\\\\n00:00:00,300 --> 00:00:02,500\\\\nTEST SUBTITLE\\\\n")', encoding="utf-8")
            log = "Unable to open subtitles.srt"
            self.assertTrue(repair_srt_newlines(root, log))
            self.assertIn(r'\n00:00:00,300', target.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
