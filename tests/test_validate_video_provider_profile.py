import unittest
from tools.validate_video_provider_profile import evaluate

def verified_profile():
    return {
        "provider":"Example", "model":"Example video model",
        "terms_url":"https://example.com/terms", "license_url":"https://example.com/license",
        "evidence_date":"2026-12-02", "status":"verified",
        "evidence_source":"binding_terms_and_account_ui",
        "free_tier_confirmed":True, "no_card_required":True,
        "api_access_on_free_tier":True, "commercial_use_permitted":True,
        "eu_use_permitted":True, "no_watermark":True,
        "privacy_reviewed":True, "retention_reviewed":True, "quota_documented":True,
        "billing_enabled":False, "payment_method_required":False,
        "price_per_second_usd":0, "max_output_width":1920, "max_output_height":1080,
        "max_clip_seconds":8, "daily_free_video_seconds":900, "quota_type":"documented"
    }

class VideoProviderGateTests(unittest.TestCase):
    def test_complete_zero_cost_profile_only_allows_controlled_test(self):
        result=evaluate(verified_profile())
        self.assertEqual(result["decision"], "ELIGIBLE_FOR_CONTROLLED_TEST")
        self.assertTrue(result["api_integration_authorized"])
        self.assertFalse(result["production_scale_approved"])

    def test_unknown_free_entitlement_fails_closed(self):
        profile=verified_profile()
        profile["free_tier_confirmed"]=None
        result=evaluate(profile)
        self.assertFalse(result["api_integration_authorized"])
        self.assertTrue(any("free_tier_confirmed" in x for x in result["blockers"]))

    def test_720p_candidate_is_rejected_for_1080p_gate(self):
        profile=verified_profile()
        profile["max_output_width"]=1280
        profile["max_output_height"]=720
        result=evaluate(profile)
        self.assertFalse(result["api_integration_authorized"])
        self.assertTrue(any("1920x1080" in x for x in result["blockers"]))

    def test_payment_requirement_is_rejected(self):
        profile=verified_profile()
        profile["payment_method_required"]=True
        result=evaluate(profile)
        self.assertFalse(result["api_integration_authorized"])

    def test_unverified_marketing_quota_is_rejected(self):
        profile=verified_profile()
        profile["quota_type"]="marketing_claim"
        result=evaluate(profile)
        self.assertFalse(result["api_integration_authorized"])

if __name__ == "__main__":
    unittest.main()
