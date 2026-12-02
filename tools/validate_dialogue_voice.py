#!/usr/bin/env python3
"""Check dialogue CSV structure and voice-production readiness without audio tools."""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{2,80}$")
ALLOWED_STATUS = {"DRAFT", "LOCKED", "RECORDED", "REVIEW", "APPROVED", "REJECTED"}


def validate_dialogue(path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {"line_id", "scene_id", "speaker_id", "text", "voice_profile_id", "audio_filename", "status"}
            missing = required - set(reader.fieldnames or [])
            if missing:
                return {"result": "FAIL", "errors": ["Missing columns: " + ", ".join(sorted(missing))],
                        "warnings": [], "line_count": 0}
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        return {"result": "FAIL", "errors": [f"Cannot read dialogue CSV: {exc}"],
                "warnings": [], "line_count": 0}

    ids: set[str] = set()
    speaker_profiles: dict[str, set[str]] = defaultdict(set)
    ready = 0
    for row_no, row in enumerate(rows, 2):
        line_id = (row.get("line_id") or "").strip()
        scene_id = (row.get("scene_id") or "").strip()
        speaker = (row.get("speaker_id") or "").strip()
        text = (row.get("text") or "").strip()
        profile = (row.get("voice_profile_id") or "").strip()
        audio = (row.get("audio_filename") or "").strip()
        status = (row.get("status") or "").strip().upper()

        for label, value in (("line_id", line_id), ("scene_id", scene_id), ("speaker_id", speaker)):
            if not value:
                errors.append(f"Row {row_no}: {label} is required")
            elif not ID_RE.fullmatch(value):
                errors.append(f"Row {row_no}: invalid {label}: {value}")
        if line_id:
            if line_id in ids:
                errors.append(f"Row {row_no}: duplicate line_id {line_id}")
            ids.add(line_id)
        if not text:
            errors.append(f"Row {row_no}: dialogue text is empty")
        if status and status not in ALLOWED_STATUS:
            errors.append(f"Row {row_no}: invalid status {status}")
        if not profile:
            warnings.append(f"Row {row_no} ({line_id or 'no ID'}): voice_profile_id not assigned")
        elif speaker:
            speaker_profiles[speaker].add(profile)
        if not audio:
            warnings.append(f"Row {row_no} ({line_id or 'no ID'}): audio file not assigned")
        if status == "APPROVED":
            if not profile or not audio:
                errors.append(f"Row {row_no}: APPROVED line requires voice profile and audio filename")
            else:
                ready += 1

    for speaker, profiles in speaker_profiles.items():
        if len(profiles) > 1:
            warnings.append(f"Speaker {speaker} maps to multiple voice profiles: {', '.join(sorted(profiles))}")

    return {
        "result": "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS"),
        "line_count": len(rows),
        "approved_lines_with_profile_and_audio": ready,
        "errors": errors,
        "warnings": warnings,
        "human_audio_review_required": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogue_csv", type=Path)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    report = validate_dialogue(args.dialogue_csv)
    output = json.dumps(report, indent=2)
    print(output)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(output + "\n", encoding="utf-8")
    return 1 if report["result"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
