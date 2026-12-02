#!/usr/bin/env python3
"""Fail-closed validator for episode asset rights CSV manifests."""
import argparse, csv, hashlib, json, re
from pathlib import Path

REQUIRED = ["asset_id","episode_id","asset_type","source_url_or_origin","exact_asset_version","license_name","license_url","commercial_use_allowed","sha256","status"]
HASH = re.compile(r"^[a-fA-F0-9]{64}$")
def validate(path):
    errors=[]; warnings=[]; checked=0
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        missing=[x for x in REQUIRED if x not in (reader.fieldnames or [])]
        if missing: return {"passed":False,"checked":0,"errors":["Missing columns: "+", ".join(missing)]}
        for n,row in enumerate(reader, start=2):
            if not any((v or "").strip() for v in row.values()): continue
            checked+=1
            for key in REQUIRED:
                if not (row.get(key) or "").strip(): errors.append(f"line {n}: {key} is required")
            if row.get("status") != "APPROVED": errors.append(f"line {n}: status must be APPROVED before release")
            if row.get("commercial_use_allowed") not in ("YES","CONDITIONAL"): errors.append(f"line {n}: commercial-use permission is not evidenced")
            if row.get("commercial_use_allowed") == "CONDITIONAL" and not (row.get("notes") or "").strip(): errors.append(f"line {n}: conditional licence requires notes describing conditions")
            if not HASH.fullmatch((row.get("sha256") or "").strip()): errors.append(f"line {n}: invalid SHA-256")
            if not (row.get("proof_file") or "").strip(): errors.append(f"line {n}: proof_file is required")
            if not (row.get("license_url") or "").strip().startswith(("https://","http://")): errors.append(f"line {n}: license_url must be HTTP(S)")
            if row.get("attribution_required") == "YES" and not (row.get("attribution_text") or "").strip(): errors.append(f"line {n}: required attribution text missing")
    if checked == 0: errors.append("No assets recorded; empty rights manifest cannot pass")
    return {"passed":not errors,"checked":checked,"errors":errors,"warnings":warnings}
def main():
    p=argparse.ArgumentParser(); p.add_argument("manifest"); p.add_argument("--json-out")
    a=p.parse_args(); result=validate(a.manifest); output=json.dumps(result,indent=2)
    print(output)
    if a.json_out: Path(a.json_out).write_text(output+"\n",encoding="utf-8")
    raise SystemExit(0 if result["passed"] else 1)
if __name__=="__main__": main()
