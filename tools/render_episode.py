#!/usr/bin/env python3
"""Render an ordered FFmpeg concat manifest to a 1080p H.264/AAC episode master.

The edit list controls shot order and optional in/out trims. This tool performs
technical assembly only; it does not invent shots, music, subtitles, or creative QC.
"""
from __future__ import annotations
import argparse, json, shutil, subprocess, sys
from pathlib import Path
try:
    from .inspect_episode_media import probe_media, inspect
except ImportError:
    from inspect_episode_media import probe_media, inspect

VIDEO_FILTER = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30"

def build_command(ffmpeg: str, manifest: Path, output: Path) -> list[str]:
    return [
        ffmpeg, "-hide_banner", "-y", "-safe", "0", "-f", "concat",
        "-i", str(manifest), "-map", "0:v:0", "-map", "0:a?",
        "-vf", VIDEO_FILTER, "-c:v", "libx264", "-preset", "medium",
        "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-movflags", "+faststart", "-max_muxing_queue_size", "2048",
        str(output)
    ]

def render(manifest: Path, output: Path, ffmpeg: str | None = None) -> dict:
    manifest = manifest.resolve()
    output = output.resolve()
    if not manifest.is_file() or manifest.stat().st_size == 0:
        return {"result":"FAIL","errors":["Concat manifest is missing or empty"],"rendered":False}
    executable = ffmpeg or shutil.which("ffmpeg")
    if not executable:
        return {"result":"FAIL","errors":["ffmpeg not found; install FFmpeg or add it to PATH"],"rendered":False}
    output.parent.mkdir(parents=True, exist_ok=True)
    command = build_command(executable, manifest, output)
    try:
        proc = subprocess.run(command, capture_output=True, text=True, check=False)
    except OSError as exc:
        return {"result":"FAIL","errors":[str(exc)],"rendered":False}
    if proc.returncode != 0:
        return {"result":"FAIL","errors":[proc.stderr[-4000:] or f"ffmpeg exited {proc.returncode}"],"rendered":False}
    if not output.is_file() or output.stat().st_size == 0:
        return {"result":"FAIL","errors":["FFmpeg returned success but output is missing or empty"],"rendered":False}
    try:
        report = inspect(output, probe_media(output))
    except RuntimeError as exc:
        return {"result":"FAIL","errors":[str(exc)],"rendered":True,"output":str(output)}
    return {
        "result":"PASS" if report["result"] == "PASS" else "FAIL",
        "rendered":True, "output":str(output), "media_qc":report,
        "errors":report["errors"], "warnings":report["warnings"],
        "note":"Technical render only. Watermark scan, creative QC, full decode, and human episode approval remain separate mandatory gates."
    }

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=render(a.manifest,a.output)
    print(json.dumps(result,indent=2))
    return 0 if result["result"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())
