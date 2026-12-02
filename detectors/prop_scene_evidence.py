#!/usr/bin/env python3
"""Fail-closed verifier for object/scene detector JSON supplied by an upstream model.

This adapter does not perform object detection. It validates detector provenance and
compares reported observations with per-shot expected entities. Missing/ambiguous
evidence is REVIEW; confident count/required-object mismatches are FAIL.
"""
from __future__ import annotations
import hashlib, json, sys
from typing import Any

def _result(status: str, detail: str, payload: dict[str, Any], **extra: Any) -> dict[str, Any]:
    raw=json.dumps(payload,sort_keys=True,separators=(",",":")).encode()
    return {"status":status,"evidence_id":"prop-scene-"+hashlib.sha256(raw).hexdigest()[:16],
            "detail":detail,**extra}

def verify(payload: dict[str, Any]) -> dict[str, Any]:
    detections=payload.get("detections")
    expectations=payload.get("expectations") or {}
    if not isinstance(detections,list) or not detections:
        return _result("REVIEW","No object/scene detections supplied; manual review required",payload)
    model=payload.get("model")
    model_version=payload.get("model_version")
    input_sha=payload.get("input_sha256")
    if not all(isinstance(x,str) and x.strip() for x in (model,model_version,input_sha)):
        return _result("REVIEW","Detector provenance (model, version, input SHA-256) is incomplete",payload)
    if not isinstance(expectations,dict) or not expectations:
        return _result("REVIEW","No per-shot expected entity specification supplied",payload)
    threshold=payload.get("confidence_threshold",0.75)
    if not isinstance(threshold,(int,float)) or not 0 <= threshold <= 1:
        return _result("REVIEW","Invalid confidence threshold",payload)
    observed={}
    ambiguous=[]
    for item in detections:
        if not isinstance(item,dict) or not isinstance(item.get("class_id"),str):
            ambiguous.append("malformed detection")
            continue
        conf=item.get("confidence")
        if not isinstance(conf,(int,float)) or not 0 <= conf <= 1:
            ambiguous.append(item["class_id"]+": invalid confidence")
            continue
        if conf < threshold:
            ambiguous.append(item["class_id"]+": below confidence threshold")
            continue
        observed[item["class_id"]]=observed.get(item["class_id"],0)+1
    errors=[]
    for class_id,spec in expectations.items():
        if isinstance(spec,int):
            required_count=spec
            minimum=maximum=spec
        elif isinstance(spec,dict):
            minimum=spec.get("min_count",0)
            maximum=spec.get("max_count")
            required_count=minimum
        else:
            return _result("REVIEW","Malformed expectation for "+str(class_id),payload)
        if not isinstance(minimum,int) or minimum < 0 or (maximum is not None and (not isinstance(maximum,int) or maximum < minimum)):
            return _result("REVIEW","Invalid count range for "+str(class_id),payload)
        count=observed.get(class_id,0)
        if count < minimum or (maximum is not None and count > maximum):
            errors.append(f"{class_id}: observed {count}, expected {minimum}..{maximum if maximum is not None else 'unbounded'}")
    unexpected=[k for k,v in observed.items() if k not in expectations and v>0]
    if ambiguous or unexpected:
        details=[]
        if ambiguous: details.append("Ambiguous detections: "+", ".join(ambiguous))
        if unexpected: details.append("Unexpected classes need review: "+", ".join(unexpected))
        if errors: details.append("Count comparison incomplete: "+"; ".join(errors))
        return _result("REVIEW","; ".join(details),payload,model=model,model_version=model_version,
                       input_sha256=input_sha,observed_counts=observed,unexpected_classes=unexpected)
    if errors:
        return _result("FAIL","Expected entity count mismatch: "+"; ".join(errors),payload,
                       model=model,model_version=model_version,input_sha256=input_sha,
                       observed_counts=observed,unexpected_classes=unexpected)
    return _result("PASS","All specified class counts match detector evidence",payload,
                   model=model,model_version=model_version,input_sha256=input_sha,
                   observed_counts=observed,unexpected_classes=[])

def main() -> int:
    try:
        payload=json.load(sys.stdin)
        if not isinstance(payload,dict): raise ValueError("Input must be a JSON object")
        result=verify(payload)
    except Exception as exc:
        result={"status":"NOT_RUN","detail":str(exc)}
    print(json.dumps(result))
    return 0

if __name__=="__main__": raise SystemExit(main())
