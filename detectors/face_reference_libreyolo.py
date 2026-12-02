#!/usr/bin/env python3
"""Optional LibreFaceRec adapter for matching fictional cast reference stills to clip frames.

Requires: pip install "libreyolo[onnx]" and ffmpeg. Reference images must be
approved, consented, original fictional-character assets. No real-person lookup.
"""
from __future__ import annotations
import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

def main():
    p=json.load(sys.stdin)
    shot=str(p.get("shot_id","unknown")); clip=Path(p["asset_root"])/p["clip_path"]
    refs=p.get("references",{}).get("character_reference_paths",{})
    if not refs:
        print(json.dumps({"status":"NOT_RUN","detail":"No approved character reference image paths supplied"})); return
    if not clip.is_file():
        print(json.dumps({"status":"NOT_RUN","detail":"Clip file missing"})); return
    threshold=os.getenv("VELVET_FACE_SIMILARITY_THRESHOLD")
    if not threshold:
        print(json.dumps({"status":"REVIEW","detail":"Set a threshold calibrated on labelled Velvet Files validation clips before automatic PASS"})); return
    try: threshold=float(threshold)
    except ValueError:
        print(json.dumps({"status":"NOT_RUN","detail":"Invalid VELVET_FACE_SIMILARITY_THRESHOLD"})); return
    if not 0.0 <= threshold <= 1.0:
        print(json.dumps({"status":"NOT_RUN","detail":"Face threshold must be between 0 and 1"})); return
    try:
        from libreyolo import LibreYOLO
        model=LibreYOLO("librefacerec-l.onnx")
    except Exception as exc:
        print(json.dumps({"status":"NOT_RUN","detail":f"LibreFaceRec unavailable: {exc}"})); return
    with tempfile.TemporaryDirectory() as td:
        pattern=str(Path(td)/"frame-%02d.jpg")
        proc=subprocess.run(["ffmpeg","-v","error","-i",str(clip),"-vf","fps=1/2,scale='min(960,iw)':-2","-frames:v","5",pattern,"-y"],capture_output=True,text=True)
        if proc.returncode:
            print(json.dumps({"status":"NOT_RUN","detail":"ffmpeg frame extraction failed: "+proc.stderr[-400:]})); return
        frames=sorted(Path(td).glob("frame-*.jpg"))
        if not frames:
            print(json.dumps({"status":"REVIEW","detail":"No frames extracted for face comparison"})); return
        results=[]
        for char_id, ref_path in refs.items():
            ref=Path(p["asset_root"])/ref_path
            if not ref.is_file():
                print(json.dumps({"status":"NOT_RUN","detail":f"Reference file missing for {char_id}"})); return
            scores=[]
            for frame in frames:
                try:
                    v=model.verify(str(ref),str(frame),threshold=threshold)
                    scores.append(float(v.get("similarity",0.0)))
                except Exception:
                    continue
            if not scores:
                print(json.dumps({"status":"REVIEW","detail":f"No comparable face detected for {char_id}"})); return
            best=max(scores); results.append({"character_id":char_id,"best_similarity":best})
            if best < threshold:
                print(json.dumps({"status":"FAIL","detail":f"Reference mismatch for {char_id}","confidence":best,"evidence_id":hashlib.sha256((shot+char_id+str(best)).encode()).hexdigest()})); return
    print(json.dumps({"status":"PASS","detail":"All expected fictional cast references matched at least one sampled frame; human review still required for shot coverage/occlusion","confidence":min(x["best_similarity"] for x in results),"matches":results,"evidence_id":hashlib.sha256((shot+json.dumps(results,sort_keys=True)).encode()).hexdigest()}))

if __name__=="__main__": main()
