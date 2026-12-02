from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from validate_dialogue_voice import validate_dialogue  # noqa: E402


class DialogueVoiceTests(unittest.TestCase):
    def make_csv(self, rows):
        temp = tempfile.TemporaryDirectory()
        path = Path(temp.name) / "dialogue.csv"
        fields = ["line_id", "scene_id", "speaker_id", "text", "pronunciation_notes",
                  "delivery_note", "voice_profile_id", "audio_filename", "status"]
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        self.addCleanup(temp.cleanup)
        return path

    def row(self, **overrides):
        row = {"line_id": "S01E01-L001", "scene_id": "S01E01-SC001",
               "speaker_id": "CHARACTER-01", "text": "We need to leave.",
               "pronunciation_notes": "", "delivery_note": "",
               "voice_profile_id": "VOICE-01", "audio_filename": "line001.wav",
               "status": "APPROVED"}
        row.update(overrides)
        return row

    def test_approved_line_with_voice_and_audio_passes(self):
        report = validate_dialogue(self.make_csv([self.row()]))
        self.assertEqual(report["result"], "PASS")
        self.assertEqual(report["approved_lines_with_profile_and_audio"], 1)

    def test_missing_voice_or_audio_warns_for_draft(self):
        report = validate_dialogue(self.make_csv([
            self.row(status="DRAFT", voice_profile_id="", audio_filename="")
        ]))
        self.assertEqual(report["result"], "PASS_WITH_WARNINGS")

    def test_approved_line_without_audio_fails(self):
        report = validate_dialogue(self.make_csv([self.row(audio_filename="")]))
        self.assertEqual(report["result"], "FAIL")

    def test_duplicate_line_id_fails(self):
        report = validate_dialogue(self.make_csv([self.row(), self.row()]))
        self.assertTrue(any("duplicate line_id" in item for item in report["errors"]))

    def test_one_speaker_multiple_voice_profiles_warns(self):
        report = validate_dialogue(self.make_csv([
            self.row(status="DRAFT"),
            self.row(line_id="S01E01-L002", status="DRAFT", voice_profile_id="VOICE-02")
        ]))
        self.assertTrue(any("multiple voice profiles" in item for item in report["warnings"]))


if __name__ == "__main__":
    unittest.main()
