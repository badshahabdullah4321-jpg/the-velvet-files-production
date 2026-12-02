from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from validate_episode_package import timestamp_ms, validate_srt  # noqa: E402


class TimestampTests(unittest.TestCase):
    def test_valid_timestamp_pair(self):
        self.assertEqual(
            timestamp_ms("00:00:01,250 --> 00:00:02,500"),
            (1250, 2500),
        )

    def test_invalid_minute(self):
        self.assertIsNone(timestamp_ms("00:60:01,000 --> 00:60:02,000"))

    def test_invalid_format(self):
        self.assertIsNone(timestamp_ms("1:00:01.000 --> 1:00:02.000"))


class SubtitleFileTests(unittest.TestCase):
    def test_valid_srt(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "valid.srt"
            path.write_text(
                "1\n00:00:01,000 --> 00:00:02,000\nHello.\n",
                encoding="utf-8",
            )
            errors = []
            self.assertEqual(validate_srt(path, errors), 1)
            self.assertEqual(errors, [])

    def test_overlapping_cues_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "overlap.srt"
            path.write_text(
                "1\n00:00:01,000 --> 00:00:03,000\nFirst.\n\n"
                "2\n00:00:02,500 --> 00:00:04,000\nSecond.\n",
                encoding="utf-8",
            )
            errors = []
            self.assertEqual(validate_srt(path, errors), 2)
            self.assertTrue(any("overlaps previous subtitle" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
