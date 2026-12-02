#!/usr/bin/env python3
"""MOSS-TTS-Nano ONNX CPU voice-reference audition renderer.

MOSS-TTS-Nano's documented ONNX path is voice cloning from a reference audio
file, not text-prompted custom voice design. This script therefore requires
14 approved fictional-character reference recordings; it never invents them.
"""
from pathlib import Path
import csv, json, subprocess, sys, wave

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "vendor/MOSS-TTS-Nano"
MANIFEST = ROOT / "production/voice-auditions/moss-reference-inputs.csv"
OUT = ROOT / "artifacts/voice-auditions-moss-nano"
OUT.mkdir(parents=True, exist_ok=True)

def main():
    if not MANIFEST.is_file():
        raise SystemExit("BLOCKED: reference manifest missing; do not generate or substitute voices.")
    with MANIFEST.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 14:
        raise SystemExit(f"BLOCKED: expected 14 approved reference rows, found {len(rows)}.")
    seen = set()
    for row in rows:
        cid = row.get("character_id", "").strip()
        ref = (ROOT / row.get("reference_audio_path", "").strip()).resolve()
        dialogue = row.get("dialogue_text", "").strip()
        if not cid or cid in seen or not dialogue or not ref.is_file():
            raise SystemExit(f"BLOCKED: invalid/duplicate row or missing reference audio for {cid or 'unknown'}.")
        seen.add(cid)
    if not (UPSTREAM / "infer_onnx.py").is_file():
        raise SystemExit("BLOCKED: official MOSS-TTS-Nano source is not checked out.")
    output_rows = []
    for row in rows:
        cid = row["character_id"].strip()
        ref = (ROOT / row["reference_audio_path"].strip()).resolve()
        target = OUT / f"{cid.lower()}_moss_reference_audition.wav"
        command = [
            sys.executable, str((UPSTREAM / "infer_onnx.py").resolve()),
            "--prompt-audio-path", str(ref),
            "--text", row["dialogue_text"].strip(),
            "--output-audio-path", str(target.resolve()),
            "--execution-provider", "cpu",
            "--cpu-threads", "2",
            "--max-new-frames", "375",
            "--sample-mode", "fixed",
            "--seed", "20261202",
        ]
        print(f"Rendering {cid} from approved reference audio ...", flush=True)
        subprocess.run(command, check=True, cwd=UPSTREAM)
        if not target.is_file() or target.stat().st_size < 4096:
            raise RuntimeError(f"No valid WAV created for {cid}")
        with wave.open(str(target), "rb") as wav:
            meta = {"channels":wav.getnchannels(),"sample_rate":wav.getframerate(),
                    "frames":wav.getnframes(),"duration_seconds":round(wav.getnframes()/wav.getframerate(),2)}
        output_rows.append({"character_id":cid,"reference_audio_path":row["reference_audio_path"],
                            "output_file":target.name,"bytes":target.stat().st_size,**meta,
                            "status":"GENERATED_NOT_REVIEWED_NOT_APPROVED"})
    with (OUT / "manifest.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(output_rows[0])); writer.writeheader(); writer.writerows(output_rows)
    print(json.dumps({"status":"GENERATED_NOT_REVIEWED_NOT_APPROVED","count":len(output_rows)},indent=2))

if __name__ == "__main__":
    main()
