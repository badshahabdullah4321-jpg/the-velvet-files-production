#!/usr/bin/env python3
"""Validate a Velvet Files episode package using only the Python standard library.

Usage:
  python tools/validate_episode_package.py path/to/S01E01

This checks package structure and cross-file references. It does not certify
creative quality, licensing, or whether media assets are visually acceptable.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_FILES = (
    "episode.json",
    "script.md",
    "scene_breakdown.csv",
    "shotlist.csv",
    "dialogue.csv",
    "assets/manifest.csv",
    "subtitles/en.srt",
)
ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{2,80}$")
SRT_TIME_RE = re.compile(
    r"^(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> "
    r"(\d{2}):(\d{2}):(\d{2}),(\d{3})$"
)


def read_csv(path: Path, required: set[str], errors: list[str]) -> list[dict[str, str]]:
    if not path.is_file():
        errors.append(f"Missing file: {path}")
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = set(reader.fieldnames or [])
            missing = required - headers
            if missing:
                errors.append(f"{path}: missing columns: {', '.join(sorted(missing))}")
                return []
            return [dict(row) for row in reader]
    except (OSError, UnicodeError, csv.Error) as exc:
        errors.append(f"{path}: cannot read CSV: {exc}")
        return []


def timestamp_ms(value: str) -> tuple[int, int] | None:
    match = SRT_TIME_RE.match(value.strip())
    if not match:
        return None
    h1, m1, s1, ms1, h2, m2, s2, ms2 = map(int, match.groups())
    if m1 > 59 or s1 > 59 or m2 > 59 or s2 > 59:
        return None
    return (((h1 * 60 + m1) * 60 + s1) * 1000 + ms1,
            ((h2 * 60 + m2) * 60 + s2) * 1000 + ms2)


def validate_srt(path: Path, errors: list[str]) -> int:
    if not path.is_file():
        errors.append(f"Missing file: {path}")
        return 0
    try:
        content = path.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError) as exc:
        errors.append(f"{path}: cannot read subtitle file: {exc}")
        return 0
    if not content:
        errors.append(f"{path}: subtitle file is empty")
        return 0

    blocks = re.split(r"\n\s*\n", content)
    previous_end = -1
    count = 0
    for block_no, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or not lines[0].strip().isdigit():
            errors.append(f"{path}: block {block_no}: invalid SRT block/index")
            continue
        times = timestamp_ms(lines[1])
        if times is None:
            errors.append(f"{path}: block {block_no}: invalid timestamp")
            continue
        start, end = times
        if end <= start:
            errors.append(f"{path}: block {block_no}: end must be after start")
        if start < previous_end:
            errors.append(f"{path}: block {block_no}: overlaps previous subtitle")
        if not any(line.strip() for line in lines[2:]):
            errors.append(f"{path}: block {block_no}: missing subtitle text")
        previous_end = end
        count += 1
    return count


def validate_episode(root: Path) -> tuple[list[str], dict[str, Any]]:
    errors: list[str] = []
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    episode_path = root / "episode.json"
    episode: dict[str, Any] = {}
    if episode_path.is_file():
        try:
            episode = json.loads(episode_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"episode.json: invalid JSON: {exc}")

    for key in ("season_id", "episode_id", "title", "target_runtime_minutes", "status"):
        if not episode.get(key):
            errors.append(f"episode.json: missing required value: {key}")
    runtime = episode.get("target_runtime_minutes")
    if runtime is not None and (not isinstance(runtime, (int, float)) or not 15 <= runtime <= 20):
        errors.append("episode.json: target_runtime_minutes must be between 15 and 20")
    if episode.get("status") not in {"DRAFT", "REVIEW", "APPROVED", "REJECTED", "BLOCKED"}:
        errors.append("episode.json: status must be DRAFT, REVIEW, APPROVED, REJECTED, or BLOCKED")

    scenes = read_csv(root / "scene_breakdown.csv",
                      {"scene_id", "location_id", "estimated_duration_seconds"}, errors)
    shots = read_csv(root / "shotlist.csv",
                     {"shot_id", "scene_id", "visual_asset_id"}, errors)
    dialogue = read_csv(root / "dialogue.csv",
                        {"line_id", "scene_id", "speaker_id", "text"}, errors)
    assets = read_csv(root / "assets/manifest.csv",
                      {"asset_id", "asset_type", "filename", "rights_status", "status"}, errors)

    scene_ids = {row.get("scene_id", "").strip() for row in scenes}
    if not scenes:
        errors.append("scene_breakdown.csv: at least one scene is required")
    for label, rows, key in (("scene", scenes, "scene_id"),
                             ("shot", shots, "shot_id"),
                             ("dialogue line", dialogue, "line_id"),
                             ("asset", assets, "asset_id")):
        values = [row.get(key, "").strip() for row in rows]
        if any(not value for value in values):
            errors.append(f"{label} rows must have non-empty {key}")
        if len(values) != len(set(values)):
            errors.append(f"{label} IDs must be unique ({key})")
        for value in values:
            if value and not ID_RE.match(value):
                errors.append(f"Invalid {key}: {value}")

    for row in shots:
        if row.get("scene_id", "").strip() not in scene_ids:
            errors.append(f"shot {row.get('shot_id')}: references unknown scene_id")
    for row in dialogue:
        if row.get("scene_id", "").strip() not in scene_ids:
            errors.append(f"dialogue line {row.get('line_id')}: references unknown scene_id")

    asset_ids = {row.get("asset_id", "").strip() for row in assets}
    for row in shots:
        asset_id = row.get("visual_asset_id", "").strip()
        if asset_id and asset_id not in asset_ids:
            errors.append(f"shot {row.get('shot_id')}: unknown visual_asset_id {asset_id}")
    for row in assets:
        if row.get("rights_status", "").strip().upper() not in {
            "VERIFIED", "PENDING", "RESTRICTED", "UNKNOWN"
        }:
            errors.append(f"asset {row.get('asset_id')}: invalid rights_status")
        filename = row.get("filename", "").strip()
        if filename and not (root / "assets" / filename).is_file():
            errors.append(f"asset {row.get('asset_id')}: file not found: assets/{filename}")

    subtitle_count = validate_srt(root / "subtitles/en.srt", errors)
    summary = {
        "episode_id": episode.get("episode_id"),
        "scene_count": len(scenes),
        "shot_count": len(shots),
        "dialogue_line_count": len(dialogue),
        "asset_count": len(assets),
        "subtitle_cue_count": subtitle_count,
        "error_count": len(errors),
        "result": "PASS" if not errors else "FAIL",
    }
    return errors, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode_dir", type=Path, help="Episode package directory")
    args = parser.parse_args()
    root = args.episode_dir.resolve()
    if not root.is_dir():
        print(f"ERROR: not a directory: {root}", file=sys.stderr)
        return 2
    errors, summary = validate_episode(root)
    print(json.dumps(summary, indent=2))
    if errors:
        print("\nValidation errors:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("\nPackage structure and references are valid. Human creative, rights, and media QC remain mandatory.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
