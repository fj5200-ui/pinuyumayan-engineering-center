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
ORIGINAL_BASELINE = "7e56799b2464b521cc504f5fef5c7f7d9fcc19e3"
REVIEW_BASELINE = "708a11601e9f38fb591817419726125108c40bdb"
PARTIAL_MONITORING_BASELINE = "67728d889f9313ca18aba06598a4af813ddb31b2"
SPLIT_CHECKPOINT = "d9ef6bb1734a8a79e10ee36113b9883b1bdfcb3e"
AUDIO_GATE = "g00-audio-restore"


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

    def select_baseline(self, revision):
        git(self.root, "switch", "--detach", revision)
        git(self.root, "update-ref", "refs/remotes/origin/main", "HEAD")

    def update_audio_checkpoints(self, **fields):
        disposition_path = self.root / "control/G00-ISSUE-DISPOSITION.json"
        disposition = json.loads(disposition_path.read_text(encoding="utf-8"))
        item = next(row for row in disposition["open"]
                    if row["id"] == "PRIVATE_ASSET_INDEPENDENT_RESTORE")
        item["audio_restore"].update(fields)
        write_json(disposition_path, disposition)

        master_path = self.root / "control/master.json"
        master = json.loads(master_path.read_text(encoding="utf-8"))
        master["runtime_checkpoint"]["corpus_crosshost_restore"].update(fields)
        write_json(master_path, master)

    def commit_trusted_fixture(self):
        commit_all(self.root)
        git(self.root, "update-ref", "refs/remotes/origin/main", "HEAD")

    def assert_audio_missing(self, reason):
        run = self.run_checker()
        self.assert_failed_with(run, "EVIDENCE_MISSING")
        row = self.gate(run[1], AUDIO_GATE)
        self.assertEqual(row["status"], "MISSING_PUBLIC_EVIDENCE", row)
        self.assertEqual(row["reason"], reason, row)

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

    def test_consecutive_trusted_rounds_keep_their_own_report_receipt_and_monitoring(self):
        rounds = (
            ("583e7a70834cc7dfae0f436baabcb604c37876a3", "1934-multilane", 4022,
             "75e65768481804877f7ebeb39369b642a5f850e4bca8b6e318ddac90a22d3cdf", None, None),
            (ORIGINAL_BASELINE, "2000", 4086, "ec5ab0146e8e7ce71ca448bffeaf1fecc452ea0bfda5bb71b1aea318bf6893ef",
             "NOT_CONFIRMED_OVERLAP", None),
            (REVIEW_BASELINE, "2119", 4214, "155e0ce5ce99e04d46c99f2dd47f2643b17ca72efb899f61a6a8a39d95c00511",
             "NOT_OVERLAPPING_POST_BATCH", None),
            (PARTIAL_MONITORING_BASELINE, "2222", 4342, "de9db174448b9e387ee400cd9e4adbb2863ad2c0bd0a3f1977a5933bd8d3664e",
             "PARTIAL_OVERLAP_MONITOR_STOPPED_ON_RISE_BATCH_ALREADY_FINISHED_WHEN_OBSERVED",
             [1796221571, 1796221573]),
        )
        for revision, round_id, verified, receipt, monitoring, overlap in rounds:
            with self.subTest(round=round_id):
                self.select_baseline(revision)
                code, report = self.run_checker()
                self.assertEqual(code, 0, report)
                row = self.gate(report, AUDIO_GATE)
                self.assertEqual(row["evidence_path"], f"evidence/ueo/2026-12-02-{round_id}.md")
                self.assertEqual(row["scope"], "partial_restore")
                observations = row["observations"]
                self.assertEqual(observations["verified_objects"], verified)
                self.assertEqual(observations["receipt_sha256"], receipt)
                self.assertEqual(observations["source_during_sample"], monitoring)
                self.assertEqual(observations.get("source_during_overlap_epoch"), overlap)
                self.assertIs(observations["source_protection_verified"], False)

    def test_a_later_report_can_be_admitted_by_consistent_trusted_links(self):
        self.select_baseline(PARTIAL_MONITORING_BASELINE)
        evidence_path = "evidence/ueo/2026-12-02-2230-synthetic.md"
        receipt = "a" * 64
        (self.root / evidence_path).write_text(
            "# G00｜2026-12-02 22:30 合成輪次\n\n"
            "- A：實際收據UTC epoch 1796221801–1796221817，1/1、0失敗。"
            "源端採樣UTC epoch 1796221798–1796221803，iowait 20.28%、HTTP200；"
            "於1796221803停止監測(exit 3)，取得停止訊號時傳輸已完成，"
            "未實現全程監測/及時停止，不列來源保護全驗收。\n"
            "- 全部當前4343個獨立音檔實際重新讀回，SHA256及長度一致、零錯誤，"
            "614593285 bytes，SQLite integrity_check=ok，10批收據，剩45192/49535。"
            f"收據SHA256 {receipt}。完整公開音檔、適用私人資產及獨立災難復原仍未驗。\n",
            encoding="utf-8",
        )
        self.update_audio_checkpoints(
            evidence=evidence_path, receipt_sha256=receipt, verified=4343, remaining=45192,
            verified_bytes=614593285, completed_batches=10, latest_batch_verified=1,
            source_during_overlap_epoch=[1796221801, 1796221803],
        )
        self.commit_trusted_fixture()
        code, report = self.run_checker()
        self.assertEqual(code, 0, report)
        row = self.gate(report, AUDIO_GATE)
        self.assertEqual(row["evidence_path"], evidence_path)
        self.assertEqual(row["observations"]["receipt_sha256"], receipt)
        self.assertIs(row["observations"]["source_protection_verified"], False)

    def test_split_control_commits_cannot_supply_the_current_report(self):
        self.select_baseline(SPLIT_CHECKPOINT)
        self.assert_audio_missing("evidence_link_mismatch")

    def test_outside_evidence_namespace_is_rejected_even_if_both_controls_link_it(self):
        for path in ("control/master.json", "evidence/ueo/2026-99-99-9999.md"):
            with self.subTest(path=path):
                self.update_audio_checkpoints(evidence=path)
                self.commit_trusted_fixture()
                self.assert_audio_missing("invalid_evidence_path")

    def test_current_report_cannot_reuse_an_earlier_receipt(self):
        self.select_baseline(PARTIAL_MONITORING_BASELINE)
        path = self.root / "evidence/ueo/2026-12-02-2222.md"
        original = path.read_text(encoding="utf-8")
        wrong = original.replace(
            "de9db174448b9e387ee400cd9e4adbb2863ad2c0bd0a3f1977a5933bd8d3664e",
            "155e0ce5ce99e04d46c99f2dd47f2643b17ca72efb899f61a6a8a39d95c00511",
        )
        self.assertNotEqual(original, wrong)
        path.write_text(wrong, encoding="utf-8")
        self.commit_trusted_fixture()
        self.assert_audio_missing("receipt_version_mismatch")

    def test_earlier_report_or_wrong_manifest_claim_is_rejected(self):
        self.select_baseline(PARTIAL_MONITORING_BASELINE)
        old_path = self.claim(AUDIO_GATE, evidence_path="evidence/ueo/2026-12-02-2119.md")
        self.assert_failed_with(self.with_claims([old_path]), "EVIDENCE_MISSING")
        wrong_manifest = self.claim(AUDIO_GATE, version="0" * 64)
        self.assert_failed_with(self.with_claims([wrong_manifest]), "VERSION_MISMATCH")

    def test_matching_control_records_cannot_replace_the_manifest_version(self):
        self.select_baseline(PARTIAL_MONITORING_BASELINE)
        self.update_audio_checkpoints(manifest_sha256="0" * 64)
        self.commit_trusted_fixture()
        self.assert_audio_missing("manifest_version_mismatch")

    def test_report_must_substantiate_counts_even_if_both_controls_agree(self):
        self.select_baseline(PARTIAL_MONITORING_BASELINE)
        self.update_audio_checkpoints(verified=4343, remaining=45192)
        self.commit_trusted_fixture()
        self.assert_audio_missing("narrative_mismatch")

    def test_partial_monitoring_cannot_be_claimed_as_complete(self):
        self.select_baseline(PARTIAL_MONITORING_BASELINE)
        claim = self.claim(AUDIO_GATE, scope="full_source_monitoring")
        self.assert_failed_with(self.with_claims([claim]), "SCOPE_UNSUPPORTED")
        for overlap in ([1796221571, 1796221587], [1796221571.0, 1796221573.0]):
            with self.subTest(overlap=overlap):
                self.update_audio_checkpoints(source_during_overlap_epoch=overlap)
                self.commit_trusted_fixture()
                self.assert_audio_missing("monitoring_scope_mismatch")

    def test_post_batch_monitoring_must_follow_the_reported_receipt_window(self):
        self.select_baseline(REVIEW_BASELINE)
        path = self.root / "evidence/ueo/2026-12-02-2119.md"
        original = path.read_text(encoding="utf-8")
        wrong = original.replace("21:22:02–21:22:07", "21:21:40–21:21:45")
        self.assertNotEqual(original, wrong)
        path.write_text(wrong, encoding="utf-8")
        self.commit_trusted_fixture()
        self.assert_audio_missing("monitoring_scope_mismatch")


    def test_local_reuse_preserves_prior_source_transfer_evidence(self):
        self.select_baseline("8e1f0b43446c8e390f30610981a4726b7d1bff56")
        code, report = self.run_checker()
        self.assertEqual(code, 0, report)
        row = self.gate(report, AUDIO_GATE)["observations"]
        self.assertEqual(row["verified_objects"], 4405)
        self.assertEqual(row["latest_batch_source_network_reads"], 0)
        self.assertIs(row["source_protection_verified"], False)
        self.assertIsNone(row["source_during_overlap_epoch"])
        self.assertEqual(row["latest_source_transfer"]["verified"], 8)
        self.assertFalse(row["latest_source_transfer"]["source_monitor_complete"])

    def test_local_reuse_cannot_forge_live_monitoring(self):
        self.select_baseline("8e1f0b43446c8e390f30610981a4726b7d1bff56")
        for fields in ({"source_protection_verified": True},
                       {"source_during_overlap_epoch": [1, 2]},
                       {"latest_batch_source_network_reads": 1}):
            with self.subTest(fields=fields):
                self.select_baseline("8e1f0b43446c8e390f30610981a4726b7d1bff56")
                self.update_audio_checkpoints(**fields)
                self.commit_trusted_fixture()
                self.assert_audio_missing("monitoring_scope_mismatch")

    def test_local_reuse_structured_receipt_must_match(self):
        self.select_baseline("8e1f0b43446c8e390f30610981a4726b7d1bff56")
        path = self.root / "evidence/ueo/2026-12-03-0109-local-audio-reuse.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["receipt_sha256_after"] = "0" * 64
        write_json(path, doc)
        self.commit_trusted_fixture()
        self.assert_audio_missing("restore_scope_mismatch")

    def test_previous_source_transfer_cannot_be_upgraded_by_local_copy(self):
        self.select_baseline("8e1f0b43446c8e390f30610981a4726b7d1bff56")
        path = self.root / "evidence/ueo/2026-12-03-0035-corpus-monitor.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["monitor"]["coverage_complete"] = True
        write_json(path, doc)
        self.commit_trusted_fixture()
        self.assert_audio_missing("monitoring_scope_mismatch")


    def test_bounded_source_window_is_not_actual_stop_proof(self):
        self.select_baseline("2ab0e9b0d6ea28ff0e3c41891b430f892f092d30")
        code, report = self.run_checker()
        self.assertEqual(code, 0, report)
        r=self.gate(report,AUDIO_GATE)["observations"]
        self.assertEqual(r["verified_objects"],4406)
        self.assertEqual(r["latest_batch_source_network_reads"],1)
        self.assertFalse(r["source_protection_verified"])
        self.assertFalse(r["actual_timely_stop_verified"])

    def test_bounded_source_rejects_gap_and_fake_stop(self):
        for case in ("gap","stop","health","receipt"):
            with self.subTest(case=case):
                self.select_baseline("2ab0e9b0d6ea28ff0e3c41891b430f892f092d30")
                path=self.root/"evidence/ueo/2026-12-03-1155-corpus-monitor.json"
                d=json.loads(path.read_text())
                if case=="gap":
                    del d["monitor"]["samples"][20]
                elif case=="stop":
                    d["monitor"]["actual_timely_stop_verified"]=True
                elif case=="health":
                    d["monitor"]["samples"][15]["health"]=False
                else:
                    d["receipt_sha256_before"]="0"*64
                write_json(path,d)
                self.commit_trusted_fixture()
                self.assert_audio_missing("receipt_version_mismatch" if case=="receipt" else "monitoring_scope_mismatch")


if __name__ == "__main__":
    unittest.main()
