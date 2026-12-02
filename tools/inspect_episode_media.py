#!/usr/bin/env python3
"""Inspect a finished episode MP4 with ffprobe; no GPU or Python packages required.

Usage:
  python tools/inspect_episode_media.py path/to/episode.mp4
  python tools/inspect_episode_media.py path/to/episode.mp4 --json-out qc/media-report.json

Requires ffprobe (normally installed with FFmpeg). This is technical preflight,
not creative, continuity, rights, or human listening/visual approval.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def probe_media(path: Path) -> dict[str, Any]:
    executable = shutil.which("ffprobe")
    if not executable:
        raise RuntimeError("ffprobe not found; install FFmpeg or add ffprobe to PATH")
    command = [
        executable, "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(path)
    ]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        detail = completed.stderr.strip() or f"ffprobe exited {completed.returncode}"
        raise RuntimeError(detail)
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"ffprobe returned invalid JSON: {exc}") from exc


def inspect(path: Path, data: dict[str, Any]) -> dict[str, Any]:
    streams = data.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    errors: list[str] = []
    warnings: list[str] = []

    if not path.is_file():
        errors.append("Media file does not exist")
        size_bytes = None
    else:
        size_bytes = path.stat().st_size
        if size_bytes == 0:
            errors.append("Media file is empty")

    if video is None:
        errors.append("No video stream found")
        width = height = None
        duration = None
        frame_rate = None
        video_codec = None
    else:
        width = video.get("width")
        height = video.get("height")
        video_codec = video.get("codec_name")
        try:
            duration = float(video.get("duration") or data.get("format", {}).get("duration"))
        except (TypeError, ValueError):
            duration = None
        rate = video.get("avg_frame_rate") or video.get("r_frame_rate")
        try:
            numerator, denominator = rate.split("/", 1)
            frame_rate = float(numerator) / float(denominator)
        except (AttributeError, ValueError, ZeroDivisionError):
            frame_rate = None

        if width != 1920 or height != 1080:
            errors.append(f"Expected 1920x1080 video; found {width}x{height}")
        if width and height and width / height != 16 / 9:
            errors.append("Video aspect ratio is not 16:9")
        if duration is None:
            errors.append("Video duration could not be determined")
        elif not 900 <= duration <= 1200:
            errors.append(f"Episode duration must be 900–1200 seconds; found {duration:.2f}")
        if not video_codec:
            errors.append("Video codec is missing")
        elif video_codec != "h264":
            warnings.append(f"Expected H.264 delivery; found {video_codec}")
        if frame_rate is None:
            warnings.append("Frame rate could not be determined")

    if not audio:
        errors.append("No audio stream found")
    else:
        audio_codecs = sorted({s.get("codec_name", "unknown") for s in audio})
        if "aac" not in audio_codecs:
            warnings.append("Delivery target is AAC audio; found " + ", ".join(audio_codecs))
        for index, stream in enumerate(audio, 1):
            audio_duration_value = stream.get("duration")
            if audio_duration_value is None:
                warnings.append(f"Audio stream {index} duration is unavailable; audio/video alignment requires manual review")
                continue
            try:
                audio_duration = float(audio_duration_value)
            except (TypeError, ValueError):
                errors.append(f"Audio stream {index} duration is invalid")
                continue
            if duration is not None and abs(audio_duration - duration) > 1.0:
                errors.append(
                    f"Audio stream {index} duration differs from video by more than 1 second "
                    f"(audio {audio_duration:.2f}s, video {duration:.2f}s)"
                )

    format_info = data.get("format") or {}
    format_name = format_info.get("format_name", "")
    if "mp4" not in format_name and "mov" not in format_name:
        warnings.append(f"Container is not identified as MP4/MOV: {format_name or 'unknown'}")

    return {
        "file": str(path),
        "size_bytes": size_bytes,
        "duration_seconds": duration,
        "width": width,
        "height": height,
        "frame_rate": frame_rate,
        "video_codec": video_codec,
        "audio_stream_count": len(audio),
        "container": format_name,
        "errors": errors,
        "warnings": warnings,
        "result": "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS"),
        "human_review_required": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    path = args.media.resolve()
    if not path.is_file():
        print(f"ERROR: media file not found: {path}", file=sys.stderr)
        return 2
    try:
        report = inspect(path, probe_media(path))
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, indent=2)
    print(rendered)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(rendered + "\n", encoding="utf-8")
    return 1 if report["result"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
