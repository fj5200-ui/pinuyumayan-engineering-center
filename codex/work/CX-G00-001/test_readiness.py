import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from readiness import assess
from task_graph import load_graph


WORK_DIR = Path(__file__).resolve().parent
ROOT = WORK_DIR.parents[2]
PACKAGE_ID = "CX-G00-001"
CICD_TASKS = "projects/CICD-V1.0/tasks.json"
CICD_DEPENDENCIES = "projects/CICD-V1.0/dependencies.json"
NSR_TASKS = "projects/NSR-V1.0/tasks.json"
SDG_TASKS = "projects/SDG-V1.1/tasks.json"


def read_json(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def task_row(report, project_id, task_id):
    return next(
        row for row in report["tasks"]
        if (row["project_id"], row["task_id"]) == (project_id, task_id)
    )


def package_assessment(report, project_id, task_id, package_id=PACKAGE_ID):
    return next(
        row for row in report["candidate_assessments"]
        if (row["project_id"], row["task_id"], row["package_id"]) == (project_id, task_id, package_id)
    )


def blocker_codes(row):
    return {reason["code"] for reason in row["blockers"]}


class OriginalRepositoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = load_graph(ROOT)
        cls.report = assess(ROOT)

    def test_preserves_every_original_project_task_and_source(self):
        registry = read_json(ROOT, "registry.json")
        expected_projects = {entry["id"] for entry in registry["projects"]}
        expected_sources = {
            (entry["id"], task["id"]): f"{entry['tasks']}#tasks/{index}"
            for entry in registry["projects"]
            for index, task in enumerate(read_json(ROOT, entry["tasks"])["tasks"])
        }
        self.assertEqual({row["project_id"] for row in self.report["projects"]}, expected_projects)
        self.assertEqual(
            {(row["project_id"], row["task_id"]) for row in self.report["tasks"]},
            expected_sources.keys(),
        )
        self.assertEqual({key: self.graph.sources[key] for key in self.graph.tasks}, expected_sources)
        self.assertEqual(
            {(row["project_id"], row["task_id"]): row["source"] for row in self.report["tasks"]},
            expected_sources,
        )
        self.assertEqual(len(self.report["tasks"]), len(expected_sources))
        self.assertEqual(self.report["summary"]["projects"], 30)
        self.assertEqual(self.report["summary"]["task_records"], 2788)
        self.assertEqual(self.report["summary"]["active_tasks"], 2780)
        self.assertEqual(self.report["summary"]["cancelled_tasks"], 8)
        self.assertEqual(sum(p["acceptance_total"] for p in registry["projects"]), 904)

    def test_only_selected_package_can_produce_candidates_and_none_authorize(self):
        expected = {("INF-V2", "INF-R111"), ("CICD-V1.0", "CICD25"), ("NSR-V1.0", "NSR89")}
        matches = set()
        for task in self.report["tasks"]:
            self.assertIs(task["authorized_to_dispatch"], False)
        for row in self.report["candidate_assessments"]:
            self.assertIs(row["authorized_to_dispatch"], False)
            if row["package_id"] == PACKAGE_ID:
                matches.add((row["project_id"], row["task_id"]))
            if row["status"] == "CANDIDATE":
                self.assertEqual(row["package_id"], PACKAGE_ID)
                self.assertEqual(row["stage"], "G00")
                self.assertEqual(row["lane"], "E")
        self.assertEqual(matches, expected)
        self.assertEqual(package_assessment(self.report, "CICD-V1.0", "CICD25")["status"], "CANDIDATE")
        self.assertIs(self.report["authorized_to_dispatch"], False)
        self.assertIs(self.report["dispatch_performed"], False)
        self.assertIs(self.report["production_verified"], False)

    def test_later_stage_blocks_dependency_ready_work(self):
        task = task_row(self.report, "DSU-V1.0", "DSU01")
        self.assertIs(task["dependency_ready"], True)
        held = package_assessment(self.report, "DSU-V1.0", "DSU01", "CX-G02-001")
        self.assertEqual(held["status"], "BLOCKED")
        self.assertIn("STAGE_NOT_ALLOWED", blocker_codes(held))

    def test_cross_project_coordination_is_not_a_whole_project_dependency(self):
        key = ("FINT-V1.0", "FINT01")
        task = task_row(self.report, *key)
        self.assertGreater(len(self.graph.tasks[key]["cross_project_dependencies"]), 20)
        self.assertFalse(self.graph.edges.get(key, []))
        self.assertIs(task["dependency_ready"], True)
        self.assertNotIn("DEPENDENCY_UNMET", blocker_codes(task))

    def test_oapi_milestones_remain_distinct_from_original_tasks(self):
        project = "OAPI-V1.0"
        proof = (project, "OAPI96#PRE_RETIREMENT_PRODUCTION_REVERIFIED")
        self.assertIn(proof, self.graph.milestones)
        self.assertNotIn(proof, self.graph.tasks)
        self.assertIn(proof, {edge.target for edge in self.graph.edges[(project, "OAPI89")]})
        self.assertNotIn("dependency_cycle", {row["code"] for row in self.graph.issues})
        self.assertIs(task_row(self.report, project, "OAPI89")["dependency_ready"], False)

    def test_cancellation_is_retained_without_executability(self):
        task = task_row(self.report, "SDG-V1.1", "SDG41")
        self.assertIn(("SDG-V1.1", "SDG41"), self.graph.cancelled)
        self.assertIn("CANCELLED_TASK", blocker_codes(task))
        self.assertIs(task["dependency_ready"], False)
        self.assertEqual(task["status"], "CANCELLED")
        self.assertFalse(any(
            (row["project_id"], row["task_id"]) == ("SDG-V1.1", "SDG41")
            for row in self.report["candidate_assessments"]
        ))

    def test_active_lane_and_resource_conflicts_are_reported(self):
        report = assess(ROOT, {"active_jobs": [{
            "lane": "E",
            "hosts": ["W1"],
            "resources": ["first-batch-contract-workspace"],
            "mode": "read_only",
        }]})
        task = task_row(report, "CICD-V1.0", "CICD25")
        candidate = package_assessment(report, "CICD-V1.0", "CICD25")
        self.assertIs(task["dependency_ready"], True)
        self.assertEqual(candidate["status"], "BLOCKED")
        self.assertTrue({"LANE_CONFLICT", "RESOURCE_CONFLICT"} <= blocker_codes(candidate))

    def test_exclusive_host_overlap_allows_bounded_read_only_review(self):
        snapshot = {"active_jobs": [{
            "lane": "B",
            "hosts": ["W1"],
            "resources": ["w1-maintenance-workspace"],
            "mode": "exclusive",
        }]}
        report = assess(ROOT, {**snapshot, "candidate_mode": "exclusive"})
        candidate = package_assessment(report, "CICD-V1.0", "CICD25")
        self.assertEqual(candidate["status"], "BLOCKED")
        self.assertIn("HOST_CONFLICT", blocker_codes(candidate))
        review = package_assessment(assess(ROOT, snapshot), "CICD-V1.0", "CICD25")
        self.assertEqual(review["status"], "CANDIDATE")
        self.assertNotIn("HOST_CONFLICT", blocker_codes(review))

    def test_lane_capacity_is_read_from_the_multi_lane_contract(self):
        lanes = read_json(ROOT, "control/G00-MULTILANE-DISPATCH.json")["lanes"]
        jobs = [
            {"lane": lane["id"], "hosts": lane["hosts"], "resources": lane["resources"], "mode": "read_only"}
            for lane in lanes if lane["id"] in {"A", "B", "C"}
        ]
        with_slots = package_assessment(assess(ROOT, {"active_jobs": jobs[:2]}), "CICD-V1.0", "CICD25")
        full = package_assessment(assess(ROOT, {"active_jobs": jobs}), "CICD-V1.0", "CICD25")
        self.assertEqual(with_slots["status"], "CANDIDATE")
        self.assertEqual(full["status"], "BLOCKED")
        self.assertIn("LANE_CAPACITY_REACHED", blocker_codes(full))


class IsolatedFixtureTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name) / "repo"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__"))

    def save(self, path, data):
        (self.root / path).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def set_dependencies(self, path, replacements):
        data = read_json(self.root, path)
        records = data.get("tasks", data.get("task_dependencies"))
        for task in records:
            if task["id"] in replacements:
                for field in ("depends_on", "dependencies"):
                    if field in task:
                        task[field] = replacements[task["id"]]
        self.save(path, data)

    def assert_cicd25_is_blocked_independently(self, report):
        task = task_row(report, "CICD-V1.0", "CICD25")
        self.assertIs(task["dependency_ready"], False)
        self.assertEqual(package_assessment(report, "CICD-V1.0", "CICD25")["status"], "BLOCKED")
        self.assertEqual(package_assessment(report, "NSR-V1.0", "NSR89")["status"], "CANDIDATE")
        return task

    def test_unknown_dependency_only_blocks_affected_work(self):
        self.set_dependencies(CICD_TASKS, {"CICD25": ["FIXTURE-UNKNOWN"]})
        graph = load_graph(self.root)
        self.assertIn("unknown_dependency", {row["code"] for row in graph.issues})
        self.assert_cicd25_is_blocked_independently(assess(self.root))

    def test_duplicate_original_id_is_not_silently_overwritten(self):
        data = read_json(self.root, CICD_TASKS)
        row = next(task for task in data["tasks"] if task["id"] == "CICD25")
        data["tasks"].append({**row, "title": "Duplicate fixture row"})
        self.save(CICD_TASKS, data)
        graph = load_graph(self.root)
        self.assertIn("duplicate_task_id", {row["code"] for row in graph.issues})
        self.assert_cicd25_is_blocked_independently(assess(self.root))

    def test_cycle_blocks_members_and_dependents_without_stopping_other_projects(self):
        self.set_dependencies(CICD_TASKS, {"CICD17": ["CICD25"], "CICD25": ["CICD17"]})
        graph = load_graph(self.root)
        self.assertIn("dependency_cycle", {row["code"] for row in graph.issues})
        report = assess(self.root)
        self.assert_cicd25_is_blocked_independently(report)
        for task_id in ("CICD17", "CICD26"):
            self.assertIs(task_row(report, "CICD-V1.0", task_id)["dependency_ready"], False)

    def test_cancelled_prerequisite_cannot_supply_readiness(self):
        self.set_dependencies(SDG_TASKS, {"SDG49": ["SDG41"]})
        graph = load_graph(self.root)
        self.assertIn("cancelled_dependency", {row["code"] for row in graph.issues})
        report = assess(self.root)
        self.assertIs(task_row(report, "SDG-V1.1", "SDG49")["dependency_ready"], False)
        self.assertEqual(package_assessment(report, "CICD-V1.0", "CICD25")["status"], "CANDIDATE")

    def test_separate_dependency_file_can_block_on_unverified_original_task(self):
        self.set_dependencies(CICD_DEPENDENCIES, {"CICD25": ["CICD01"]})
        graph = load_graph(self.root)
        edge = next(
            edge for edge in graph.edges[("CICD-V1.0", "CICD25")]
            if edge.target == ("CICD-V1.0", "CICD01")
        )
        self.assertTrue(any(source.startswith(CICD_DEPENDENCIES) for source in edge.sources))
        task = self.assert_cicd25_is_blocked_independently(assess(self.root))
        self.assertIn("DEPENDENCY_UNMET", blocker_codes(task))

    def test_status_label_without_verification_does_not_satisfy_local_prerequisite(self):
        self.set_dependencies(CICD_DEPENDENCIES, {"CICD25": ["CICD01"]})
        data = read_json(self.root, CICD_TASKS)
        source = next(task for task in data["tasks"] if task["id"] == "CICD01")
        source["status"] = "PASS"
        self.save(CICD_TASKS, data)
        self.assert_cicd25_is_blocked_independently(assess(self.root))
        source["implementation_verified"] = True
        self.save(CICD_TASKS, data)
        self.assert_cicd25_is_blocked_independently(assess(self.root))
        source["test_evidence"] = ["fixture-only-implementation-proof"]
        self.save(CICD_TASKS, data)
        report = assess(self.root)
        self.assertIs(task_row(report, "CICD-V1.0", "CICD25")["dependency_ready"], True)
        self.assertIs(package_assessment(report, "CICD-V1.0", "CICD25")["authorized_to_dispatch"], False)
        self.set_dependencies(CICD_DEPENDENCIES, {
            "CICD01": [{"project_id": "NSR-V1.0", "task_id": "NSR02"}],
        })
        blocked = self.assert_cicd25_is_blocked_independently(assess(self.root))
        self.assertIn("PREREQUISITE_DEPENDENCIES_UNMET", blocker_codes(blocked))

    def test_verified_implementation_contract_and_production_are_distinct(self):
        consumer_file = read_json(self.root, CICD_TASKS)
        consumer = next(row for row in consumer_file["tasks"] if row["id"] == "CICD25")
        consumer["cross_project_dependencies"] = [
            {"project_id": "NSR-V1.0", "task_id": "NSR01", "kind": kind}
            for kind in ("task_completion", "contract_readiness", "production_verification")
        ]
        self.save(CICD_TASKS, consumer_file)

        provider_file = read_json(self.root, NSR_TASKS)
        provider = next(row for row in provider_file["tasks"] if row["id"] == "NSR01")
        provider.update(status="PASS", implementation_verified=True, contract_verified=True,
                        evidence=["fixture-only-implementation-proof"])

        def unmet_kinds():
            self.save(NSR_TASKS, provider_file)
            task = task_row(assess(self.root), "CICD-V1.0", "CICD25")
            return {reason["kind"] for reason in task["blockers"] if reason["code"] == "DEPENDENCY_UNMET"}

        self.assertEqual(unmet_kinds(), {"contract_readiness", "production_verification"})
        provider["contract_evidence"] = ["fixture-only-interface-proof"]
        self.assertEqual(unmet_kinds(), {"production_verification"})
        provider["production_verified"] = True
        self.assertEqual(unmet_kinds(), {"production_verification"})
        provider["production_evidence"] = ["fixture-only-production-proof"]
        self.assertEqual(unmet_kinds(), set())
        candidate = package_assessment(assess(self.root), "CICD-V1.0", "CICD25")
        self.assertEqual(candidate["status"], "CANDIDATE")

    def test_contract_proof_can_precede_provider_task_completion(self):
        self.set_dependencies(CICD_TASKS, {"CICD25": [{
            "project_id": "NSR-V1.0", "task_id": "NSR01", "kind": "contract_readiness",
        }]})
        data = read_json(self.root, NSR_TASKS)
        provider = next(row for row in data["tasks"] if row["id"] == "NSR01")
        provider.update(
            depends_on=[{"project_id": "CICD-V1.0", "task_id": "CICD25"}],
            contract_verified=True, contract_evidence=["fixture-only-interface-proof"],
        )
        self.save(NSR_TASKS, data)
        report = assess(self.root)
        self.assertNotIn("dependency_cycle", {issue["code"] for issue in report["issues"]})
        self.assertFalse(task_row(report, "NSR-V1.0", "NSR01")["dependency_ready"])
        self.assertEqual(package_assessment(report, "CICD-V1.0", "CICD25")["status"], "CANDIDATE")

    def test_cli_emits_repeatable_report_without_modifying_repository(self):
        def snapshot():
            return {
                path.relative_to(self.root): (path.stat().st_mtime_ns, hashlib.sha256(path.read_bytes()).hexdigest())
                for path in self.root.rglob("*") if path.is_file()
            }

        before = snapshot()
        command = [sys.executable, str(WORK_DIR.relative_to(ROOT) / "readiness.py"), "--root", "."]
        first = subprocess.run(command, cwd=self.root, check=True, capture_output=True, text=True)
        second = subprocess.run(command, cwd=self.root, check=True, capture_output=True, text=True)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(first.stderr, "")
        self.assertIs(json.loads(first.stdout)["dispatch_performed"], False)
        self.assertEqual(snapshot(), before)


if __name__ == "__main__":
    unittest.main()
