from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from lint_subtitles import lint_srt, parse_time  # noqa: E402


class SubtitleLinterTests(unittest.TestCase):
    def write_srt(self, content):
        temp = tempfile.TemporaryDirectory()
        path = Path(temp.name) / "captions.srt"
        path.write_text(content, encoding="utf-8")
        self.addCleanup(temp.cleanup)
        return path

    def test_time_parser(self):
        self.assertEqual(parse_time("00:00:01,000 --> 00:00:03,000"), (1000, 3000))
        self.assertIsNone(parse_time("00:61:01,000 --> 00:61:03,000"))

    def test_clean_subtitle_passes(self):
        path = self.write_srt("1\n00:00:01,000 --> 00:00:04,000\nTake the west exit.\n")
        report = lint_srt(path)
        self.assertEqual(report["result"], "PASS")
        self.assertEqual(report["cue_count"], 1)

    def test_long_line_warns(self):
        path = self.write_srt(
            "1\n00:00:01,000 --> 00:00:08,000\n"
            "This subtitle line is intentionally much too long for the default limit.\n"
        )
        report = lint_srt(path)
        self.assertEqual(report["result"], "PASS_WITH_WARNINGS")
        self.assertTrue(any("exceeds 42" in item for item in report["warnings"]))

    def test_overlap_fails(self):
        path = self.write_srt(
            "1\n00:00:01,000 --> 00:00:04,000\nFirst cue.\n\n"
            "2\n00:00:03,000 --> 00:00:05,000\nSecond cue.\n"
        )
        report = lint_srt(path)
        self.assertEqual(report["result"], "FAIL")
        self.assertTrue(any("overlaps" in item for item in report["errors"]))


if __name__ == "__main__":
    unittest.main()
