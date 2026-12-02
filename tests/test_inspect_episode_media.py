from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from inspect_episode_media import inspect  # noqa: E402


class MediaInspectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.media = Path(self.temp.name) / "episode.mp4"
        self.media.write_bytes(b"test")

    def tearDown(self):
        self.temp.cleanup()

    def sample(self, width=1920, height=1080, duration="900.0",
               audio=True, video_codec="h264", audio_codec="aac"):
        streams = [{
            "codec_type": "video",
            "codec_name": video_codec,
            "width": width,
            "height": height,
            "duration": duration,
            "avg_frame_rate": "24/1"
        }]
        if audio:
            streams.append({"codec_type": "audio", "codec_name": audio_codec, "duration": duration})
        return {"streams": streams, "format": {"format_name": "mov,mp4,m4a", "duration": duration}}

    def test_valid_delivery_target_passes(self):
        report = inspect(self.media, self.sample())
        self.assertEqual(report["result"], "PASS")
        self.assertEqual(report["width"], 1920)
        self.assertEqual(report["height"], 1080)

    def test_wrong_resolution_fails(self):
        report = inspect(self.media, self.sample(width=1280, height=720))
        self.assertEqual(report["result"], "FAIL")
        self.assertTrue(any("1920x1080" in error for error in report["errors"]))

    def test_episode_too_short_fails(self):
        report = inspect(self.media, self.sample(duration="899.9"))
        self.assertEqual(report["result"], "FAIL")
        self.assertTrue(any("900–1200" in error for error in report["errors"]))

    def test_missing_audio_fails(self):
        report = inspect(self.media, self.sample(audio=False))
        self.assertEqual(report["result"], "FAIL")
        self.assertIn("No audio stream found", report["errors"])

    def test_non_aac_audio_warns(self):
        report = inspect(self.media, self.sample(audio_codec="mp3"))
        self.assertEqual(report["result"], "PASS_WITH_WARNINGS")
        self.assertTrue(any("AAC" in warning for warning in report["warnings"]))

    def test_audio_shorter_than_video_fails(self):
        data = self.sample(duration="900.0")
        data["streams"][1]["duration"] = "880.0"
        report = inspect(self.media, data)
        self.assertEqual(report["result"], "FAIL")
        self.assertTrue(any("Audio stream 1 duration differs" in error for error in report["errors"]))

    def test_audio_duration_unavailable_requires_review(self):
        data = self.sample(duration="900.0")
        del data["streams"][1]["duration"]
        report = inspect(self.media, data)
        self.assertEqual(report["result"], "PASS_WITH_WARNINGS")
        self.assertTrue(any("audio/video alignment requires manual review" in warning for warning in report["warnings"]))


if __name__ == "__main__":
    unittest.main()
