#!/usr/bin/env python3
"""Fail-closed technical QC for MOSS-TTS-Nano audition WAVs (not subjective casting)."""
from pathlib import Path
import csv, json
import numpy as np
import soundfile as sf

ROOT = Path("artifacts/voice-auditions-moss-nano")
manifest = ROOT / "manifest.csv"
if not manifest.is_file():
    raise SystemExit("QC FAIL: manifest.csv missing")

with manifest.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

if len(rows) != 4:
    raise SystemExit(f"QC FAIL: expected 4 preset WAVs, found {len(rows)}")

report = []
failures = []
for row in rows:
    path = ROOT / row["file"]
    if not path.is_file():
        failures.append(f"{row['preset']}: WAV missing")
        continue
    try:
        audio, sr = sf.read(path, dtype="float32", always_2d=True)
        if audio.size == 0:
            raise ValueError("empty audio")
        finite = np.isfinite(audio)
        if not finite.all():
            raise ValueError("NaN/Inf samples")
        peak = float(np.max(np.abs(audio)))
        rms = float(np.sqrt(np.mean(np.square(audio, dtype=np.float64))))
        clipped_fraction = float(np.mean(np.abs(audio) >= 0.999))
        near_silence_fraction = float(np.mean(np.abs(audio) < 1e-4))
        duration = len(audio) / sr
        checks = {
            "duration_1_to_30s": 1.0 <= duration <= 30.0,
            "sample_rate_24k_to_48k": 24000 <= sr <= 48000,
            "channels_1_or_2": audio.shape[1] in (1, 2),
            "audible_rms": rms >= 0.001,
            "not_excessively_clipped": clipped_fraction < 0.005,
            "not_mostly_silent": near_silence_fraction < 0.90,
        }
        failed = [name for name, passed in checks.items() if not passed]
        if failed:
            failures.append(f"{row['preset']}: " + ", ".join(failed))
        report.append({
            "preset": row["preset"], "file": path.name, "sample_rate": sr,
            "channels": audio.shape[1], "duration_seconds": round(duration, 2),
            "rms": round(rms, 5), "peak": round(peak, 5),
            "clipped_fraction": round(clipped_fraction, 6),
            "near_silence_fraction": round(near_silence_fraction, 4),
            "checks": checks,
        })
    except Exception as exc:
        failures.append(f"{row['preset']}: {type(exc).__name__}: {exc}")

(ROOT / "qc-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
if failures:
    print("MOSS audition technical QC: FAIL")
    for item in failures:
        print(f"- {item}")
    raise SystemExit(1)
print(f"MOSS audition technical QC: PASS ({len(report)}/4 WAV files)")
print("Note: technical QC does not judge acting quality, distinctiveness, licensing, or user approval.")
