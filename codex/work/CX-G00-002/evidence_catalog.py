"""Correlate scoped public evidence without interpreting it as acceptance."""

import re


BUILD_BASELINE = "control/G00-BUILD-AND-DEPENDENCY-BASELINE.json"
SOURCE_AUDIT = "control/G00-SOURCE-CONTRACT-AUDIT.json"
DISPOSITION = "control/G00-ISSUE-DISPOSITION.json"
MASTER = "control/master.json"
LANES = "control/G00-MULTILANE-DISPATCH.json"
CVE_SCOPE = "control/CVE-GATE-SCOPE.json"
AUDIO_PRIOR_REPORT = "evidence/ueo/2026-12-02-1934-multilane.md"
AUDIO_LATEST_REPORT = "evidence/ueo/2026-12-02-2000.md"


class EvidenceMismatch(ValueError):
    """A record does not substantiate the catalog's bounded observation."""


def require(condition, reason):
    if not condition:
        raise EvidenceMismatch(reason)


def narrative(text, *anchors):
    require(isinstance(text, str), "malformed_record")
    for anchor in anchors:
        pattern = re.escape(anchor)
        if anchor[0].isdigit():
            pattern = r"(?<![0-9])" + pattern
        if anchor[-1].isdigit():
            pattern += r"(?![0-9])"
        require(re.search(pattern, text) is not None, "narrative_mismatch")


def record_link(record, path):
    require(record["evidence"] == path, "evidence_link_mismatch")


def version(value, length):
    require(isinstance(value, str) and re.fullmatch(rf"[a-f0-9]{{{length}}}", value), "invalid_version")
    return value


def count(mapping, key, minimum=0):
    value = mapping[key]
    require(type(value) is int and value >= minimum, "invalid_observed_count")
    return value


def issue(document, section, issue_id):
    matches = [item for item in document[section] if item["id"] == issue_id]
    require(len(matches) == 1, "issue_record_missing_or_duplicate")
    return matches[0]


def application_source(read_text, build):
    revision = version(build["source"]["revision"], 40)
    narrative(read_text("evidence/ueo/2026-12-02-1305.md"), f"revision {revision}")
    return revision


def inventory(read_json, read_text, path, report, _management_revision):
    build = read_json(BUILD_BASELINE)
    record_link(build, path)
    revision = application_source(read_text, build)
    workspaces = build["static_dependency_inventory"]["test_source_inventory"]
    totals = {name: count(workspaces[name], "files", 1) for name in ("admin", "api", "web")}
    named = {name: count(workspaces[name], "named_tests", 1) for name in totals}
    require(all(named[name] <= totals[name] for name in totals), "invalid_observed_count")
    regression = build["regressions"]
    require(regression["status"] == "TOOL_BLOCKED_NOT_EXECUTED" and count(regression, "logs_present") == 0,
            "regression_scope_mismatch")
    narrative(report, f"{sum(totals.values())}個測試/支援程式來源中{sum(named.values())}個具test/spec檔名",
              "計數不是實際執行", "實查對應log數0",
              f"admin {totals['admin']}/{named['admin']}", f"api {totals['api']}/{named['api']}",
              f"web{totals['web']}/{named['web']}")
    return revision, {
        "test_and_support_source_files": sum(totals.values()),
        "named_test_or_spec_files": sum(named.values()),
        "additional_regression_status": regression["status"],
    }


def source_audit(read_json, _read_text, _path, report, management_revision):
    audit = read_json(SOURCE_AUDIT)
    revision = version(audit["source_commit"], 40)
    require(management_revision(revision), "unknown_management_revision")
    require(audit["status"] == "STRUCTURE_VERIFIED_SEMANTIC_READINESS_PENDING", "audit_scope_mismatch")
    counts = audit["counts"]
    metrics = {key: count(counts, key, 1) for key in (
        "projects", "project_files_read", "project_file_bytes", "unique_declared_local_paths",
        "dependency_files", "mirrored_task_rows", "cross_contract_records",
        "cross_project_dependency_references", "shared_owner_candidates",
    )}
    require(all(count(counts, key) == 0 for key in (
        "git_blob_hash_mismatches", "file_read_errors", "missing_declared_paths", "mirror_mismatches",
    )), "audit_errors_present")
    narrative(report, f"main commit {revision}", SOURCE_AUDIT, f"全{metrics['projects']}工程",
              f"{metrics['project_files_read']}個project blob（{metrics['project_file_bytes']:,} bytes）",
              f"{metrics['unique_declared_local_paths']}個唯一專案檔案路徑全部存在",
              f"{metrics['dependency_files']}份獨立dependencies.json",
              f"{metrics['mirrored_task_rows']}份逐任務鏡像依賴",
              f"{metrics['cross_contract_records']}筆跨工程契約引用",
              f"{metrics['cross_project_dependency_references']}筆cross_project_dependencies",
              f"{metrics['shared_owner_candidates']}筆shared_owner_candidates", "不等同語義契約或正式驗收")
    return revision, metrics


def isolated_build(read_json, read_text, path, report, _management_revision):
    build = read_json(BUILD_BASELINE)
    record_link(build, path)
    revision = application_source(read_text, build)
    patch = version(build["source"]["maintenance_patch_sha256"], 64)
    narrative(read_text("evidence/ueo/2026-12-02-1540.md"), f"commit {revision}", f"修補SHA256 {patch}")
    require(build["status"] == "ALL_THREE_WORKSPACE_BUILDS_VERIFIED_STAGED_NOT_RELEASE_APPROVED",
            "build_scope_mismatch")
    names = ("api", "cms", "web")
    require(all(build["builds"][name]["build"] == build["builds"][name]["typecheck"] == "PASS"
                for name in names), "workspace_build_or_typecheck_incomplete")
    web = build["builds"]["web"]
    cms = build["builds"]["cms"]
    counts = {name: count(build["builds"][name], "matched", 1) for name in ("web", "cms")}
    require(all(count(item, "live_routes", 1) == count(item, "build_routes", 1) == counts[name]
                for name, item in (("web", web), ("cms", cms))), "route_counts_mismatch")
    narrative(report, "三工作區完整build/typecheck均有實證",
              f"Web{counts['web']}/{counts['web']}、CMS{counts['cms']}/{counts['cms']}",
              "不以路由數量相同冒稱功能相同", "不是正式部署包")
    return revision, {"isolated_builds_and_typechecks": list(names), "matched_route_keys": counts,
                      "maintenance_patch_sha256": patch}


def audio_restore(read_json, read_text, path, report, _management_revision):
    item = issue(read_json(DISPOSITION), "open", "PRIVATE_ASSET_INDEPENDENT_RESTORE")
    restore = item["audio_restore"]
    record_link(restore, path)
    manifest = version(restore["manifest_sha256"], 64)
    receipt = version(restore["receipt_sha256"], 64)
    total = count(restore, "total", 1)
    verified = count(restore, "verified", 1)
    remaining = count(restore, "remaining", 1)
    verified_bytes = count(restore, "verified_bytes", 1)
    batches = count(restore, "completed_batches", 1)
    require(verified + remaining == total and restore["status"] == "PARTIAL_VERIFIED_SINGLE_WORKER_RESUMED"
            and item["status"] == "OPEN_SCOPE_RECONCILIATION", "restore_scope_mismatch")
    narrative(read_text("evidence/ueo/2026-12-02-1651.md"), f"{total}唯一asset", f"SHA256 {manifest}")
    if path == AUDIO_PRIOR_REPORT:
        narrative(report, f"讀回當前{verified}個物件、{verified_bytes} bytes、{batches}個完整批次",
                  f"receipt SHA256 {receipt}", f"剩{remaining}/{total}", "SQLite integrity_check PASS")
    else:
        narrative(report, f"持久化 {verified}/{total}、{verified_bytes} bytes，餘{remaining}",
                  f"{batches}批收據，所有{verified}檔案重新讀回 SHA256及長度、0錯誤",
                  f"SQLite integrity_check=ok，收據SHA256 {receipt}", "僅公開音檔部分獨立復原")
        require(restore["source_during_sample"] == "NOT_CONFIRMED_OVERLAP", "monitoring_scope_mismatch")
        narrative(report, "無法確認該樣本與短批傳輸重疊")
    return manifest, {
        "manifest_entries": total, "verified_objects": verified, "remaining_objects": remaining,
        "verified_bytes": verified_bytes, "completed_batches": batches, "receipt_sha256": receipt,
        "source_during_sample": restore.get("source_during_sample"),
    }


def tts_restore(read_json, _read_text, path, report, _management_revision):
    item = issue(read_json(DISPOSITION), "closed", "TTS_RECORD_FILE_LEVEL_RESTORE")
    record_link(item, path)
    receipt = version(item["receipt_sha256"], 64)
    require(item["status"] == "RESOLVED_VERIFIED_ISOLATED", "restore_scope_mismatch")
    narrative(item["scope_limit"], "Same backup host isolated file restoration")
    counts = re.search(r"hash (\d+)/(\d+), JSON (\d+)/(\d+), JSONL (\d+)/(\d+) and SQLite (\d+)/(\d+)",
                       item["resolution"])
    require(counts is not None, "malformed_restore_observation")
    verified, total, json_ok, json_total, jsonl_ok, jsonl_total, sqlite_ok, sqlite_total = map(int, counts.groups())
    require(0 < verified == total == json_total + jsonl_total + sqlite_total
            and (json_ok, jsonl_ok, sqlite_ok) == (json_total, jsonl_total, sqlite_total), "restore_count_mismatch")
    narrative(report, f"{verified}/{total} hash通過", f"{json_ok}/{json_total} JSON",
              f"{jsonl_ok}/{jsonl_total} JSONL", f"{sqlite_ok}/{sqlite_total} SQLite",
              f"收據SHA256 {receipt}", "同一備份主機的新隔離目錄")
    return receipt, {"records_with_hash_readback": verified, "json_verified": json_ok,
                     "jsonl_verified": jsonl_ok, "sqlite_verified": sqlite_ok}


def writer_smoke(read_json, _read_text, path, report, _management_revision):
    lanes = read_json(LANES)
    locks = read_json(MASTER)["gates"]["locks"]["multilane_scope"]
    record_link(locks, path)
    require(locks["contract"] == LANES and locks["all_writers"] == "NOT_VERIFIED"
            and locks["status"] == "ACTUAL_TWO_SCOPE_COEXISTENCE_AND_CONFLICT_ISOLATION_SMOKE_PASS",
            "writer_scope_mismatch")
    policy = lanes["policy_id"]
    require(policy == "UEO-G00-MULTILANE-V1", "invalid_version")
    scopes = {lane["id"]: lane["scope_lock"] for lane in lanes["lanes"] if lane["id"] in ("A", "E")}
    narrative(report, LANES, f"{lanes['coordinator']['run_lock']}租約",
              f"A {scopes['A']}及E {scopes['E']}", "兩鎖同時有效", "實際exit3、ok=false", "E check仍通過")
    return policy, {"observed_lanes": ["A", "E"], "scope_locks": scopes, "conflicting_a_exit_code": 3}


def maintenance_smoke(read_json, read_text, _path, report, _management_revision):
    maintenance = read_json(MASTER)["gates"]["l1_upgrade_mode"]["control_implementation"]
    db = maintenance["recovery_evidence"]["db_integration"]
    record_link(db, "evidence/ueo/2026-12-02-1624.md")
    sso = maintenance["native_sso"]
    passed = count(sso, "pass", 1)
    total = count(sso, "total", 1)
    revision = version(maintenance["source_revision"], 40)
    earlier = read_text("evidence/ueo/2026-12-02-1305.md")
    narrative(earlier, f"revision {revision}", f"{passed}/{total}")
    combined = count(db, "combined_groups", 1)
    require(0 < passed < total and db["status"] == "ISOLATED_SOURCE_AND_TESTS_VERIFIED_NOT_INSTALLED"
            and db["automatic_write"] is False and count(db, "existing_runtime_new_files") == 0,
            "maintenance_scope_mismatch")
    narrative(report, f"聯合測試{combined}/{combined}群組通過", "實際Caddy", "既有runtime中新四檔存在數0",
              "正式連線綁定、角色授權、實際DB/代理回寫與回復、公告發布、SSO及正式管理入口仍未通過")
    return revision, {"isolated_db_proxy_groups": combined, "prior_native_sso_passed": passed,
                      "prior_native_sso_total": total, "runtime_installation": "NOT_INSTALLED"}


def cve_scope(read_json, _read_text, path, report, _management_revision):
    policy = read_json(CVE_SCOPE)
    record_link(policy, path)
    observed = policy["observed_evidence"]
    gates = policy["stage_gates"]
    revision = count(policy, "schema_version", 1)
    require(revision == 1 and observed["independent_openscap_status"] == "BLOCKED_TOOL_RESTRICTION_NOT_EXECUTED"
            and observed["termalin_cve_data_status"] == "EXISTING_SCAN_TIMESTAMPS_NOT_REFRESHED"
            and count(observed, "independent_scan_result_count") == 0
            and [gate["stage"] for gate in gates] == [
                "G00", "G01", "Production release / public exposure / affected high-risk work"]
            and gates[0]["independent_scan_missing"] == "NOT_GLOBAL_BLOCKER_FOR_ISOLATED_NONPRODUCTION_WORK_BY_ITSELF"
            and gates[2]["status"] == "NOT_VERIFIED", "cve_scope_mismatch")
    narrative(report, "OpenSCAP 實際 eval 未執行、結果0", "不再一律阻塞隔離、非正式開發",
              "須先通過全部適用原資安驗收")
    return str(revision), {"new_independent_scan_results": 0, "production_security": "NOT_VERIFIED",
                           "missing_scan_alone_blocks_isolated_development": False}


CATALOG = (
    ("aqm-test-inventory", "1522.md", "application_source_revision", "inventory_sample", inventory, (
        "依 AQM01 核對全站腳本及工具版本、測試資料與核准的去識別範圍、CI/CD 工作與設定、實際測試報告和未完成項，取得有版本及範圍的完整清冊。",
        "待合法 QA 取得同版本實際回歸結果；先前額外三組回歸沒有執行證據。",
    )),
    ("inf-source-audit", "1315.md", "management_commit", "source_structure", source_audit, (
        "核對稽核來源提交後的變更，逐項確認全部原規格、狀態、驗收引用的語義及版本。",
        "確認首批適用跨工程契約的具體責任、實例、相依及實際 writer 整合。",
    )),
    ("g00-isolated-build", "1522.md", "application_source_revision", "isolated_build", isolated_build, (
        "由 UEO 對實際候選及發布物版本重驗必要功能、完整回歸及正式環境驗收；確認原產物指紋與版本對應。",
    )),
    ("g00-audio-restore", "2000.md", "manifest_sha256", "partial_restore", audio_restore, (
        "重讀同版完整清冊、獨立目的地實際資料與最終收據，核對已還原物件覆蓋、長度、雜湊和剩餘項。",
        "核對來源在還原批次期間的有效監測、健康、壓力及來源保護，確認監測時點與批次重疊。",
        "補齊適用私人資產、各資料庫與加密封裝的全量獨立還原，依原規格核對 RPO/RTO。",
    )),
    ("g00-tts-restore", "1633.md", "receipt_sha256", "same_host_file_restore", tts_restore, (
        "核對同備份主機還原的紀錄與實際音檔對應，依原規格取得跨故障域及其他適用資產獨立復原實證。",
    )),
    ("g00-writer-smoke", "1934-multilane.md", "policy_version", "two_scope_lock_smoke", writer_smoke, (
        "確認所有適用正式 writer 的當前租約、owner/fence、互斥本地鎖、資源競爭、拒絕及釋放證據。",
    )),
    ("g00-maintenance-smoke", "1624.md", "application_source_revision", "isolated_maintenance_observation",
     maintenance_smoke, (
         "重驗修正後 SSO/MFA、正式管理入口和授權 CMS 操作、公開路由與 API 隔離、實際執行器／公告及可逆啟用回滾。",
     )),
    ("g00-cve-scope", "cve-gate-scope.md", "policy_schema_version", "security_scope_policy", cve_scope, (
        "依適用原閘門核對當前證據、重大殘餘風險及對受影響高風險操作和正式發布的放行條件。",
    )),
)


def collect_evidence(read_json, read_text, management_revision):
    """Check known public sources from the selected management Git tree."""
    rows = []
    for gate, name, kind, scope, check, manual_review in CATALOG:
        path = f"evidence/ueo/2026-12-02-{name}"
        row = {
            "gate": gate, "evidence_path": path, "version": None, "version_kind": kind,
            "scope": scope, "observations": {}, "manual_review": list(manual_review),
            "status": "MISSING_PUBLIC_EVIDENCE",
        }
        try:
            if gate == "g00-audio-restore":
                current = issue(read_json(DISPOSITION), "open", "PRIVATE_ASSET_INDEPENDENT_RESTORE")
                path = current["audio_restore"]["evidence"]
                require(path in (AUDIO_PRIOR_REPORT, AUDIO_LATEST_REPORT), "evidence_link_mismatch")
                row["evidence_path"] = path
            report = read_text(path)
            narrative(report)
            observed_version, observations = check(read_json, read_text, path, report, management_revision)
        except FileNotFoundError:
            row["reason"] = "missing_source"
        except EvidenceMismatch as exc:
            row["reason"] = str(exc)
        except (KeyError, TypeError, ValueError, OSError):
            row["reason"] = "malformed_or_unreadable_record"
        else:
            row.update(version=observed_version, observations=observations, status="SCOPED_PUBLIC_EVIDENCE")
        rows.append(row)
    return rows
