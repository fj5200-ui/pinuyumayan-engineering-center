import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


CHECKER = Path(__file__).resolve().with_name("check_evidence.py")
REPOSITORY = CHECKER.parents[3]


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def commit_all(root):
    git(root, "add", "-A")
    git(root, "-c", "user.name=Synthetic Fixture", "-c", "user.email=fixture@example.invalid",
        "commit", "-m", "Synthetic evidence-checker fixture")


class EvidenceCheckerTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.scratch = Path(temporary.name)
        self.root = self.scratch / "repository"
        baseline = git(REPOSITORY, "rev-parse", "refs/remotes/origin/main").strip()
        git(self.scratch, "clone", "--no-hardlinks", "--no-checkout", str(REPOSITORY), str(self.root))
        git(self.root, "update-ref", "refs/remotes/origin/main", baseline)
        git(self.root, "switch", "--detach", baseline)

    def run_checker(self, *arguments):
        process = subprocess.run(
            [sys.executable, "-B", str(CHECKER), "--root", str(self.root), *arguments],
            capture_output=True,
            text=True,
        )
        self.assertTrue(process.stdout, process.stderr)
        return process.returncode, json.loads(process.stdout)

    def gate(self, report, gate):
        return next(row for row in report["gates"] if row["gate"] == gate)

    def claim(self, gate, **overrides):
        code, report = self.run_checker()
        self.assertEqual(code, 0, report)
        row = self.gate(report, gate)
        self.assertEqual(row["status"], "SCOPED_PUBLIC_EVIDENCE", row)
        result = {key: row[key] for key in ("gate", "evidence_path", "version", "scope")}
        result.update(overrides)
        return result

    def with_claims(self, claims, *arguments):
        path = self.scratch / "claims.json"
        write_json(path, claims)
        return self.run_checker("--claims", str(path), *arguments)

    def assert_failed_with(self, run, code):
        exit_code, report = run
        self.assertNotEqual(exit_code, 0, report)
        self.assertEqual(report["status"], "CHECK_FAILED", report)
        self.assertIn(code, {issue["code"] for issue in report["issues"]}, report)
        self.assertIs(report["automatic_acceptance"], False)
        self.assertIs(report["production_verified"], False)

    def test_public_baseline_reports_scoped_evidence_and_remains_read_only(self):
        before = git(self.root, "status", "--porcelain=v1", "--untracked-files=all")
        head = git(self.root, "rev-parse", "HEAD").strip()
        index_before = (self.root / ".git/index").read_bytes()
        code, report = self.run_checker()
        self.assertEqual(code, 0, report)
        self.assertEqual(report["status"], "REVIEW_REQUIRED")
        self.assertEqual(report["baseline_revision"], git(self.root, "rev-parse", "origin/main").strip())
        self.assertFalse(report["issues"], report)
        self.assertIs(report["automatic_acceptance"], False)
        self.assertIs(report["production_verified"], False)
        required_scopes = {
            "aqm-test-inventory": "inventory_sample",
            "inf-source-audit": "source_structure",
            "g00-isolated-build": "isolated_build",
            "g00-audio-restore": "partial_restore",
        }
        for gate, scope in required_scopes.items():
            with self.subTest(gate=gate):
                row = self.gate(report, gate)
                self.assertEqual(row["scope"], scope)
                self.assertEqual(row["status"], "SCOPED_PUBLIC_EVIDENCE", row)
                self.assertTrue(row["observations"], row)
                self.assertTrue(row["manual_review"], row)
        inventory = self.gate(report, "aqm-test-inventory")
        self.assertEqual(inventory["version_kind"], "application_source_revision")
        self.assertEqual(self.gate(report, "inf-source-audit")["version_kind"], "management_commit")
        restore = self.gate(report, "g00-audio-restore")["observations"]
        self.assertGreater(restore["remaining_objects"], 0)
        self.assertEqual(restore["verified_objects"] + restore["remaining_objects"],
                         restore["manifest_entries"])
        self.assertEqual((self.root / ".git/index").read_bytes(), index_before)
        self.assertEqual(git(self.root, "status", "--porcelain=v1", "--untracked-files=all"), before)
        self.assertEqual(git(self.root, "rev-parse", "HEAD").strip(), head)

    def test_direct_invocation_creates_no_bytecode(self):
        script = self.scratch / CHECKER.name
        shutil.copyfile(CHECKER, script)
        shutil.copyfile(CHECKER.with_name("evidence_catalog.py"), script.with_name("evidence_catalog.py"))
        environment = {key: value for key, value in os.environ.items()
                       if key not in {"PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX"}}
        process = subprocess.run(
            [sys.executable, str(script), "--root", str(self.root)],
            capture_output=True,
            text=True,
            env=environment,
        )
        self.assertEqual(process.returncode, 0, process.stdout or process.stderr)
        self.assertFalse((script.parent / "__pycache__").exists())

    def test_correctly_scoped_claim_is_reviewable(self):
        claim = self.claim("g00-isolated-build")
        code, report = self.with_claims([claim])
        self.assertEqual(code, 0, report)
        self.assertEqual(report["status"], "REVIEW_REQUIRED")
        self.assertIs(report["automatic_acceptance"], False)
        self.assertIs(report["production_verified"], False)

    def test_well_formed_but_wrong_version_is_rejected(self):
        claim = self.claim("inf-source-audit", version="0" * 40)
        self.assert_failed_with(self.with_claims([claim]), "VERSION_MISMATCH")

    def test_missing_evidence_path_is_rejected_even_with_a_candidate_marker(self):
        path = "evidence/ueo/synthetic-marker.md"
        claim = self.claim("g00-isolated-build", evidence_path=path)
        (self.root / path).write_text("", encoding="utf-8")
        self.assert_failed_with(self.with_claims([claim]), "EVIDENCE_MISSING")

    def test_missing_narrative_downgrades_linked_baseline_evidence(self):
        claim = self.claim("g00-isolated-build")
        narrative = self.root / claim["evidence_path"]
        narrative.unlink()
        for content in (None, "# Synthetic marker only\n"):
            with self.subTest(content=content):
                if content is not None:
                    narrative.write_text(content, encoding="utf-8")
                commit_all(self.root)
                git(self.root, "update-ref", "refs/remotes/origin/main", "HEAD")

                code, report = self.run_checker("--baseline-ref", "HEAD")
                self.assert_failed_with((code, report), "EVIDENCE_MISSING")
                row = self.gate(report, claim["gate"])
                self.assertEqual(row["status"], "MISSING_PUBLIC_EVIDENCE", row)
                self.assertTrue(row["manual_review"], row)
                self.assert_failed_with(
                    self.with_claims([claim], "--baseline-ref", "HEAD"), "EVIDENCE_MISSING"
                )

    def test_coherent_restore_counts_must_match_the_public_readback(self):
        path = self.root / "control/G00-ISSUE-DISPOSITION.json"
        policy = json.loads(path.read_text(encoding="utf-8"))
        restore = next(row["audio_restore"] for row in policy["open"]
                       if row["id"] == "PRIVATE_ASSET_INDEPENDENT_RESTORE")
        restore["verified"] += 1
        restore["remaining"] -= 1
        write_json(path, policy)
        commit_all(self.root)
        git(self.root, "update-ref", "refs/remotes/origin/main", "HEAD")

        code, report = self.run_checker("--baseline-ref", "HEAD")
        self.assert_failed_with((code, report), "EVIDENCE_MISSING")
        row = self.gate(report, "g00-audio-restore")
        self.assertEqual(row["status"], "MISSING_PUBLIC_EVIDENCE", row)

    def test_isolated_build_cannot_be_claimed_as_formal_production(self):
        claim = self.claim("g00-isolated-build", scope="production")
        self.assert_failed_with(self.with_claims([claim]), "SCOPE_UNSUPPORTED")

    def test_partial_independent_restore_cannot_be_claimed_as_full(self):
        claim = self.claim("g00-audio-restore", scope="full_restore")
        self.assert_failed_with(self.with_claims([claim]), "SCOPE_UNSUPPORTED")

    def test_self_declared_completion_field_and_duplicate_claim_are_rejected(self):
        claim = self.claim("g00-isolated-build")
        for claims in ([claim, claim], [{**claim, "production_verified": True}], {"claim": claim}):
            with self.subTest(claims=claims):
                self.assert_failed_with(self.with_claims(claims), "INVALID_CLAIMS")

    def test_matching_fabricated_registry_and_master_counters_are_rejected(self):
        registry_path = self.root / "registry.json"
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        counts = registry["projects"][0]
        for key in ("implementation_passed", "production_passed", "acceptance_verified"):
            counts[key] += 1
        write_json(registry_path, registry)

        master_path = self.root / "control/master.json"
        master = json.loads(master_path.read_text(encoding="utf-8"))
        audit = master["snapshot_audit"]
        for key in ("registered_implementation_passed", "registered_production_passed",
                    "registered_acceptance_verified"):
            audit[key] += 1
        write_json(master_path, master)

        self.assert_failed_with(self.run_checker(), "PROTECTED_SOURCE_CHANGED")
        git(self.root, "add", "registry.json", "control/master.json")
        git(self.root, "restore", "--source=HEAD", "--worktree", "registry.json", "control/master.json")
        self.assert_failed_with(self.run_checker(), "PROTECTED_SOURCE_CHANGED")
        git(self.root, "restore", "--worktree", "registry.json", "control/master.json")
        commit_all(self.root)
        self.assertFalse(git(self.root, "status", "--porcelain=v1"))
        self.assert_failed_with(self.run_checker(), "PROTECTED_SOURCE_CHANGED")
        self.assert_failed_with(self.run_checker("--baseline-ref", "HEAD"), "BASELINE_UNAVAILABLE")


if __name__ == "__main__":
    unittest.main()
