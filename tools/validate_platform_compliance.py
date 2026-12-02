#!/usr/bin/env python3
"""Fail-closed internal release checklist; does not query or certify platform compliance."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

REQUIRED_TRUE = (
    "asset_rights_manifest_pass",
    "originality_review_pass",
    "metadata_thumbnail_accuracy_pass",
    "security_secrets_review_pass",
    "technical_creative_qc_pass",
    "current_platform_policy_review_pass",
    "owner_approval",
)
DISCLOSURE = {"required", "not_required", "unknown"}

def validate(data: dict) -> dict:
    errors=[]
    if not isinstance(data,dict):
        return {"status":"BLOCKED","errors":["Release compliance record must be a JSON object"]}
    for key in REQUIRED_TRUE:
        if data.get(key) is not True:
            errors.append(f"{key} must be true")
    assessment=data.get("synthetic_content_disclosure_assessment")
    if assessment not in DISCLOSURE:
        errors.append("synthetic_content_disclosure_assessment must be required, not_required, or unknown")
    elif assessment=="unknown":
        errors.append("Synthetic-content disclosure assessment is unknown")
    elif assessment=="required" and data.get("youtube_disclosure_applied") is not True:
        errors.append("YouTube disclosure is required but not confirmed as applied")
    elif assessment=="not_required" and data.get("youtube_disclosure_applied") not in (True,False):
        errors.append("youtube_disclosure_applied must be explicitly recorded")
    review_date=data.get("platform_policy_review_date")
    if not isinstance(review_date,str) or len(review_date)!=10 or review_date[4:5]!="-" or review_date[7:8]!="-":
        errors.append("platform_policy_review_date must be YYYY-MM-DD")
    if not isinstance(data.get("official_policy_urls"),list) or not data.get("official_policy_urls"):
        errors.append("official_policy_urls must list the reviewed official policy sources")
    master_hash=data.get("final_master_sha256")
    if not isinstance(master_hash,str) or len(master_hash)!=64 or any(c not in "0123456789abcdefABCDEF" for c in master_hash):
        errors.append("final_master_sha256 must be a 64-character SHA-256 hex digest")
    if data.get("automated_publishing_enabled") is not False:
        errors.append("automated_publishing_enabled must be false")
    if errors:
        return {"status":"BLOCKED","errors":errors}
    return {"status":"CHECKLIST_COMPLETE_PENDING_PLATFORM_AND_OWNER_FINAL_REVIEW","errors":[]}

def main() -> int:
    p=argparse.ArgumentParser()
    p.add_argument("manifest",type=Path)
    args=p.parse_args()
    try:
        data=json.loads(args.manifest.read_text(encoding="utf-8"))
        result=validate(data)
    except Exception as exc:
        result={"status":"BLOCKED","errors":[str(exc)]}
    print(json.dumps(result,indent=2))
    return 0 if result["status"]!="BLOCKED" else 1

if __name__=="__main__": raise SystemExit(main())
