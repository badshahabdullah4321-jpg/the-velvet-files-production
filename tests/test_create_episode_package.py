from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import create_episode_package  # noqa: E402


class EpisodePackageCreationTests(unittest.TestCase):
    def test_creates_draft_with_episode_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            template = root / "template"
            (template / "assets").mkdir(parents=True)
            (template / "subtitles").mkdir()
            (template / "edit").mkdir()
            (template / "qc").mkdir()
            (template / "release").mkdir()
            (template / "episode.json").write_text(json.dumps({
                "season_id": "S01",
                "episode_id": "S01E01",
                "title": "placeholder",
                "target_runtime_minutes": 15,
                "status": "DRAFT",
                "synopsis": "A sufficiently long placeholder synopsis for testing."
            }), encoding="utf-8")
            with patch.object(create_episode_package, "TEMPLATE", template), patch(
                "sys.argv", ["create_episode_package.py", "S02E04", "Test episode",
                             "--output", str(root / "out")]
            ):
                self.assertEqual(create_episode_package.main(), 0)
            metadata = json.loads((root / "out/S02E04/episode.json").read_text())
            self.assertEqual(metadata["season_id"], "S02")
            self.assertEqual(metadata["episode_id"], "S02E04")
            self.assertEqual(metadata["title"], "Test episode")
            self.assertEqual(metadata["status"], "DRAFT")

    def test_refuses_invalid_episode_id(self):
        with patch("sys.argv", ["create_episode_package.py", "S04E01", "Bad"]):
            with self.assertRaises(SystemExit) as exc:
                create_episode_package.main()
            self.assertEqual(exc.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
