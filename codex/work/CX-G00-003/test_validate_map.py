import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from validate_map import ValidationError, validate


PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]


class ValidateMapTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.temporary = Path(temporary.name)
        self.mapping_dir = self.temporary / "mappings"
        shutil.copytree(PACKAGE / "mappings", self.mapping_dir)

    def read(self, task_id):
        return json.loads((self.mapping_dir / f"{task_id}.json").read_text(encoding="utf-8"))

    def write(self, task_id, mapping):
        (self.mapping_dir / f"{task_id}.json").write_text(
            json.dumps(mapping, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    def assert_invalid(self, message):
        with self.assertRaisesRegex(ValidationError, message):
            validate(ROOT, mapping_dir=self.mapping_dir)

    def test_real_sourced_map_has_only_candidate_scope(self):
        result = validate(ROOT, mapping_dir=self.mapping_dir)
        self.assertEqual(result["status"], "STRUCTURE_VALID")
        self.assertEqual(result["mapped_tasks"], 5)
        self.assertGreater(result["responsibilities"], 0)
        self.assertIs(result["production_verified"], False)
        self.assertIs(result["automatic_acceptance"], False)

    def test_unknown_provider_project(self):
        mapping = self.read("BAPI01")
        mapping["responsibilities"][0]["provider"] = {"project": "FAKE-V1.0", "task_id": None}
        self.write("BAPI01", mapping)
        self.assert_invalid(r"FAKE-V1\.0")

    def test_unknown_consumer_task(self):
        mapping = self.read("BAPI01")
        mapping["responsibilities"][0]["consumers"][0] = {
            "project": "BAPI-V1.0",
            "task_id": "BAPI999",
        }
        self.write("BAPI01", mapping)
        self.assert_invalid(r"BAPI999")

    def test_real_task_in_wrong_project(self):
        mapping = self.read("DBM01")
        mapping["responsibilities"][0]["consumers"][0] = {
            "project": "OAPI-V1.0",
            "task_id": "BAPI01",
        }
        self.write("DBM01", mapping)
        self.assert_invalid(r"BAPI01")

    def test_cancelled_task_cannot_take_responsibility(self):
        mapping = self.read("DBM01")
        mapping["responsibilities"][0]["provider"] = {"project": "SDG-V1.1", "task_id": "SDG41"}
        self.write("DBM01", mapping)
        self.assert_invalid(r"(?i)cancel+ed")

    def test_source_must_exist(self):
        mapping = self.read("BAPI01")
        missing = "projects/BAPI-V1.0/absent-inventory-source.json"
        mapping["sources"].append(missing)
        self.write("BAPI01", mapping)
        self.assert_invalid(r"absent-inventory-source\.json")

    def test_source_list_retains_original_acceptance(self):
        mapping = self.read("BAPI01")
        mapping["sources"].remove("projects/BAPI-V1.0/ACCEPTANCE.md")
        self.write("BAPI01", mapping)
        self.assert_invalid(r"(?i)authoritative source")

    def test_evidence_cannot_traverse_outside_repository(self):
        outside = self.temporary / "external-contract.txt"
        outside.write_text("Existing synthetic file outside the repository.\n", encoding="utf-8")
        mapping = self.read("DBM01")
        mapping["responsibilities"][0]["evidence"][0]["path"] = os.path.relpath(outside, ROOT)
        self.write("DBM01", mapping)
        self.assert_invalid(r"(?i)external-contract\.txt|source path")

    def test_same_owner_cannot_repeat_interface(self):
        mapping = self.read("BAPI01")
        mapping["responsibilities"].append(mapping["responsibilities"][0])
        self.write("BAPI01", mapping)
        self.assert_invalid(r"duplicate responsibility")

    def test_different_owner_cannot_repeat_interface_across_task_files(self):
        original = self.read("DBM01")
        other = self.read("BAPI01")
        match = next(
            (first, second)
            for first in original["responsibilities"]
            for second in other["responsibilities"]
            if first["provider"] != second["provider"]
        )
        match[1]["interface"] = match[0]["interface"]
        self.write("BAPI01", other)
        self.assert_invalid(r"duplicate responsibility")

    def test_renamed_interface_cannot_repeat_the_same_responsibility(self):
        mapping = self.read("BAPI01")
        alias = dict(mapping["responsibilities"][0], interface="renamed-backend-inventory")
        mapping["responsibilities"].append(alias)
        self.write("BAPI01", mapping)
        self.assert_invalid(r"duplicate responsibility")

    def test_unrecognized_dependency_kind(self):
        mapping = self.read("DBM01")
        mapping["responsibilities"][0]["dependency_kind"] = "project_completion"
        self.write("DBM01", mapping)
        self.assert_invalid(r"(?i)dependency.kind|project_completion")

    def test_baseline_handoff_cannot_be_marked_as_production_verification(self):
        mapping = self.read("BAPI01")
        mapping["responsibilities"][0]["dependency_kind"] = "production_verification"
        self.write("BAPI01", mapping)
        self.assert_invalid(r"live baseline handoff.*dependency kind")

    def test_baseline_handoff_rejects_a_different_registered_provider(self):
        mapping = self.read("BAPI01")
        mapping["responsibilities"][0]["provider"] = {"project": "EV-V7.0", "task_id": None}
        self.write("BAPI01", mapping)
        self.assert_invalid(r"live baseline handoff.*provider")

    def test_original_hard_dependency_cannot_be_changed_to_coordination(self):
        mapping = self.read("OAPI06")
        hard_dependency = next(
            row
            for row in mapping["responsibilities"]
            if row["dependency_kind"] == "task_completion"
            and row["provider"] == {"project": "OAPI-V1.0", "task_id": "OAPI01"}
            and mapping["original_task"] in row["consumers"]
        )
        hard_dependency["dependency_kind"] = "coordination"
        self.write("OAPI06", mapping)
        self.assert_invalid(r"task completion dependency kind must match original")

    def test_planned_dependency_cannot_be_claimed_as_observed_on_l1(self):
        mapping = self.read("INF-R03")
        mapping["observed_l1_dependencies"].append({"provider": "valkey", "consumer": "api"})
        self.write("INF-R03", mapping)
        self.assert_invalid(r"(?i)observed l1 dependencies")

    def test_engineering_host_cannot_be_added_to_initial_z1_roles(self):
        mapping = self.read("INF-R03")
        mapping["initial_z1_roles"].append("engineering-workspace")
        self.write("INF-R03", mapping)
        self.assert_invalid(r"(?i)initial z1 roles")

    def test_oapi_audit_scope_keeps_every_original_task(self):
        mapping = self.read("OAPI06")
        mapping["audit_scope"]["BAPI-V1.0"].remove("BAPI96")
        self.write("OAPI06", mapping)
        self.assert_invalid(r"audit scope differs from original")

    def test_oapi_related_contract_keeps_original_readiness(self):
        mapping = self.read("OAPI06")
        mapping["related_contracts"][0]["readiness"] = "VERIFIED"
        self.write("OAPI06", mapping)
        self.assert_invalid(r"related contracts differ from original")

    def test_oapi_shared_owner_candidates_retain_original_links(self):
        mapping = self.read("OAPI06")
        self.assertTrue(mapping["shared_owner_candidates"])
        mapping["shared_owner_candidates"].clear()
        self.write("OAPI06", mapping)
        self.assert_invalid(r"shared owner candidates differ from original")

    def test_responsibility_requires_evidence_scope(self):
        mapping = self.read("DBM01")
        mapping["responsibilities"][0]["evidence"][0]["scope"] = ""
        self.write("DBM01", mapping)
        self.assert_invalid(r"(?i)scope|evidence")

    def test_responsibility_requires_pending_conditions(self):
        mapping = self.read("DBM01")
        mapping["responsibilities"][0]["pending"] = []
        self.write("DBM01", mapping)
        self.assert_invalid(r"(?i)pending")

    def test_requirements_need_traceable_sources(self):
        mapping = self.read("DBM01")
        mapping["requirements"][0]["sources"] = []
        self.write("DBM01", mapping)
        self.assert_invalid(r"(?i)source")


    def test_requirement_cannot_cite_an_undeclared_source(self):
        mapping = self.read("BAPI01")
        mapping["requirements"][0]["sources"] = ["projects/EV-V7.0/PLAN.md"]
        self.write("BAPI01", mapping)
        self.assert_invalid(r"undeclared requirement sources")


if __name__ == "__main__":
    unittest.main()
