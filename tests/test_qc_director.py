import tempfile, unittest
from pathlib import Path
from tools.qc_director import evaluate, REQUIRED_CHECKS

class QCDirectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "clip.mp4").write_bytes(b"test")
        self.data = {
            "shot_id":"S01E01-S01-SH01", "clip_path":"clip.mp4",
            "references":{"character_reference_ids":["REF-CHAR-001"],"prop_reference_ids":["REF-PROP-01"],"scene_reference_id":"REF-SCENE-01"},
            "checks":{k:{"status":"PASS","evidence_id":"ev-"+k} for k in REQUIRED_CHECKS},
            "repair_attempts":0,"max_repair_attempts":2
        }
    def tearDown(self): self.tmp.cleanup()
    def test_all_pass_can_forward(self):
        r=evaluate(self.data,self.root)
        self.assertEqual(r["decision"],"PASS")
        self.assertEqual(r["next_action"],"ENQUEUE_NEXT_STAGE")
    def test_missing_detector_holds(self):
        del self.data["checks"]["lip_sync"]
        r=evaluate(self.data,self.root)
        self.assertEqual(r["decision"],"HOLD")
        self.assertFalse(r["auto_forward_authorized"])
    def test_failed_detector_repairs(self):
        self.data["checks"]["face_reference"]["status"]="FAIL"
        r=evaluate(self.data,self.root)
        self.assertEqual(r["next_action"],"REPAIR_AND_RECHECK")
    def test_retry_limit_holds_for_human(self):
        self.data["checks"]["face_reference"]["status"]="FAIL"
        self.data["repair_attempts"]=2
        r=evaluate(self.data,self.root)
        self.assertEqual(r["next_action"],"HOLD_FOR_HUMAN_REVIEW")
    def test_pass_requires_evidence(self):
        self.data["checks"]["voice_identity"].pop("evidence_id")
        self.assertEqual(evaluate(self.data,self.root)["decision"],"FAIL")
    def test_missing_reference_fails_closed(self):
        self.data["references"]["character_reference_ids"]=[]
        self.assertEqual(evaluate(self.data,self.root)["decision"],"FAIL")
    def test_path_traversal_rejected(self):
        self.data["clip_path"]="../outside.mp4"
        self.assertEqual(evaluate(self.data,self.root)["decision"],"FAIL")

if __name__ == "__main__": unittest.main()
