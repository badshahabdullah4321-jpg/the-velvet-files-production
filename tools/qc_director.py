#!/usr/bin/env python3
"""Fail-closed QC gate for shot/clip evidence; detector outputs are supplied by adapters."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path
from typing import Any

REQUIRED_CHECKS = {
    "face_reference", "voice_identity", "expression", "lip_sync",
    "prop_continuity", "scene_continuity", "technical_media", "watermark_scan"
}
VALID = {"PASS", "FAIL", "REVIEW", "NOT_RUN"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{1,100}$")

def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))

def safe_asset(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    if candidate != root.resolve() and root.resolve() not in candidate.parents:
        raise ValueError(f"Path escapes asset root: {relative}")
    return candidate

def evaluate(data: dict[str, Any], asset_root: Path) -> dict[str, Any]:
    errors, warnings = [], []
    shot_id = str(data.get("shot_id", "")).strip()
    if not ID_RE.fullmatch(shot_id):
        errors.append("Missing or invalid shot_id")
    asset = str(data.get("clip_path", "")).strip()
    if not asset:
        errors.append("clip_path is required")
    else:
        try:
            if not safe_asset(asset_root, asset).is_file():
                errors.append("Clip file does not exist")
        except ValueError as exc:
            errors.append(str(exc))
    refs = data.get("references") or {}
    for key in ("character_reference_ids", "prop_reference_ids", "scene_reference_id"):
        if not refs.get(key):
            errors.append(f"Required approved reference missing: {key}")
    checks = data.get("checks") or {}
    missing = REQUIRED_CHECKS - set(checks)
    if missing:
        warnings.append("Detector evidence missing: " + ", ".join(sorted(missing)))
    normalized = {}
    for name in REQUIRED_CHECKS:
        item = checks.get(name)
        status = item.get("status") if isinstance(item, dict) else None
        if status not in VALID:
            normalized[name] = {"status": "NOT_RUN", "detail": "No valid detector result"}
        else:
            normalized[name] = item
        if status == "FAIL":
            errors.append(f"{name}: detector reported FAIL")
        elif status in ("REVIEW", "NOT_RUN", None):
            warnings.append(f"{name}: requires review or detector is not configured")
        if isinstance(item, dict) and status == "PASS" and not item.get("evidence_id"):
            errors.append(f"{name}: PASS requires evidence_id")
    if errors:
        decision = "FAIL"
    elif warnings:
        decision = "HOLD"
    else:
        decision = "PASS"
    attempts = int(data.get("repair_attempts", 0))
    max_attempts = int(data.get("max_repair_attempts", 2))
    if attempts < 0 or max_attempts < 0:
        errors.append("Repair attempt counts cannot be negative")
        decision = "FAIL"
    next_action = "ENQUEUE_NEXT_STAGE" if decision == "PASS" else (
        "REPAIR_AND_RECHECK" if decision == "FAIL" and attempts < max_attempts else "HOLD_FOR_HUMAN_REVIEW"
    )
    return {
        "shot_id": shot_id, "decision": decision, "next_action": next_action,
        "checks": normalized, "errors": errors, "warnings": warnings,
        "repair_attempts": attempts, "max_repair_attempts": max_attempts,
        "auto_forward_authorized": decision == "PASS",
        "human_approval_still_required_for_episode_release": True
    }

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence", type=Path)
    p.add_argument("--asset-root", type=Path, default=Path("."))
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--queue", type=Path, help="Append PASS shot ID to a local next-stage queue")
    a = p.parse_args()
    try:
        report = evaluate(load_json(a.evidence), a.asset_root)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"decision":"FAIL","errors":[str(exc)]}, indent=2))
        return 2
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    if report["auto_forward_authorized"] and a.queue:
        a.queue.parent.mkdir(parents=True, exist_ok=True)
        with a.queue.open("a", encoding="utf-8") as f:
            f.write(report["shot_id"]+"\n")
    print(json.dumps(report, indent=2))
    return 0 if report["decision"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
