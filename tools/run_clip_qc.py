#!/usr/bin/env python3
"""Run configured per-clip detector adapters, then apply the fail-closed QC gate.

Adapters are executable argv arrays in the job JSON. Each receives one JSON object
on stdin and must print one JSON object on stdout. No shell is used.
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path
from typing import Any
try:
    from .qc_director import evaluate, REQUIRED_CHECKS
except ImportError:
    from qc_director import evaluate, REQUIRED_CHECKS

def run_adapter(command: list[str], payload: dict[str, Any], timeout: int) -> dict[str, Any]:
    if not isinstance(command, list) or not command or not all(isinstance(x, str) for x in command):
        return {"status":"NOT_RUN","detail":"Adapter command is not configured"}
    try:
        proc=subprocess.run(command,input=json.dumps(payload),text=True,capture_output=True,timeout=timeout,check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status":"NOT_RUN","detail":f"Adapter unavailable or timed out: {exc}"}
    if proc.returncode != 0:
        try:
            failure=json.loads(proc.stdout)
            if isinstance(failure,dict) and failure.get("status")=="FAIL":
                return failure
        except json.JSONDecodeError:
            pass
        return {"status":"NOT_RUN","detail":f"Adapter exited {proc.returncode}: {proc.stderr[-500:]}"}
    try:
        result=json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"status":"NOT_RUN","detail":"Adapter did not return valid JSON"}
    if not isinstance(result,dict) or result.get("status") not in {"PASS","FAIL","REVIEW","NOT_RUN"}:
        return {"status":"NOT_RUN","detail":"Adapter response violates evidence contract"}
    if result.get("status")=="PASS" and not result.get("evidence_id"):
        return {"status":"NOT_RUN","detail":"Adapter PASS omitted evidence_id"}
    return result

CREATIVE_EVIDENCE_FIELDS = {
    "face_reference": ("model_id","model_version","confidence","threshold","artifact_sha256","reference_ids","sample_timestamps"),
    "voice_identity": ("model_id","model_version","confidence","threshold","artifact_sha256","reference_ids","sample_timestamps"),
    "expression": ("model_id","model_version","confidence","threshold","artifact_sha256","sample_timestamps","expected_label","observed_label"),
    "lip_sync": ("model_id","model_version","confidence","threshold","artifact_sha256","sample_timestamps","offset_ms"),
    "watermark_scan": ("scanner_id","scanner_version","artifact_sha256","sample_timestamps","templates_checked","text_patterns_checked"),
}

def validate_creative_evidence(name: str, item: dict[str,Any]) -> dict[str,Any]:
    if item.get("status") != "PASS" or name not in CREATIVE_EVIDENCE_FIELDS:
        return item
    details=item.get("details")
    if not isinstance(details,dict):
        return {"status":"NOT_RUN","detail":f"{name} PASS omitted structured details"}
    missing=[key for key in CREATIVE_EVIDENCE_FIELDS[name] if key not in details]
    if missing:
        return {"status":"NOT_RUN","detail":f"{name} PASS omitted evidence fields: {', '.join(missing)}"}
    digest=str(details.get("artifact_sha256",""))
    if len(digest)!=64 or any(ch not in "0123456789abcdefABCDEF" for ch in digest):
        return {"status":"NOT_RUN","detail":f"{name} evidence has invalid artifact SHA-256"}
    if not isinstance(details.get("sample_timestamps"),list) or not details["sample_timestamps"]:
        return {"status":"NOT_RUN","detail":f"{name} evidence has no sampled timestamps"}
    if name != "watermark_scan":
        try:
            confidence=float(details["confidence"]); threshold=float(details["threshold"])
        except (TypeError,ValueError):
            return {"status":"NOT_RUN","detail":f"{name} confidence/threshold is invalid"}
        if not (0 <= confidence <= 1 and 0 <= threshold <= 1 and confidence >= threshold):
            return {"status":"FAIL","detail":f"{name} score did not meet its declared threshold","evidence_id":item.get("evidence_id")}
    if name in ("face_reference","voice_identity") and not details.get("reference_ids"):
        return {"status":"NOT_RUN","detail":f"{name} evidence lacks approved reference IDs"}
    if name=="watermark_scan" and (int(details.get("templates_checked",0))<1 or int(details.get("text_patterns_checked",0))<1):
        return {"status":"NOT_RUN","detail":"Watermark scan lacks reviewed templates or configured text patterns"}
    return item

def run_job(job: dict[str,Any], root: Path, timeout: int=120) -> dict[str,Any]:
    checks={}
    payload={"shot_id":job.get("shot_id"),"clip_path":job.get("clip_path"),
             "asset_root":str(root.resolve()),"references":job.get("references",{}),
             "expectations":job.get("expectations",{}),"audio_path":job.get("audio_path"),
             "dialogue_path":job.get("dialogue_path")}
    adapters=job.get("adapters",{})
    for name in sorted(REQUIRED_CHECKS):
        command=adapters.get(name)
        if name=="technical_media" and not command:
            command=[sys.executable,str(Path(__file__).with_name("ffprobe_clip_adapter.py"))]
        checks[name]=validate_creative_evidence(name,run_adapter(command,payload,timeout))
    evidence={**job,"checks":checks}
    report=evaluate(evidence,root)
    report["adapter_execution"]={k:{"status":v["status"],"evidence_id":v.get("evidence_id")} for k,v in checks.items()}
    return report

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("job",type=Path); p.add_argument("--asset-root",type=Path,default=Path("."))
    p.add_argument("--report",type=Path,required=True); p.add_argument("--queue-dir",type=Path)
    p.add_argument("--timeout",type=int,default=120)
    a=p.parse_args()
    try:
        job=json.loads(a.job.read_text(encoding="utf-8"))
        report=run_job(job,a.asset_root,a.timeout)
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        report={"decision":"FAIL","next_action":"HOLD_FOR_HUMAN_REVIEW","errors":[str(exc)],"auto_forward_authorized":False}
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    if a.queue_dir:
        a.queue_dir.mkdir(parents=True,exist_ok=True)
        if report.get("decision")=="PASS":
            target=a.queue_dir/"next-stage.jsonl"
            with target.open("a",encoding="utf-8") as f: f.write(json.dumps({"shot_id":report.get("shot_id"),"report":str(a.report)})+"\n")
        elif report.get("next_action")=="REPAIR_AND_RECHECK":
            target=a.queue_dir/"repair.jsonl"
            with target.open("a",encoding="utf-8") as f: f.write(json.dumps({"shot_id":report.get("shot_id"),"attempt":report.get("repair_attempts",0)+1,"report":str(a.report)})+"\n")
        else:
            target=a.queue_dir/"human-hold.jsonl"
            with target.open("a",encoding="utf-8") as f: f.write(json.dumps({"shot_id":report.get("shot_id"),"report":str(a.report)})+"\n")
    print(json.dumps(report,indent=2))
    return 0 if report.get("decision")=="PASS" else 1

if __name__=="__main__": raise SystemExit(main())
