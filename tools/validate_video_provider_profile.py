#!/usr/bin/env python3
"""Fail-closed gate for a $0 video provider before any production integration.

This validates claims recorded by a human from binding provider terms/account UI.
It does not contact a provider, prove a quota, or generate video.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from typing import Any

REQUIRED_TRUE = (
    "free_tier_confirmed", "no_card_required", "api_access_on_free_tier",
    "commercial_use_permitted", "eu_use_permitted", "no_watermark",
    "privacy_reviewed", "retention_reviewed", "quota_documented",
)
REQUIRED_TEXT = ("provider", "model", "terms_url", "license_url", "evidence_date")
REQUIRED_NUMBERS = ("max_output_width", "max_output_height", "max_clip_seconds", "daily_free_video_seconds")

def evaluate(profile: dict[str, Any]) -> dict[str, Any]:
    blockers: list[str] = []
    warnings: list[str] = []
    for key in REQUIRED_TEXT:
        if not isinstance(profile.get(key), str) or not profile[key].strip():
            blockers.append(f"Missing required evidence field: {key}")
    for key in REQUIRED_TRUE:
        if profile.get(key) is not True:
            blockers.append(f"{key} must be explicitly true; unknown is not approval")
    for key in REQUIRED_NUMBERS:
        value = profile.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            blockers.append(f"{key} must be a positive verified number")
    if profile.get("billing_enabled") is True or profile.get("payment_method_required") is True:
        blockers.append("Paid billing or payment method is required/enabled")
    if profile.get("price_per_second_usd") != 0:
        blockers.append("Video generation is not verified at exactly $0 per second")
    if profile.get("max_output_width", 0) < 1920 or profile.get("max_output_height", 0) < 1080:
        blockers.append("Provider does not meet the 1920x1080 delivery-generation gate")
    if profile.get("daily_free_video_seconds", 0) < 900:
        warnings.append("Daily free allowance is below one 15-minute episode; unsuitable for the intended production scale")
    if profile.get("max_clip_seconds", 0) < 3:
        blockers.append("Maximum clip duration is too short for the production adapter")
    if profile.get("quota_type") not in {"guaranteed", "documented"}:
        blockers.append("Quota type must be documented or guaranteed; marketing claims are insufficient")
    if profile.get("evidence_source") not in {"binding_terms_and_account_ui", "official_api_docs_and_account_ui"}:
        blockers.append("Evidence must come from binding terms and live account UI or official API docs and live account UI")
    if profile.get("status") != "verified":
        blockers.append("Provider profile status must be explicitly verified")
    return {
        "provider": profile.get("provider"),
        "model": profile.get("model"),
        "decision": "ELIGIBLE_FOR_CONTROLLED_TEST" if not blockers else "REJECT_OR_HOLD",
        "blockers": blockers,
        "warnings": warnings,
        "api_integration_authorized": not blockers,
        "production_scale_approved": False,
        "note": "A passing profile authorizes only a controlled test. Production scale still requires real MP4 inspection, repeatability, throughput, continuity, and rights review."
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
        if not isinstance(profile, dict):
            raise ValueError("Provider profile root must be a JSON object")
        report = evaluate(profile)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        report = {"decision": "REJECT_OR_HOLD", "blockers": [str(exc)], "api_integration_authorized": False, "production_scale_approved": False}
    rendered = json.dumps(report, indent=2)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)
    return 0 if report.get("api_integration_authorized") else 1

if __name__ == "__main__":
    raise SystemExit(main())
