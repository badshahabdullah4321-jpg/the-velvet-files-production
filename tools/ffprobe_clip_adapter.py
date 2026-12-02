#!/usr/bin/env python3
"""Built-in ffprobe adapter for per-clip technical evidence; reads one JSON job on stdin."""
from __future__ import annotations
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

def safe_file(root: Path, value: str) -> Path:
    candidate = (root / value).resolve()
    if candidate != root.resolve() and root.resolve() not in candidate.parents:
        raise ValueError("Asset path escapes asset_root")
    if not candidate.is_file() or candidate.stat().st_size == 0:
        raise ValueError("Required media file is missing or empty")
    return candidate

def main() -> int:
    try:
        job=json.load(sys.stdin)
        root=Path(job["asset_root"]).resolve()
        clip=safe_file(root,str(job["clip_path"]))
        ffprobe=shutil.which("ffprobe")
        if not ffprobe:
            raise RuntimeError("ffprobe is not installed")
        proc=subprocess.run([ffprobe,"-v","error","-show_format","-show_streams","-of","json",str(clip)],capture_output=True,text=True,check=False)
        if proc.returncode:
            raise RuntimeError(proc.stderr[-1000:] or "ffprobe failed")
        media=json.loads(proc.stdout)
        streams=media.get("streams") or []
        video=next((s for s in streams if s.get("codec_type")=="video"),None)
        if not video:
            raise ValueError("Clip has no video stream")
        if video.get("width")!=1920 or video.get("height")!=1080:
            raise ValueError(f"Clip must be 1920x1080; got {video.get('width')}x{video.get('height')}")
        if video.get("width")*9 != video.get("height")*16:
            raise ValueError("Clip aspect ratio must be 16:9")
        duration=float(video.get("duration") or media.get("format",{}).get("duration") or 0)
        if duration<=0:
            raise ValueError("Clip duration is missing or invalid")
        audio_path=job.get("audio_path")
        if audio_path:
            safe_file(root,str(audio_path))
        elif not any(s.get("codec_type")=="audio" for s in streams):
            raise ValueError("No embedded audio stream or separate audio_path supplied")
        digest=hashlib.sha256()
        with clip.open("rb") as handle:
            for chunk in iter(lambda:handle.read(1024*1024),b""):
                digest.update(chunk)
        print(json.dumps({"status":"PASS","evidence_id":"ffprobe-sha256:"+digest.hexdigest(),
          "details":{"width":1920,"height":1080,"duration_seconds":duration,
          "video_codec":video.get("codec_name"),"audio_streams":sum(s.get("codec_type")=="audio" for s in streams),
          "separate_audio_supplied":bool(audio_path)}}))
        return 0
    except Exception as exc:
        print(json.dumps({"status":"FAIL","detail":str(exc)}))
        return 1

if __name__=="__main__":
    raise SystemExit(main())
