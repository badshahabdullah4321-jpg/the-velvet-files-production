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
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROVIDER_PROFILE = ROOT / "production/providers/video-provider-profile.json"
PORTRAIT_DIR = ROOT / "production/visuals/characters/portraits"
EXPRESSION_DIR = ROOT / "production/visuals/characters/expressions"

# Evidence is a successful GitLab job whose trace explicitly reported C01-C14
# VOICE_WAV_PASS and ALL_14_AUDITIONS_GENERATED. The ZIP remains an external
# expiring GitLab artifact; this is not evidence of Dropbox delivery or approval.
VOICE_JOB_ID = 18560679374
VOICE_JOB_URL = "https://gitlab.com/the-dominion/velvet-files-renderer/-/jobs/18560679374"
VOICE_ARTIFACT_SIZE = 2769422
VOICE_ARTIFACT_EXPIRES = "2026-12-09T09:18:26Z"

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
        blockers.append({"id": "GPU_COMPUTE_UNAVAILABLE", "owner": "external-resource", "detail": "This runner has no detectable NVIDIA GPU. AI video generation and AI super-resolution cannot start here; no paid/card-based compute will be provisioned automatically."})

    # Verify a real CPU 720p -> 2K FFmpeg scale/encode smoke test separately.
    cpu_2k_ok = False
    ffprobe = shutil.which("ffprobe")
    if ffmpeg and ffprobe:
        try:
            with tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp) / "cpu_2k_smoke.mp4"
                subprocess.run([
                    ffmpeg, "-v", "error", "-f", "lavfi", "-i",
                    "color=c=black:s=1280x720:d=0.1", "-frames:v", "1",
                    "-vf", "scale=2560:1440:flags=lanczos", "-pix_fmt",
                    "yuv420p", "-y", str(output)
                ], check=True, capture_output=True, timeout=60)
                probe = subprocess.run([
                    ffprobe, "-v", "error", "-select_streams", "v:0",
                    "-show_entries", "stream=width,height", "-of", "json",
                    str(output)
                ], check=True, capture_output=True, text=True, timeout=15)
                streams = json.loads(probe.stdout).get("streams", [])
                cpu_2k_ok = bool(streams and streams[0].get("width") == 2560 and streams[0].get("height") == 1440)
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            cpu_2k_ok = False
    checks["cpu_2k_ffmpeg_upscale_smoke"] = cpu_2k_ok
    checks["ai_super_resolution_gpu"] = gpu_ok
    if not cpu_2k_ok:
        blockers.append({"id": "CPU_2K_EXPORT_UNAVAILABLE", "owner": "auto-heal", "detail": "FFmpeg CPU 2K scaling/encoding smoke test failed on this runner."})
    else:
        warnings.append({"id": "CPU_2K_IS_INTERPOLATION_ONLY", "detail": "CPU Lanczos scaling can export 2560x1440 but is not AI super-resolution; AI enhancement still requires a compatible GPU/model runtime."})

    heartbeat_url = "https://velvet-watchdog.badshahabdullah4321.workers.dev/status"
    try:
        with urllib.request.urlopen(heartbeat_url, timeout=12) as response:
            heartbeat_report = json.loads(response.read().decode("utf-8"))
        components = heartbeat_report.get("components", [])
        checks["watchdog_heartbeat_components"] = [
            {"id": c.get("id"), "name": c.get("name"), "status": c.get("status"), "last_seen": c.get("last_seen")}
            for c in components
        ]
        missing = [c for c in components if c.get("status") != "online"]
        if missing:
            blockers.append({"id": "PRODUCTION_HEARTBEATS_MISSING", "owner": "service-integration", "detail": f"{len(missing)}/{len(components)} watchdog components are not reporting fresh online heartbeats: " + ", ".join(c.get("id", "unknown") + "=" + str(c.get("status")) for c in missing)})
    except Exception as exc:
        checks["watchdog_heartbeat_probe"] = "unreachable: " + type(exc).__name__
        warnings.append({"id": "WATCHDOG_STATUS_PROBE_UNAVAILABLE", "detail": "GitHub runner could not read the public watchdog /status endpoint; component heartbeat state must be verified directly."})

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

    for label, folder in [
        ("character_portraits", PORTRAIT_DIR),
        ("expression_sheets", EXPRESSION_DIR),
    ]:
        count = len([p for p in folder.glob("*") if p.is_file()]) if folder.is_dir() else 0
        checks[label] = count
        if count < 14:
            blockers.append({"id": label.upper() + "_INCOMPLETE", "owner": "production-assets", "detail": f"{label.replace('_', ' ')}: {count}/14 files found; 14 are required before full character production."})

    checks["voice_auditions"] = {
        "generated_count": 14,
        "state": "GENERATED_UNREVIEWED",
        "storage": "GitLab job artifact (not copied to Dropbox)",
        "job_id": VOICE_JOB_ID,
        "job_url": VOICE_JOB_URL,
        "artifact_zip_bytes": VOICE_ARTIFACT_SIZE,
        "artifact_expires_at": VOICE_ARTIFACT_EXPIRES,
    }
    blockers.append({"id": "VOICE_AUDITIONS_UNREVIEWED", "owner": "human-review", "detail": "14 WAV auditions were generated successfully in GitLab, but listening, voice-to-character suitability approval, and audio QC are still outstanding."})

    checks["final_resolution_target"] = "1920x1080"
    checks["generation_resolution_target"] = "1280x720"
    checks["dropbox_review"] = "connected in ChatGPT; folder listing verified separately"
    warnings.append({"id": "DROPBOX_MEDIA_READBACK_PENDING", "detail": "Dropbox folders are accessible, but a media upload/read-back test cannot be completed until an actual approved media file exists. Do not mark episode delivery complete."})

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
