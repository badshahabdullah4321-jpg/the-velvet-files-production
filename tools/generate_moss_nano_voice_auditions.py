#!/usr/bin/env python3
"""Generate a small MOSS-TTS-Nano ONNX CPU audition pack from official built-in English presets.

This is a provider smoke test, not final casting. The Nano model has four built-in
English presets (Ava, Bella, Adam, Nathan); it does not create 14 bespoke voice designs.
"""
from pathlib import Path
import csv, json, subprocess, sys, wave

UPSTREAM = Path("vendor/MOSS-TTS-Nano")
OUT = Path("artifacts/voice-auditions-moss-nano")
OUT.mkdir(parents=True, exist_ok=True)

# Same line for a fair comparison; fictional dialogue only.
TEXT = ("We don't have the whole picture. We have enough to know someone wants us "
        "looking in the wrong direction. Stay calm, and listen carefully.")
VOICES = [
    ("Ava", "English female preset A"),
    ("Bella", "English female preset B"),
    ("Adam", "English male preset A"),
    ("Nathan", "English male preset B"),
]

rows = []
for voice, description in VOICES:
    target = OUT / f"{voice.lower()}_comparison.wav"
    command = [
        sys.executable, str(UPSTREAM / "infer_onnx.py"),
        "--voice", voice,
        "--text", TEXT,
        "--output-audio-path", str(target.resolve()),
        "--execution-provider", "cpu",
        "--cpu-threads", "2",
        "--max-new-frames", "240",
        "--sample-mode", "fixed",
        "--seed", "20261202",
    ]
    print(f"Generating {voice} ...", flush=True)
    subprocess.run(command, check=True, cwd=UPSTREAM)
    if not target.exists() or target.stat().st_size < 4096:
        raise RuntimeError(f"Missing or suspiciously small WAV: {target}")
    with wave.open(str(target), "rb") as wav:
        info = {
            "channels": wav.getnchannels(),
            "sample_rate": wav.getframerate(),
            "frames": wav.getnframes(),
            "duration_seconds": round(wav.getnframes() / wav.getframerate(), 2),
            "sample_width_bytes": wav.getsampwidth(),
        }
    rows.append({
        "preset": voice,
        "description": description,
        "file": target.name,
        "bytes": target.stat().st_size,
        **info,
        "status": "GENERATED_NOT_REVIEWED_NOT_APPROVED",
    })
    print(json.dumps(rows[-1]), flush=True)

with (OUT / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

(OUT / "README.txt").write_text(
    "MOSS-TTS-Nano ONNX CPU comparison pack.\n"
    "Four official built-in English presets only: Ava, Bella, Adam, Nathan.\n"
    "Same fictional line for comparison. These are not bespoke character voices.\n"
    "Status: GENERATED_NOT_REVIEWED_NOT_APPROVED. User listening and casting approval required.\n",
    encoding="utf-8",
)
print(f"SUCCESS: {len(rows)} WAV auditions generated in {OUT}", flush=True)
