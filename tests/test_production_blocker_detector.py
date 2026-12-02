import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("blocker_detector", Path(__file__).parents[1] / "tools" / "production_blocker_detector.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class BlockerDetectorTests(unittest.TestCase):
    def test_check_returns_explicit_blocker_schema(self):
        report = MODULE.check()
        self.assertIn(report["status"], {"READY", "BLOCKED"})
        self.assertEqual(report["blocker_count"], len(report["blockers"]))
        self.assertIn("auto_heal", report["automation_policy"])
        self.assertIn("auto_correct", report["automation_policy"])

    def test_no_fake_approval_or_publishing(self):
        report = MODULE.check()
        self.assertEqual(report["automation_policy"]["publishing"], "HOLD until owner approval.")
        self.assertEqual(report["checks"]["final_resolution_target"], "2560x1440")

if __name__ == "__main__":
    unittest.main()
