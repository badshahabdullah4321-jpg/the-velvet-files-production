#!/usr/bin/env python3
"""Fail-closed production readiness and blocker detector.

This detects missing prerequisites; it never invents capacity or auto-approves
providers, licensing, watermark status, or external storage.
"""
from __future__ import annotations
import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROVIDER_PROFILE = ROOT / "production/providers/video-provider-profile.json"
PORTRAIT_DIR = ROOT / "production/visuals/characters/portraits"
EXPRESSION_DIR = ROOT / "production/visuals/characters/expressions"
VOICE_DIR = ROOT / "artifacts/voice-auditions"

def check() -> dict:
    blockers: list[dict] = []
    warnings: list[dict] = []
    checks: dict[str, object] = {}

    ffmpeg = shutil.which("ffmpeg")
    checks["ffmpeg"] = bool(ffmpeg)
    if not ffmpeg:
        blockers.append({"id": "FFMPEG_MISSING", "owner": "auto-heal", "detail": "FFmpeg is not installed on this runner."})

    gpu = shutil.which("nvidia-smi")
    gpu_ok = False
    if gpu:
        proc = subprocess.run([gpu], capture_output=True, text=True, timeout=15)
        gpu_ok = proc.returncode == 0
    checks["local_gpu"] = gpu_ok
    if not gpu_ok:
        blockers.append({"id": "GPU_COMPUTE_UNAVAILABLE", "owner": "external-resource", "detail": "This runner has no detectable NVIDIA GPU. Video generation and 2K upscaling cannot start here; no paid/card-based compute will be provisioned automatically."})

    profile_ok = False
    if PROVIDER_PROFILE.is_file():
        try:
            profile = json.loads(PROVIDER_PROFILE.read_text(encoding="utf-8"))
            required_true = ["free_tier_confirmed", "no_card_required", "commercial_use_permitted", "no_watermark", "quota_documented"]
            profile_ok = (
                profile.get("status") == "verified"
                and all(profile.get(k) is True for k in required_true)
                and profile.get("price_per_second_usd") == 0
                and isinstance(profile.get("max_output_width"), (int, float))
                and profile.get("max_output_width", 0) >= 1280
                and isinstance(profile.get("max_output_height"), (int, float))
                and profile.get("max_output_height", 0) >= 720
            )
        except (OSError, ValueError, TypeError):
            profile_ok = False
    checks["720p_provider_profile_verified"] = profile_ok
    if not profile_ok:
        blockers.append({"id": "VIDEO_PROVIDER_NOT_VERIFIED", "owner": "external-resource", "detail": "No verified provider profile proves free/no-card access, commercial use, zero watermark, documented quota, and at least 720p output."})

    for label, folder, pattern in [
        ("character_portraits", PORTRAIT_DIR, "*"),
        ("expression_sheets", EXPRESSION_DIR, "*"),
        ("voice_auditions", VOICE_DIR, "*.wav"),
    ]:
        count = len([p for p in folder.glob(pattern) if p.is_file()]) if folder.is_dir() else 0
        checks[label] = count
        if count < 14:
            blockers.append({"id": label.upper() + "_INCOMPLETE", "owner": "production-assets", "detail": f"{label.replace('_', ' ')}: {count}/14 files found; 14 are required before full character production."})

    checks["final_resolution_target"] = "2560x1440"
    checks["generation_resolution_target"] = "1280x720"
    checks["dropbox_review"] = "connected in ChatGPT; not testable from GitHub runner"
    warnings.append({"id": "DROPBOX_RUNNER_PROBE_UNAVAILABLE", "detail": "Dropbox is connected in ChatGPT, but this runner has no verified Dropbox upload/read-back credential. Do not mark media delivery complete until a real upload and read-back test."})

    return {
        "status": "READY" if not blockers else "BLOCKED",
        "project": "The Velvet Files",
        "blocker_count": len(blockers),
        "blockers": blockers,
        "warnings": warnings,
        "checks": checks,
        "automation_policy": {
            "auto_heal": "Retry/restart only transient service or CI failures; never retry missing GPU/provider/assets.",
            "auto_correct": "Repair only deterministic allowlisted code failures, then rerun tests/QC; never fabricate credentials, licenses, media, or capacity.",
            "publishing": "HOLD until owner approval."
        }
    }

if __name__ == "__main__":
    report = check()
    out = Path(os.environ.get("BLOCKER_REPORT", "production-readiness-report.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["status"] == "READY" else 1)
