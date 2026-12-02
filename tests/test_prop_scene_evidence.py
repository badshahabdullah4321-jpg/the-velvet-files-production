import unittest
from detectors.prop_scene_evidence import verify

BASE={"model":"example-detector","model_version":"1.0","input_sha256":"a"*64,
      "confidence_threshold":0.75,
      "expectations":{"black_card":1,"velvet_box":{"min_count":1,"max_count":1}},
      "detections":[{"class_id":"black_card","confidence":0.98},
                    {"class_id":"velvet_box","confidence":0.95}]}

class PropSceneEvidenceTests(unittest.TestCase):
    def test_exact_counts_pass(self):
        self.assertEqual(verify(BASE)["status"],"PASS")
    def test_missing_expected_prop_fails(self):
        job={**BASE,"detections":[BASE["detections"][1]]}
        self.assertEqual(verify(job)["status"],"FAIL")
    def test_extra_expected_class_requires_review(self):
        job={**BASE,"detections":BASE["detections"]+[{"class_id":"extra_card","confidence":0.99}]}
        self.assertEqual(verify(job)["status"],"REVIEW")
    def test_low_confidence_is_review_not_pass(self):
        job={**BASE,"detections":[{"class_id":"black_card","confidence":0.4},BASE["detections"][1]]}
        self.assertEqual(verify(job)["status"],"REVIEW")
    def test_missing_provenance_is_review(self):
        job={k:v for k,v in BASE.items() if k!="model_version"}
        self.assertEqual(verify(job)["status"],"REVIEW")
    def test_no_detections_is_review(self):
        self.assertEqual(verify({**BASE,"detections":[]})["status"],"REVIEW")

if __name__=="__main__": unittest.main()
