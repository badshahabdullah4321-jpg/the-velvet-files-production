import json, tempfile, unittest, sys
from pathlib import Path
from tools.repair_rerender_qc import execute

class RepairRerenderQCTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        (self.root/"clip.mp4").write_bytes(b"fixture")
        self.adapter=self.root/"adapter.py"
        self.adapter.write_text("import json,sys\np=json.load(sys.stdin)\nd={'model_id':'fixture-model','model_version':'1','confidence':0.99,'threshold':0.8,'artifact_sha256':'"+'0'*64+"','reference_ids':['REF-01'],'sample_timestamps':[0.0],'expected_label':'calm','observed_label':'calm','offset_ms':0,'scanner_id':'fixture-ocr','scanner_version':'1','templates_checked':1,'text_patterns_checked':1}\nprint(json.dumps({'status':'PASS','evidence_id':'real-fixture-'+p['shot_id'],'details':d}))\n",encoding="utf-8")
        self.job={"shot_id":"S01E01-S01-SH01","clip_path":"clip.mp4",
          "references":{"character_reference_ids":["C1"],"prop_reference_ids":["P1"],"scene_reference_id":"S1"},
          "adapters":{k:[sys.executable,str(self.adapter)] for k in ["face_reference","voice_identity","expression","lip_sync","prop_continuity","scene_continuity","technical_media","watermark_scan"]},
          "max_repair_attempts":2}
    def tearDown(self): self.tmp.cleanup()
    def test_initial_pass_needs_no_repair(self):
        r=execute(self.job,self.root,self.root/"reports")
        self.assertEqual(r["decision"],"PASS"); self.assertEqual(r["attempts_used"],0)
    def test_missing_detector_holds(self):
        del self.job["adapters"]["face_reference"]
        r=execute(self.job,self.root,self.root/"reports")
        self.assertEqual(r["decision"],"HOLD"); self.assertFalse(r["auto_forward_authorized"])
    def test_repair_then_rerender_then_qc(self):
        # This test proves the orchestrator re-runs every adapter after render.
        counter=self.root/"calls.txt"
        self.adapter.write_text("import json,sys,pathlib\np=json.load(sys.stdin)\nf=pathlib.Path("+repr(str(counter))+")\nn=int(f.read_text()) if f.exists() else 0\nf.write_text(str(n+1))\nstatus='FAIL' if n < 8 else 'PASS'\nd={'model_id':'fixture-model','model_version':'1','confidence':0.99,'threshold':0.8,'artifact_sha256':'"+'0'*64+"','reference_ids':['REF-01'],'sample_timestamps':[0.0],'expected_label':'calm','observed_label':'calm','offset_ms':0,'scanner_id':'fixture-ocr','scanner_version':'1','templates_checked':1,'text_patterns_checked':1}\nprint(json.dumps({'status':status,'evidence_id':'ev-'+str(n),'details':d}))\n",encoding="utf-8")
        repair=self.root/"repair.py"; repair.write_text("import pathlib,sys\np=pathlib.Path(sys.argv[1]); p.write_bytes(p.read_bytes()+b'r')\n",encoding="utf-8")
        render=self.root/"render.py"; render.write_text("import pathlib,sys\np=pathlib.Path(sys.argv[1]); p.write_bytes(p.read_bytes()+b'x')\n",encoding="utf-8")
        self.job["repair_command"]=[sys.executable,str(repair),"{clip}"]
        self.job["render_command"]=[sys.executable,str(render),"{clip}"]
        r=execute(self.job,self.root,self.root/"reports")
        self.assertEqual(r["decision"],"PASS")
        self.assertEqual(r["attempts_used"],1)
        self.assertEqual(len([x for x in r["history"] if x["stage"]=="post_render_qc"]),1)
    def test_render_failure_holds(self):
        self.job["repair_command"]=[sys.executable,"-c","raise SystemExit(2)"]
        self.job["render_command"]=[sys.executable,"-c","pass"]
        # Force initial detector failure.
        self.adapter.write_text("import json; print(json.dumps({'status':'FAIL','evidence_id':'fail'}))",encoding="utf-8")
        r=execute(self.job,self.root,self.root/"reports")
        self.assertEqual(r["decision"],"HOLD")
        self.assertFalse(r["auto_forward_authorized"])

if __name__=="__main__": unittest.main()
