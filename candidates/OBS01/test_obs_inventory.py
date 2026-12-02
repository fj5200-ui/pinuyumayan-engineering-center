import json
import os
import unittest
from pathlib import Path
from obs_inventory import inventory, LEGACY, NEW

def fixture():
    return {"status": "INITIAL_G01_PHYSICAL_PLACEMENT_AND_BUDGET_VALIDATED_NOT_DEPLOYED",
            "live_basis": {"l1_main_roles": ["web", "api"]},
            "services": [
                {"role":"web","host":"Z1","status":LEGACY,"observed_internal_url_dependencies":["api"]},
                {"role":"api","host":"Z1","status":LEGACY,"observed_internal_url_dependencies":[]},
                {"role":"observability-agent","host":"Z1","status":NEW,"observed_internal_url_dependencies":[]}]}

class InventoryTests(unittest.TestCase):
    def test_no_fake_health(self):
        r=inventory(fixture())
        self.assertFalse(r["runtime_verified"])
        self.assertFalse(r["formal_acceptance"])
        self.assertTrue(all(x["runtime_health"]=="NOT_VERIFIED" for x in r["roles"]+r["required_families"]))
    def test_unmapped(self):
        r=inventory(fixture())
        self.assertEqual((r["mapped_family_count"],r["unmapped_family_count"]),(2,10))
    def test_duplicate(self):
        f=fixture(); f["services"].append(f["services"][0])
        with self.assertRaises(ValueError): inventory(f)
    def test_unknown(self):
        f=fixture(); f["services"][0]["role"]="unregistered"
        with self.assertRaises(ValueError): inventory(f)
    def test_wrong_host(self):
        f=fixture(); f["services"][0]["host"]="W1"
        with self.assertRaises(ValueError): inventory(f)
    def test_wrong_state(self):
        f=fixture(); f["services"][0]["status"]=NEW
        with self.assertRaises(ValueError): inventory(f)
    def test_missing_observed(self):
        f=fixture(); f["live_basis"]["l1_main_roles"].append("cms")
        with self.assertRaises(ValueError): inventory(f)
    def test_duplicate_observed(self):
        f=fixture(); f["live_basis"]["l1_main_roles"].append("api")
        with self.assertRaises(ValueError): inventory(f)
    def test_missing_dependency(self):
        f=fixture(); f["services"][0]["observed_internal_url_dependencies"]=["cache"]
        with self.assertRaises(ValueError): inventory(f)
    def test_self_dependency(self):
        f=fixture(); f["services"][0]["observed_internal_url_dependencies"]=["web"]
        with self.assertRaises(ValueError): inventory(f)
    def test_duplicate_dependency(self):
        f=fixture(); f["services"][0]["observed_internal_url_dependencies"]=["api","api"]
        with self.assertRaises(ValueError): inventory(f)
    def test_wrong_placement_state(self):
        f=fixture(); f["status"]="PASS"
        with self.assertRaises(ValueError): inventory(f)
    def test_actual_public_placement(self):
        r=inventory(json.loads(Path(os.environ.get("OBS_PLACEMENT_FILE", str(Path(__file__).resolve().parents[2] / "control/G00-INITIAL-PHYSICAL-PLACEMENT.json"))).read_text()))
        self.assertEqual(r["target_role_count"],11)
        self.assertEqual(r["observed_legacy_count"],9)
        self.assertEqual(r["mapped_family_count"],7)
        self.assertEqual(r["unmapped_family_count"],5)
        self.assertFalse(r["runtime_verified"])

if __name__ == "__main__":
    unittest.main()
