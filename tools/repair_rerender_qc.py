#!/usr/bin/env python3
"""Bounded repair -> re-render -> full QC loop. Never treats missing detectors as PASS.

Job JSON fields:
  asset_root, shot_id, clip_path, references, expectations, adapters
  repair_command: argv list with {clip} and {attempt} placeholders
  render_command: argv list with {clip} and {attempt} placeholders
  max_repair_attempts: default 2
Commands run without a shell. Each repair must produce a non-empty candidate
clip; each render must produce the clip_path that is rechecked by all detectors.
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys
from pathlib import Path
from typing import Any
try:
    from .run_clip_qc import run_job
except ImportError:
    from run_clip_qc import run_job

def run_command(template: list[str], clip: Path, attempt: int, timeout: int) -> dict[str, Any]:
    if not isinstance(template, list) or not template or not all(isinstance(x, str) for x in template):
        return {"ok": False, "error": "Command is not configured as an argv list"}
    argv=[part.replace("{clip}",str(clip)).replace("{attempt}",str(attempt)) for part in template]
    try:
        proc=subprocess.run(argv,capture_output=True,text=True,timeout=timeout,check=False)
    except (OSError,subprocess.TimeoutExpired) as exc:
        return {"ok":False,"error":str(exc)}
    return {"ok":proc.returncode==0,"returncode":proc.returncode,
            "stdout":proc.stdout[-2000:],"stderr":proc.stderr[-4000:]}

def execute(job: dict[str,Any], root: Path, report_dir: Path, timeout: int=1800) -> dict[str,Any]:
    root=root.resolve(); report_dir.mkdir(parents=True,exist_ok=True)
    clip_value=str(job.get("clip_path",""))
    if not clip_value:
        return {"decision":"FAIL","next_action":"HOLD_FOR_HUMAN_REVIEW","errors":["clip_path is required"]}
    clip=(root/clip_value).resolve()
    if root not in clip.parents or not clip.is_file():
        return {"decision":"FAIL","next_action":"HOLD_FOR_HUMAN_REVIEW","errors":["Initial clip missing or outside asset_root"]}
    max_attempts=int(job.get("max_repair_attempts",2))
    if max_attempts<0 or max_attempts>3:
        return {"decision":"FAIL","next_action":"HOLD_FOR_HUMAN_REVIEW","errors":["max_repair_attempts must be between 0 and 3"]}
    history=[]
    current_job=dict(job)
    for attempt in range(max_attempts+1):
        current_job["clip_path"]=str(clip.relative_to(root))
        current_job["repair_attempts"]=attempt
        qc=run_job(current_job,root,timeout=min(timeout,300))
        history.append({"stage":"post_render_qc" if attempt else "initial_qc","attempt":attempt,"report":qc})
        (report_dir/f"qc-attempt-{attempt}.json").write_text(json.dumps(qc,indent=2)+"\n",encoding="utf-8")
        if qc.get("decision")=="PASS":
            return {"decision":"PASS","next_action":"ENQUEUE_NEXT_STAGE","shot_id":job.get("shot_id"),
                    "final_clip":str(clip),"attempts_used":attempt,"history":history,
                    "human_episode_approval_still_required":True}
        if attempt>=max_attempts:
            break
        repair=run_command(job.get("repair_command"),clip,attempt+1,timeout)
        history.append({"stage":"repair","attempt":attempt+1,"result":repair})
        if not repair["ok"]:
            break
        render=run_command(job.get("render_command"),clip,attempt+1,timeout)
        history.append({"stage":"re_render","attempt":attempt+1,"result":render})
        if not render["ok"] or not clip.is_file() or clip.stat().st_size==0:
            history.append({"stage":"re_render_validation","result":{"ok":False,"error":"Rendered output missing or empty"}})
            break
    return {"decision":"HOLD","next_action":"HOLD_FOR_HUMAN_REVIEW","shot_id":job.get("shot_id"),
            "attempts_used":min(len([x for x in history if x["stage"]=="repair"]),max_attempts),
            "history":history,"auto_forward_authorized":False,
            "errors":["Repair/re-render failed or post-repair QC did not PASS; no automatic release"]}

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("job",type=Path); p.add_argument("--asset-root",type=Path,required=True)
    p.add_argument("--report-dir",type=Path,required=True); p.add_argument("--timeout",type=int,default=1800)
    a=p.parse_args()
    try:
        job=json.loads(a.job.read_text(encoding="utf-8"))
        report=execute(job,a.asset_root,a.report_dir,a.timeout)
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        report={"decision":"FAIL","next_action":"HOLD_FOR_HUMAN_REVIEW","errors":[str(exc)],"auto_forward_authorized":False}
    a.report_dir.mkdir(parents=True,exist_ok=True)
    (a.report_dir/"repair-rerender-qc-summary.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    return 0 if report.get("decision")=="PASS" else 1
if __name__=="__main__": raise SystemExit(main())
