#!/usr/bin/env python3
"""Optional SpeechBrain ECAPA-TDNN speaker-verification adapter.

Requires: pip install speechbrain torchaudio. Needs an approved reference voice
recording for the fictional speaker and the clip's isolated dialogue audio.
"""
from __future__ import annotations
import hashlib, json, os, sys
from pathlib import Path

def main():
    p=json.load(sys.stdin); root=Path(p["asset_root"])
    speaker=p.get("expectations",{}).get("expected_speaker")
    refs=p.get("references",{}).get("voice_reference_paths",{})
    audio=p.get("audio_path")
    if not speaker or speaker not in refs or not audio:
        print(json.dumps({"status":"NOT_RUN","detail":"Expected speaker, approved voice reference path, and isolated dialogue audio are required"})); return
    ref=root/refs[speaker]; clip_audio=root/audio
    if not ref.is_file() or not clip_audio.is_file():
        print(json.dumps({"status":"NOT_RUN","detail":"Reference voice or clip dialogue audio file is missing"})); return
    try:
        from speechbrain.inference.speaker import SpeakerRecognition
        model=SpeakerRecognition.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb",savedir="pretrained_models/spkrec-ecapa-voxceleb")
        score,prediction=model.verify_files(str(ref),str(clip_audio))
        score=float(score.squeeze().cpu().item())
        same=bool(prediction.squeeze().cpu().item())
    except Exception as exc:
        print(json.dumps({"status":"NOT_RUN","detail":f"SpeechBrain ECAPA adapter unavailable: {exc}"})); return
    # SpeakerBrain's default verification decision is retained as a signal, not treated
    # as a calibrated production threshold for synthetic voices.
    print(json.dumps({"status":"REVIEW","detail":"ECAPA similarity computed; synthetic-character voice threshold must be calibrated on approved audition/reference samples before PASS/FAIL routing","confidence":score,"model":"speechbrain/spkrec-ecapa-voxceleb","model_license":"Apache-2.0","model_prediction":same,"evidence_id":hashlib.sha256((str(speaker)+str(score)+str(clip_audio)).encode()).hexdigest()}))

if __name__=="__main__": main()
