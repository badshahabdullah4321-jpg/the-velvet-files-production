import tempfile, unittest
from pathlib import Path
from tools.qc_director import evaluate, REQUIRED_CHECKS
from tools.render_episode import build_command, VIDEO_FILTER

class EditingAndQCTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "clip.mp4").write_bytes(b"fixture")
        self.data = {
            "shot_id":"S01E01-S01-SH01", "clip_path":"clip.mp4",
            "references":{"character_reference_ids":["CHAR-01"],"prop_reference_ids":["PROP-01"],"scene_reference_id":"SCENE-01"},
            "checks":{k:{"status":"PASS","evidence_id":"evidence-"+k} for k in REQUIRED_CHECKS},
            "repair_attempts":0,"max_repair_attempts":2
        }
    def tearDown(self):
        self.tmp.cleanup()
    def test_complete_evidence_passes(self):
        result=evaluate(self.data,self.root)
        self.assertEqual(result["decision"],"PASS")
        self.assertTrue(result["auto_forward_authorized"])
    def test_missing_watermark_scan_holds(self):
        del self.data["checks"]["watermark_scan"]
        result=evaluate(self.data,self.root)
        self.assertEqual(result["decision"],"HOLD")
        self.assertFalse(result["auto_forward_authorized"])
    def test_watermark_detected_sends_to_repair(self):
        self.data["checks"]["watermark_scan"]={"status":"FAIL","evidence_id":"wm-fail-1"}
        result=evaluate(self.data,self.root)
        self.assertEqual(result["next_action"],"REPAIR_AND_RECHECK")
    def test_watermark_still_fails_after_retry_ceiling_holds(self):
        self.data["checks"]["watermark_scan"]={"status":"FAIL","evidence_id":"wm-fail-2"}
        self.data["repair_attempts"]=2
        result=evaluate(self.data,self.root)
        self.assertEqual(result["next_action"],"HOLD_FOR_HUMAN_REVIEW")
    def test_all_pass_requires_evidence_ids(self):
        self.data["checks"]["watermark_scan"].pop("evidence_id")
        self.assertEqual(evaluate(self.data,self.root)["decision"],"FAIL")
    def test_renderer_targets_1080p_h264_aac(self):
        command=build_command("ffmpeg",Path("edit.ffconcat"),Path("episode.mp4"))
        self.assertIn("1920:1080",VIDEO_FILTER)
        self.assertIn("libx264",command)
        self.assertIn("aac",command)
        self.assertIn("30",command)
    def test_renderer_maps_video_and_optional_audio(self):
        command=build_command("ffmpeg",Path("edit.ffconcat"),Path("episode.mp4"))
        self.assertIn("0:v:0",command)
        self.assertIn("0:a?",command)

if __name__=="__main__":
    unittest.main()
