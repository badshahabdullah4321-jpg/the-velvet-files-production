#!/usr/bin/env python3
"""Create a new episode package by copying the checked-in template."""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "episode-package"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode_id", help="Episode ID, e.g. S01E01")
    parser.add_argument("title", help="Working episode title")
    parser.add_argument("--output", type=Path, default=ROOT / "episodes",
                        help="Parent directory for the new package")
    args = parser.parse_args()

    match = re.fullmatch(r"(S0[1-3])E0[1-8]", args.episode_id)
    if not match:
        parser.error("episode_id must be S01E01 through S03E08")
    if not args.title.strip():
        parser.error("title cannot be blank")

    destination = args.output / args.episode_id
    if destination.exists():
        parser.error(f"refusing to overwrite existing package: {destination}")
    if not TEMPLATE.is_dir():
        parser.error(f"template directory is missing: {TEMPLATE}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE, destination)
    metadata_path = destination / "episode.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata.update({
        "season_id": match.group(1),
        "episode_id": args.episode_id,
        "title": args.title.strip(),
        "status": "DRAFT",
        "canon_version": "UNSET"
    })
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Created draft package: {destination}")
    print("Next: replace placeholders, add scenes/assets, then run validate_episode_package.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
