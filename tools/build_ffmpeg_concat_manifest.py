#!/usr/bin/env python3
"""Build a deterministic FFmpeg concat manifest from an episode edit decision list.

This prepares an edit; it does not render. Inputs should already be normalized
to compatible streams/codecs before using FFmpeg concat demuxer with -c copy.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def ffconcat_quote(value: str) -> str:
    # FFmpeg concat demuxer uses single-quoted strings; escape embedded quote
    # using the documented shell-like sequence.
    return "'" + value.replace("'", "'\\''") + "'"


def build_manifest(edit_csv: Path, media_root: Path, output: Path) -> dict:
    errors: list[str] = []
    entries: list[tuple[str, str, str]] = []
    try:
        with edit_csv.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {"order", "source_filename", "in_time", "out_time"}
            missing = required - set(reader.fieldnames or [])
            if missing:
                raise ValueError("Missing CSV columns: " + ", ".join(sorted(missing)))
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        return {"result": "FAIL", "errors": [str(exc)], "entry_count": 0}

    def sort_key(row):
        try:
            return int(row["order"])
        except (ValueError, TypeError):
            return 10**12

    rows.sort(key=sort_key)
    seen_orders: set[int] = set()
    for row_no, row in enumerate(rows, 2):
        try:
            order = int(row["order"])
        except (ValueError, TypeError):
            errors.append(f"CSV row {row_no}: order must be an integer")
            continue
        if order in seen_orders:
            errors.append(f"CSV row {row_no}: duplicate order {order}")
            continue
        seen_orders.add(order)
        filename = (row.get("source_filename") or "").strip()
        if not filename:
            errors.append(f"CSV row {row_no}: source_filename is blank")
            continue
        source = (media_root / filename).resolve()
        try:
            source.relative_to(media_root.resolve())
        except ValueError:
            errors.append(f"CSV row {row_no}: path escapes media root: {filename}")
            continue
        if not source.is_file():
            errors.append(f"CSV row {row_no}: media file not found: {filename}")
            continue
        start = (row.get("in_time") or "").strip()
        end = (row.get("out_time") or "").strip()
        if start and end:
            try:
                if float(start) < 0 or float(end) <= float(start):
                    raise ValueError
            except ValueError:
                errors.append(f"CSV row {row_no}: invalid in_time/out_time range")
                continue
        elif start or end:
            errors.append(f"CSV row {row_no}: provide both in_time and out_time, or leave both blank")
            continue
        entries.append((str(source), start, end))

    if not entries:
        errors.append("No valid edit entries found")
    if errors:
        return {"result": "FAIL", "errors": errors, "entry_count": len(entries)}

    lines = ["ffconcat version 1.0"]
    for source, start, end in entries:
        lines.append("file " + ffconcat_quote(source))
        if start:
            lines.append("inpoint " + start)
            lines.append("outpoint " + end)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "result": "PASS",
        "manifest": str(output),
        "entry_count": len(entries),
        "note": "Manifest prepared only. Confirm all streams are compatible before stream-copy concatenation."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edit_csv", type=Path)
    parser.add_argument("--media-root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path("edit/concat.ffconcat"))
    args = parser.parse_args()
    report = build_manifest(args.edit_csv, args.media_root, args.output)
    print(json.dumps(report, indent=2))
    return 1 if report["result"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
