#!/usr/bin/env python3
"""Apply only reviewed, deterministic repairs for known CI failure signatures.

Unknown failures are never edited. Repairs are made on a dedicated branch and
must pass CI before they can be merged/deployed.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import sys

def repair_srt_newlines(root: Path, log: str) -> bool:
    signature = ("Unable to open" in log and "subtitles.srt" in log) or ("Error initializing filter 'subtitles'" in log)
    if not signature:
        return False
    target = root / "tests" / "test_editing_render.py"
    if not target.exists():
        return False
    source = target.read_text(encoding="utf-8")
    old = r'"1\\n00:00:00,300 --> 00:00:02,500\\nTEST SUBTITLE\\n"'
    new = '"1\\n00:00:00,300 --> 00:00:02,500\\nTEST SUBTITLE\\n"'
    if old not in source:
        return False
    target.write_text(source.replace(old, new, 1), encoding="utf-8")
    return True

REPAIRS = [("srt-newline-encoding", repair_srt_newlines)]

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--log", type=Path, required=True)
    args = parser.parse_args()
    log = args.log.read_text(encoding="utf-8", errors="replace")
    for name, repair in REPAIRS:
        if repair(args.root, log):
            print(f"REPAIR_APPLIED={name}")
            return 0
    print("NO_SAFE_REPAIR: unknown signature or target does not match; no files changed.")
    return 3

if __name__ == "__main__":
    sys.exit(main())
