import csv, tempfile, unittest
from pathlib import Path
from tools.validate_asset_rights_manifest import validate

class RightsManifestTests(unittest.TestCase):
    def write(self, row):
        f=tempfile.NamedTemporaryFile("w",newline="",encoding="utf-8",delete=False)
        fields=["asset_id","episode_id","asset_type","source_url_or_origin","exact_asset_version","license_name","license_url","commercial_use_allowed","attribution_required","attribution_text","proof_file","sha256","status","notes"]
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerow(row); f.close()
        self.addCleanup(Path(f.name).unlink,missing_ok=True); return f.name
    def base(self):
        return {"asset_id":"A1","episode_id":"S01E01","asset_type":"audio","source_url_or_origin":"Original generated","exact_asset_version":"v1","license_name":"CC0-1.0","license_url":"https://creativecommons.org/publicdomain/zero/1.0/","commercial_use_allowed":"YES","attribution_required":"NO","attribution_text":"","proof_file":"rights/A1.txt","sha256":"a"*64,"status":"APPROVED","notes":""}
    def test_approved_manifest_passes(self): self.assertTrue(validate(self.write(self.base()))["passed"])
    def test_pending_manifest_fails(self):
        r=self.base(); r["status"]="PENDING"; self.assertFalse(validate(self.write(r))["passed"])
    def test_missing_hash_fails(self):
        r=self.base(); r["sha256"]=""; self.assertFalse(validate(self.write(r))["passed"])
    def test_empty_manifest_fails(self):
        f=tempfile.NamedTemporaryFile("w",delete=False); f.write(",".join(self.base().keys())+"\n"); f.close()
        self.addCleanup(Path(f.name).unlink,missing_ok=True); self.assertFalse(validate(f.name)["passed"])

if __name__=="__main__": unittest.main()
