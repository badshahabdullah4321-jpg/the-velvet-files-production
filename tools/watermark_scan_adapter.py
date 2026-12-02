#!/usr/bin/env python3
"""Conservative watermark scan adapter for sampled video frames.

Requires ffmpeg, tesseract OCR, OpenCV (cv2), and a reviewed logo-template directory.
The adapter only PASSes when all dependencies and templates are present and no
configured watermark text/logo match is found. OCR or template hits FAIL.
No templates, missing tools, or unsupported inputs return NOT_RUN (never PASS).
This is a screening detector, not a mathematical guarantee against every watermark.
"""
from __future__ import annotations
import hashlib, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

def result(status,detail,evidence_id=None,**extra):
    value={"status":status,"detail":detail,**extra}
    if evidence_id: value["evidence_id"]=evidence_id
    print(json.dumps(value)); return 0 if status=="PASS" else 1

def main():
    try:
        job=json.load(sys.stdin)
        root=Path(job["asset_root"]).resolve()
        clip=(root/str(job["clip_path"])).resolve()
        if root not in clip.parents or not clip.is_file(): return result("NOT_RUN","Clip path missing or outside asset root")
        cfg=job.get("expectations",{}).get("watermark_scan",{})
        patterns=cfg.get("text_patterns",[])
        template_dir=(root/str(cfg.get("logo_template_dir",""))).resolve() if cfg.get("logo_template_dir") else None
        if not template_dir or root not in template_dir.parents or not template_dir.is_dir():
            return result("NOT_RUN","Reviewed logo template directory is not configured")
        templates=list(template_dir.glob("*.png"))+list(template_dir.glob("*.jpg"))+list(template_dir.glob("*.jpeg"))
        if not templates: return result("NOT_RUN","No approved watermark/logo templates supplied")
        ffmpeg=shutil.which("ffmpeg"); tesseract=shutil.which("tesseract")
        try:
            import cv2
        except Exception:
            cv2=None
        if not ffmpeg or not tesseract or cv2 is None:
            return result("NOT_RUN","Requires ffmpeg, tesseract OCR and OpenCV")
        cap=subprocess.run([ffmpeg,"-hide_banner","-loglevel","error","-i",str(clip),"-vf","fps=1/5,scale=960:-1","-frames:v","24","-f","image2pipe","-vcodec","png","-"],capture_output=True,timeout=180)
        if cap.returncode or not cap.stdout: return result("NOT_RUN","Could not extract scan frames")
        # ffmpeg image2pipe may concatenate PNGs; use a temporary frame extraction instead for reliable indexing.
        with tempfile.TemporaryDirectory() as td:
            pattern=str(Path(td)/"frame-%03d.png")
            proc=subprocess.run([ffmpeg,"-hide_banner","-loglevel","error","-i",str(clip),"-vf","fps=1/5,scale=960:-1","-frames:v","24",pattern],capture_output=True,timeout=180)
            if proc.returncode: return result("NOT_RUN","Frame extraction failed")
            frames=sorted(Path(td).glob("frame-*.png"))
            if not frames: return result("NOT_RUN","No frames extracted")
            gray_templates=[]
            for item in templates:
                image=cv2.imread(str(item),cv2.IMREAD_GRAYSCALE)
                if image is not None: gray_templates.append((item.name,image))
            if not gray_templates: return result("NOT_RUN","Logo templates could not be decoded")
            hits=[]; scanned=0
            for frame in frames:
                img=cv2.imread(str(frame),cv2.IMREAD_GRAYSCALE)
                if img is None: continue
                scanned+=1
                # Scan all frames at full image scale for OCR text.
                ocr=subprocess.run([tesseract,str(frame),"stdout","--psm","11"],capture_output=True,text=True,timeout=30)
                text=ocr.stdout.casefold()
                for pat in patterns:
                    if re.search(str(pat),text,re.I): hits.append({"type":"text","pattern":str(pat),"frame":frame.name})
                h,w=img.shape[:2]
                # Template matching on four corner regions, where channel watermarks commonly sit.
                regions={"top_left":img[:max(1,h//3),:max(1,w//3)],"top_right":img[:max(1,h//3),w*2//3:],
                         "bottom_left":img[h*2//3:,:max(1,w//3)],"bottom_right":img[h*2//3:,w*2//3:]}
                for name,template in gray_templates:
                    th,tw=template.shape[:2]
                    if th>h or tw>w: continue
                    for region_name,region in regions.items():
                        if region.shape[0]<th or region.shape[1]<tw: continue
                        score=float(cv2.minMaxLoc(cv2.matchTemplate(region,template,cv2.TM_CCOEFF_NORMED))[1])
                        if score>=float(cfg.get("template_threshold",0.92)):
                            hits.append({"type":"logo_template","template":name,"region":region_name,"frame":frame.name,"score":round(score,4)})
            digest=hashlib.sha256(clip.read_bytes()).hexdigest()
            if hits: return result("FAIL","Potential watermark/logo match detected","watermark-scan:"+digest,frames_scanned=scanned,hits=hits[:100])
            if not patterns: return result("NOT_RUN","No watermark text patterns configured; text scan cannot certify absence",frames_scanned=scanned)
            details={"scanner_id":"tesseract-opencv-watermark-screen","scanner_version":cv2.__version__,"artifact_sha256":digest,"sample_timestamps":[round(i*5,2) for i in range(scanned)],"templates_checked":len(gray_templates),"text_patterns_checked":len(patterns)}
            return result("PASS","OCR and reviewed corner-logo templates scanned all sampled frames","watermark-scan:"+digest,details=details,frames_scanned=scanned,limitations="Sampled-frame screening only; not a universal watermark guarantee")
    except Exception as exc:
        return result("NOT_RUN",f"Scanner error: {exc}")
if __name__=="__main__": raise SystemExit(main())
