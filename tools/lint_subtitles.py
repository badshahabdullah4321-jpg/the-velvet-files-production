#!/usr/bin/env python3
"""Lint an SRT subtitle file for timing, overlap, line length and reading speed."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TIME = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})$")


def parse_time(value: str) -> int | None:
    match = TIME.match(value.strip())
    if not match:
        return None
    h1, m1, s1, ms1, h2, m2, s2, ms2 = map(int, match.groups())
    if m1 > 59 or s1 > 59 or m2 > 59 or s2 > 59:
        return None
    start = ((h1 * 60 + m1) * 60 + s1) * 1000 + ms1
    end = ((h2 * 60 + m2) * 60 + s2) * 1000 + ms2
    return (start, end)


def lint_srt(path: Path, max_line_chars: int = 42, max_cps: float = 20.0) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        raw = path.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError) as exc:
        return {"result": "FAIL", "errors": [f"Cannot read SRT: {exc}"], "warnings": [], "cue_count": 0}
    if not raw:
        return {"result": "FAIL", "errors": ["SRT file is empty"], "warnings": [], "cue_count": 0}

    blocks = re.split(r"\n\s*\n", raw)
    previous_end = -1
    valid_cues = 0
    for number, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or not lines[0].strip().isdigit():
            errors.append(f"Cue {number}: invalid index or missing text")
            continue
        times = parse_time(lines[1])
        if times is None:
            errors.append(f"Cue {number}: invalid timestamp")
            continue
        start, end = times
        if end <= start:
            errors.append(f"Cue {number}: end must be after start")
            continue
        if start < previous_end:
            errors.append(f"Cue {number}: overlaps previous cue")
        text_lines = [line.strip() for line in lines[2:] if line.strip()]
        if not text_lines:
            errors.append(f"Cue {number}: empty subtitle text")
            continue
        duration = (end - start) / 1000
        chars = sum(len(line) for line in text_lines)
        cps = chars / duration
        for line_no, line in enumerate(text_lines, 1):
            if len(line) > max_line_chars:
                warnings.append(f"Cue {number}, line {line_no}: {len(line)} chars exceeds {max_line_chars}")
        if cps > max_cps:
            warnings.append(f"Cue {number}: reading speed {cps:.1f} chars/sec exceeds {max_cps:.1f}")
        previous_end = end
        valid_cues += 1

    return {
        "result": "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS"),
        "cue_count": valid_cues,
        "max_line_chars": max_line_chars,
        "max_reading_speed_chars_per_second": max_cps,
        "errors": errors,
        "warnings": warnings,
        "human_proofreading_required": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("srt", type=Path)
    parser.add_argument("--max-line-chars", type=int, default=42)
    parser.add_argument("--max-cps", type=float, default=20.0)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    if args.max_line_chars < 1 or args.max_cps <= 0:
        parser.error("limits must be positive")
    report = lint_srt(args.srt, args.max_line_chars, args.max_cps)
    output = json.dumps(report, indent=2)
    print(output)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(output + "\n", encoding="utf-8")
    return 1 if report["result"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
