import unittest
from tools.validate_platform_compliance import validate

BASE={
 "asset_rights_manifest_pass":True,"originality_review_pass":True,
 "metadata_thumbnail_accuracy_pass":True,"security_secrets_review_pass":True,
 "technical_creative_qc_pass":True,"current_platform_policy_review_pass":True,
 "owner_approval":True,"synthetic_content_disclosure_assessment":"required",
 "youtube_disclosure_applied":True,"platform_policy_review_date":"2026-12-02",
 "official_policy_urls":["https://docs.github.com/site-policy/github-terms/github-terms-of-service",
                         "https://www.youtube.com/t/terms"],
 "final_master_sha256":"a"*64,"automated_publishing_enabled":False
}
class PlatformComplianceTests(unittest.TestCase):
 def test_complete_checklist_is_not_a_platform_guarantee(self):
  self.assertEqual(validate(BASE)["status"],"CHECKLIST_COMPLETE_PENDING_PLATFORM_AND_OWNER_FINAL_REVIEW")
 def test_missing_rights_blocks(self):
  self.assertEqual(validate({**BASE,"asset_rights_manifest_pass":False})["status"],"BLOCKED")
 def test_unknown_disclosure_blocks(self):
  self.assertEqual(validate({**BASE,"synthetic_content_disclosure_assessment":"unknown"})["status"],"BLOCKED")
 def test_required_but_not_applied_blocks(self):
  self.assertEqual(validate({**BASE,"youtube_disclosure_applied":False})["status"],"BLOCKED")
 def test_missing_owner_approval_blocks(self):
  self.assertEqual(validate({**BASE,"owner_approval":False})["status"],"BLOCKED")
 def test_auto_publish_must_remain_disabled(self):
  self.assertEqual(validate({**BASE,"automated_publishing_enabled":True})["status"],"BLOCKED")
 def test_bad_master_hash_blocks(self):
  self.assertEqual(validate({**BASE,"final_master_sha256":"123"})["status"],"BLOCKED")
 def test_missing_policy_review_blocks(self):
  self.assertEqual(validate({**BASE,"official_policy_urls":[]})["status"],"BLOCKED")
if __name__=="__main__": unittest.main()
