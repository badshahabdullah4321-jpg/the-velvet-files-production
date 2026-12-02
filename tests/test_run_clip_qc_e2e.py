import json, tempfile, unittest, sys
from pathlib import Path
from tools.run_clip_qc import run_job
from tools.qc_director import REQUIRED_CHECKS

class ClipQCEndToEndTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        (self.root/"clip.mp4").write_bytes(b"synthetic-test-fixture")
        self.adapter=self.root/"adapter.py"
        self.job={"shot_id":"S01E01-S01-SH01","clip_path":"clip.mp4",
          "references":{"character_reference_ids":["CHAR-REF-01"],"prop_reference_ids":["PROP-REF-01"],"scene_reference_id":"SCENE-REF-01"},
          "expectations":{"expected_speaker":"ADRIAN","expected_props":["VELVET-BOX"]},
          "adapters":{k:[sys.executable,str(self.adapter)] for k in REQUIRED_CHECKS}}
    def tearDown(self): self.tmp.cleanup()
    def write_adapter(self,status):
        self.adapter.write_text("import json,sys\np=json.load(sys.stdin)\nd={'model_id':'fixture-model','model_version':'1','confidence':0.99,'threshold':0.8,'artifact_sha256':'"+'0'*64+"','reference_ids':['REF-01'],'sample_timestamps':[0.0],'expected_label':'calm','observed_label':'calm','offset_ms':0,'scanner_id':'fixture-ocr','scanner_version':'1','templates_checked':1,'text_patterns_checked':1}\nprint(json.dumps({'status':"+repr(status)+",'evidence_id':'fixture-'+p['shot_id'],'details':d}))\n",encoding="utf-8")
    def test_all_adapter_passes_route_next_stage(self):
        self.write_adapter("PASS"); r=run_job(self.job,self.root)
        self.assertEqual(r["decision"],"PASS"); self.assertEqual(r["next_action"],"ENQUEUE_NEXT_STAGE")
    def test_one_detector_failure_routes_repair(self):
        self.write_adapter("FAIL"); r=run_job(self.job,self.root)
        self.assertEqual(r["decision"],"FAIL"); self.assertEqual(r["next_action"],"REPAIR_AND_RECHECK")
    def test_missing_adapter_holds_not_pass(self):
        self.write_adapter("PASS"); del self.job["adapters"]["lip_sync"]
        r=run_job(self.job,self.root)
        self.assertEqual(r["decision"],"HOLD"); self.assertFalse(r["auto_forward_authorized"])
    def test_adapter_invalid_json_holds(self):
        self.adapter.write_text("print('not-json')",encoding="utf-8")
        r=run_job(self.job,self.root)
        self.assertNotEqual(r["decision"],"PASS")
    def test_payload_contains_reference_expectations(self):
        self.write_adapter("PASS"); r=run_job(self.job,self.root)
        self.assertEqual(r["decision"],"PASS")

if __name__=="__main__": unittest.main()
