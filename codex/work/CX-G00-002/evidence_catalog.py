"""Correlate scoped public evidence without interpreting it as acceptance."""

from datetime import datetime, time
import re


BUILD_BASELINE = "control/G00-BUILD-AND-DEPENDENCY-BASELINE.json"
SOURCE_AUDIT = "control/G00-SOURCE-CONTRACT-AUDIT.json"
DISPOSITION = "control/G00-ISSUE-DISPOSITION.json"
MASTER = "control/master.json"
LANES = "control/G00-MULTILANE-DISPATCH.json"
CVE_SCOPE = "control/CVE-GATE-SCOPE.json"
AUDIO_ROUND_PATH = re.compile(
    r"evidence/ueo/(?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})-"
    r"(?P<hour>[0-9]{2})(?P<minute>[0-9]{2})(?:-[a-z0-9]+)*\.md"
)
PARTIAL_MONITORING = "PARTIAL_OVERLAP_MONITOR_STOPPED_ON_RISE_BATCH_ALREADY_FINISHED_WHEN_OBSERVED"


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


def audio_round(path):
    round_id = AUDIO_ROUND_PATH.fullmatch(path) if isinstance(path, str) else None
    require(round_id is not None, "invalid_evidence_path")
    try:
        datetime.fromisoformat(f"{round_id['date']}T{round_id['hour']}:{round_id['minute']}")
    except ValueError as exc:
        raise EvidenceMismatch("invalid_evidence_path") from exc
    return round_id


def audio_checkpoint(read_json):
    checkpoint = read_json(MASTER)["runtime_checkpoint"]
    require(checkpoint["issue_disposition"] == DISPOSITION, "evidence_link_mismatch")
    disposition = read_json(DISPOSITION)
    item = issue(disposition, "open", "PRIVATE_ASSET_INDEPENDENT_RESTORE")
    master_restore = checkpoint["corpus_crosshost_restore"]
    path = item["audio_restore"]["evidence"]
    record_link(master_restore, path)
    audio_round(path)
    transport = issue(disposition, "closed", "CORPUS_CROSS_HOST_RECOVERY_TRANSPORT")
    require(transport["status"] == "RESOLVED_VERIFIED_SCOPED", "manifest_inventory_mismatch")
    audio_round(transport["evidence"])
    return item, master_restore, checkpoint["corpus_ledger"], transport["evidence"]


def audio_line(report, marker):
    lines = [line for line in report.splitlines() if line.startswith("- ") and re.search(marker, line)]
    require(len(lines) == 1, "narrative_mismatch")
    return lines[0]


def match_once(pattern, text, reason):
    matches = re.findall(pattern, text)
    require(len(matches) == 1, reason)
    return matches[0]


def audio_monitoring(report, restore, legacy):
    state = restore.get("source_during_sample")
    require((state is None) == legacy, "monitoring_scope_mismatch")
    if state != PARTIAL_MONITORING:
        require("source_during_overlap_epoch" not in restore and "source_during_iowait_pct" not in restore,
                "monitoring_scope_mismatch")
    observations = {"source_during_sample": state, "source_protection_verified": False}
    activity = audio_line(report, r"^- A(?:：|解決)")
    batch = restore["latest_batch_verified"]
    narrative(activity, f"{batch}/{batch}", "0失敗")
    if legacy:
        return observations

    if state == "NOT_CONFIRMED_OVERLAP":
        narrative(activity, "未取得讀數", "無法確認該樣本與短批傳輸重疊")
    elif state == "NOT_OVERLAPPING_POST_BATCH":
        clock = r"([0-9]{2}:[0-9]{2}:[0-9]{2})"
        sampled = match_once(rf"實際落在{clock}–{clock}", activity, "monitoring_scope_mismatch")
        transferred = match_once(rf"未與{clock}–{clock}收據時間重疊", activity, "monitoring_scope_mismatch")
        start, end = map(time.fromisoformat, transferred)
        sample_start, sample_end = map(time.fromisoformat, sampled)
        require(start < end <= sample_start < sample_end, "monitoring_scope_mismatch")
        narrative(activity, "不冒稱期間監測通過")
    elif state == PARTIAL_MONITORING:
        window = r"([0-9]+)–([0-9]+)"
        transferred = match_once(rf"實際收據UTC epoch {window}", activity, "monitoring_scope_mismatch")
        sampled = match_once(rf"源端採樣UTC epoch {window}", activity, "monitoring_scope_mismatch")
        start, end = map(int, transferred)
        sample_start, sample_end = map(int, sampled)
        overlap = [max(start, sample_start), min(end, sample_end)]
        require(0 < start < end and 0 < sample_start < sample_end
                and 0 < overlap[1] - overlap[0] < end - start
                and restore["source_during_overlap_epoch"] == overlap, "monitoring_scope_mismatch")
        iowait = float(match_once(r"iowait ([0-9]+(?:\.[0-9]+)?)%、HTTP200", activity,
                                  "monitoring_scope_mismatch"))
        require(0 <= iowait <= 100 and type(restore["source_during_iowait_pct"]) in (int, float)
                and iowait == restore["source_during_iowait_pct"], "monitoring_scope_mismatch")
        narrative(activity, f"於{sample_end}停止監測(exit 3)", "取得停止訊號時傳輸已完成",
                  "未實現全程監測/及時停止", "不列來源保護全驗收")
        observations["source_during_overlap_epoch"] = overlap
    else:
        raise EvidenceMismatch("monitoring_scope_mismatch")
    return observations


def local_reuse_observations(read_json, read_text, path, report, restore, master_restore):
    # A local verified copy has no source transfer or live source coverage.
    # Cross-check the two trusted checkpoints and their structured receipts.
    state = "NO_SOURCE_TRANSFER_LOCAL_VERIFIED_COPY"
    method = "INDEPENDENT_LOCAL_VERIFIED_HASH_REUSE"
    for key in ("structured_evidence", "latest_batch_method", "latest_batch_source_network_reads",
                "latest_batch_elapsed_seconds", "latest_batch_source_monitoring",
                "source_protection_verified", "local_reuse", "latest_source_transfer"):
        require(type(restore[key]) is type(master_restore[key]) and restore[key] == master_restore[key],
                "monitoring_scope_mismatch")
    require(restore["latest_batch_method"] == method
            and count(restore, "latest_batch_source_network_reads") == 0
            and restore["latest_batch_source_monitoring"] == "NOT_APPLICABLE_LOCAL_COPY"
            and restore["source_protection_verified"] is False
            and restore["source_during_sample"] == state
            and restore["source_during_overlap_epoch"] is None
            and restore["source_during_iowait_pct"] is None, "monitoring_scope_mismatch")
    rid = audio_round(path)
    narrative(report.split("\n", 1)[0], f"{rid['date']} {rid['hour']}:{rid['minute']}")
    structured = restore["structured_evidence"]
    require(isinstance(structured, str)
            and re.fullmatch(r"evidence/ueo/[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}-local-audio-reuse\.json", structured)
            and structured.startswith(f"evidence/ueo/{rid['date']}-{rid['hour']}{rid['minute']}-"),
            "invalid_evidence_path")
    entry = read_json(structured)
    require(entry["schema_version"] == 1 and entry["method"] == method
            and count(entry, "source_network_reads") == 0
            and entry["source_monitoring"] == "NOT_APPLICABLE_TO_LOCAL_COPY; previous live-source protection remains unverified",
            "monitoring_scope_mismatch")
    n = count(entry, "new_verified", 1)
    previous = count(entry, "previous_verified", 1)
    batch_bytes = count(entry, "batch_bytes", 1)
    elapsed = entry["batch_elapsed_seconds"]
    require(type(elapsed) in (int, float) and 0 < elapsed == restore["latest_batch_elapsed_seconds"]
            and n == count(restore, "latest_batch_verified", 1)
            and previous + n == count(entry, "verified", 1)
            and all(count(entry, k, 1) == count(restore, k, 1)
                    for k in ("total", "verified", "remaining", "verified_bytes", "completed_batches"))
            and entry["manifest_sha256"] == restore["manifest_sha256"]
            and entry["receipt_sha256_after"] == restore["receipt_sha256"]
            and version(entry["receipt_sha256_before"], 64) != entry["receipt_sha256_after"]
            and count(entry, "failed") == 0
            and count(entry, "all_new_objects_readback", 1) == n
            and entry["source_and_destination_hash_verified"] is True
            and entry["destination_distinct_files"] is True
            and entry["sqlite_quick_check"] == "ok"
            and entry["existing_source_files_changed"] is False
            and entry["production_verified"] is False
            and entry["full_restore_verified"] is False, "restore_scope_mismatch")
    reuse = restore["local_reuse"]
    require(count(reuse, "verified", 1) == n and count(reuse, "bytes", 1) == batch_bytes
            and count(reuse, "source_network_reads") == 0
            and count(reuse, "remaining_duplicate_opportunities") ==
            count(entry["remaining_duplicate_opportunities"], "after_one_fetch_per_hash_and_size"),
            "checkpoint_mismatch")
    readback = audio_line(report, r"新收據SHA256 ")
    require(match_once(r"新收據SHA256 ([a-f0-9]{64})(?![0-9A-Za-z])",
                       readback, "receipt_version_mismatch") == restore["receipt_sha256"],
            "receipt_version_mismatch")
    narrative(readback, f"{n}/{n}、0失敗", f"{batch_bytes} bytes", f"{elapsed}秒",
              "來源網路讀取0", "不冒稱實際來源監測",
              f"收據{entry['verified']}/{entry['total']}、{entry['verified_bytes']} bytes、餘{entry['remaining']}、{entry['completed_batches']}批",
              "quick_check=ok", structured, f"僅新增{n}筆驗證", f"既有{previous}筆全量讀回證據沿用")
    # The preceding actual transfer is not the current batch: retain its own
    # structured monitoring result and check the original receipt relationship.
    prior = restore["latest_source_transfer"]
    prior_path = prior["evidence"]
    prior_id = audio_round(prior_path)
    prior_report = read_text(prior_path)
    prior_structured = match_once(
        r"精確監測紀錄見 (evidence/ueo/[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}-corpus-monitor\.json)",
        prior_report, "monitoring_scope_mismatch")
    require(prior_structured.startswith(f"evidence/ueo/{prior_id['date']}-{prior_id['hour']}{prior_id['minute']}-")
            and prior_path != path, "invalid_evidence_path")
    earlier = read_json(prior_structured)
    batch, monitor = earlier["batch"], earlier["monitor"]
    start, end = batch["started_epoch"], batch["completed_epoch"]
    overlap = monitor["overlap_epoch"]
    require(isinstance(overlap, list) and len(overlap) == 2
            and all(type(x) in (int, float) for x in overlap)
            and start <= overlap[0] < overlap[1] <= end
            and overlap[1]-overlap[0] < end-start
            and monitor["coverage_complete"] is False
            and monitor["actual_timely_stop_verified"] is False
            and prior["source_monitor_complete"] is False
            and prior["source_during_overlap_epoch"] == overlap
            and type(prior["source_during_iowait_pct"]) in (int, float)
            and 0 <= prior["source_during_iowait_pct"] == monitor["peak_iowait_pct"] <= 100
            and count(prior, "verified", 1) == count(batch, "verified", 1)
            and count(prior, "failed") == count(batch, "failed") == 0
            and prior["elapsed_seconds"] == batch["elapsed_seconds"]
            and earlier["manifest_sha256"] == entry["manifest_sha256"]
            and earlier["receipt_sha256"] == entry["receipt_sha256_before"]
            and count(earlier, "verified", 1) == previous
            and count(earlier, "verified_bytes", 1) + batch_bytes == entry["verified_bytes"],
            "monitoring_scope_mismatch")
    narrative(prior_report, earlier["receipt_sha256"], "未實現全程監測/及時停止", "不列來源保護全驗收")
    return {"source_during_sample": state, "source_during_overlap_epoch": None,
            "source_protection_verified": False, "latest_batch_method": method,
            "latest_batch_source_network_reads": 0, "latest_source_transfer": prior,
            "structured_evidence": structured}


def bounded_source_observations(read_json, read_text, path, report, restore, master_restore):
    # This evidence describes a successful bounded transfer observed periodically.
    # Absence of a stop trigger does not prove timely stop capability.
    state = "FULL_BOUNDED_PERIODIC_WINDOW_OBSERVED_STOP_NOT_EXERCISED"
    method = "PINNED_SINGLE_WORKER_HTTPS_VERIFIED_RESTORE"
    for key in ("structured_evidence", "latest_batch_method", "latest_batch_source_network_reads",
                "latest_batch_elapsed_seconds", "latest_batch_source_monitoring",
                "source_protection_verified", "latest_source_transfer", "previous_local_reuse_evidence"):
        require(type(restore[key]) is type(master_restore[key]) and restore[key] == master_restore[key],
                "checkpoint_mismatch")
    require(restore["source_during_sample"] == state
            and restore["latest_batch_method"] == method
            and restore["latest_batch_source_monitoring"] == "FULL_BATCH_PERIODIC_COVERAGE_NO_ACTUAL_STOP_EVENT"
            and restore["source_protection_verified"] is False, "monitoring_scope_mismatch")
    rid = audio_round(path)
    structured = restore["structured_evidence"]
    prefix = f"evidence/ueo/{rid['date']}-{rid['hour']}{rid['minute']}-"
    require(structured == prefix + "corpus-monitor.json", "invalid_evidence_path")
    e = read_json(structured)
    require(e["schema_version"] == 1
            and e["status"] == "PARTIAL_RESTORE_VERIFIED_BOUNDED_FULL_WINDOW_OBSERVED_STOP_NOT_EXERCISED"
            and e["manifest_sha256"] == restore["manifest_sha256"]
            and version(e["restore_program_sha256"], 64) == "07c96e89be513f0878cd730a89a51df2cb8e825ebe1d872748ec1c3e3ee0a49d"
            and e["receipt_sha256"] == restore["receipt_sha256"]
            and all(count(e,k,1) == count(restore,k,1) for k in
                    ("total","verified","remaining","verified_bytes","completed_batches"))
            and count(e,"total_bytes",1) == count(master_restore,"total_bytes",1)
            and e["production_verified"] is False and e["full_restore_verified"] is False,
            "restore_scope_mismatch")
    batch, monitor, dest = e["batch"], e["monitor"], e["destination"]
    n = count(batch,"verified",1)
    require(n == count(restore,"latest_batch_verified",1) == count(restore,"latest_batch_source_network_reads",1)
            and count(batch,"failed") == 0 and count(batch,"worker_count",1) == 1
            and count(batch,"exit_code") == 0 and count(batch,"timeout_seconds",1) <= 15
            and count(batch,"kill_grace_seconds") <= 2
            and type(batch["elapsed_seconds"]) in (int,float)
            and 0 < batch["elapsed_seconds"] == restore["latest_batch_elapsed_seconds"]
            and count(dest,"new_object_independent_readback_verified",1) == n
            and count(dest,"prior_receipts_retained",1)+n == e["verified"]
            and dest["sqlite_quick_check"] == "ok" and count(dest,"temporary_files") == 0
            and dest["local_lock_free"] is True, "restore_scope_mismatch")
    prev = restore["previous_local_reuse_evidence"]
    require(isinstance(prev,str) and re.fullmatch(
        r"evidence/ueo/[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{4}-local-audio-reuse\.json",prev),
        "invalid_evidence_path")
    old = read_json(prev)
    require(old["method"] == "INDEPENDENT_LOCAL_VERIFIED_HASH_REUSE"
            and old["receipt_sha256_after"] == version(e["receipt_sha256_before"],64)
            and old["receipt_sha256_after"] != e["receipt_sha256"]
            and old["manifest_sha256"] == e["manifest_sha256"]
            and count(old,"verified",1)+n == e["verified"]
            and count(old,"verified_bytes",1)+count(batch,"bytes",1) == e["verified_bytes"]
            and count(old,"completed_batches",1)+1 == e["completed_batches"],
            "receipt_version_mismatch")
    start,end = batch["started_epoch"],batch["completed_epoch"]
    def finite(x):
        return type(x) in (int,float) and -1e15 < x < 1e15
    require(all(finite(x) for x in (start,end,monitor["ready_epoch"],monitor["completed_epoch"]))
            and monitor["ready_epoch"] < start < end < monitor["completed_epoch"]
            and end-start <= batch["timeout_seconds"]+batch["kill_grace_seconds"]
            and start <= batch["receipt_started_epoch"] <= batch["receipt_completed_epoch"] <= end
            and monitor["coverage_kind"] == "PERIODIC_ONE_SECOND_SAMPLES_BEFORE_DURING_AFTER_WRAPPER_WINDOW"
            and monitor["coverage_complete"] is True and monitor["actual_timely_stop_verified"] is False
            and monitor["stop_triggered"] is False and monitor["all_recorded_health_checks_passed"] is True
            and monitor["exit_code"] == 0 and monitor["pressure_stop_threshold_pct"] == 20
            and monitor["overlap_epoch"] == restore["source_during_overlap_epoch"] == [start,end],
            "monitoring_scope_mismatch")
    samples=monitor["samples"]
    require(isinstance(samples,list) and len(samples)>=5, "monitoring_scope_mismatch")
    previous=None
    pre=[]; during=[]
    for a in samples:
        st,et,w=a["start"],a["end"],a["iowait"]
        require(all(finite(x) for x in (st,et,w)) and st<et and 0<=w<20
                and a["health"] is True and a["kind"] in ("pre","during")
                and (previous is None or 0 <= st-previous <= 0.5),
                "monitoring_scope_mismatch")
        previous=et
        if a["kind"]=="pre":
            require(not during and 4.5<=et-st<=6.0, "monitoring_scope_mismatch")
            pre.append(a)
        else:
            require(0.9<=et-st<=1.5, "monitoring_scope_mismatch")
            during.append(a)
    require(len(pre)==2 and len(during)>=3 and [a["iowait"] for a in pre]==monitor["pre_samples"]==restore["source_pre_iowait_pct"]
            and during[0]["start"] <= start and during[-1]["end"] >= end
            and any(a["end"]<=start for a in during) and any(a["start"]>=end for a in during),
            "monitoring_scope_mismatch")
    overlapping=[a for a in during if a["end"]>=start and a["start"]<=end]
    require(bool(overlapping) and max(a["iowait"] for a in overlapping)==monitor["peak_iowait_pct"]==restore["source_during_iowait_pct"]
            and max(a["iowait"] for a in samples)==monitor["whole_window_peak_iowait_pct"],
            "monitoring_scope_mismatch")
    transfer=restore["latest_source_transfer"]
    require(transfer["evidence"]==path and transfer["structured_evidence"]==structured
            and transfer["verified"]==n and transfer["failed"]==0
            and transfer["elapsed_seconds"]==batch["elapsed_seconds"]
            and transfer["source_during_overlap_epoch"]==[start,end]
            and transfer["source_during_iowait_pct"]==monitor["peak_iowait_pct"]
            and transfer["source_monitor_complete"] is True
            and transfer["actual_timely_stop_verified"] is False,
            "monitoring_scope_mismatch")
    narrative(report, e["receipt_sha256"],structured,"no actual stop trigger",
              f"Cumulative {e['verified']}/{e['total']}", f"remaining {e['remaining']}")
    return {"source_during_sample":state,"source_during_overlap_epoch":[start,end],
            "source_protection_verified":False,"actual_timely_stop_verified":False,
            "latest_batch_method":method,"latest_batch_source_network_reads":n,
            "structured_evidence":structured,"latest_source_transfer":transfer}


def audio_restore(read_json, read_text, path, report, _management_revision):
    item, master_restore, ledger, manifest_report = audio_checkpoint(read_json)
    restore = item["audio_restore"]
    record_link(restore, path)
    for key in ("status", "manifest_sha256", "receipt_sha256", "total", "verified", "remaining",
                "verified_bytes", "completed_batches", "latest_batch_verified", "latest_batch_failed"):
        require(type(restore[key]) is type(master_restore[key]) and restore[key] == master_restore[key],
                "checkpoint_mismatch")
    for key in ("source_during_sample", "source_during_overlap_epoch", "source_during_iowait_pct"):
        require((key in restore) == (key in master_restore) and restore.get(key) == master_restore.get(key),
                "monitoring_scope_mismatch")
    for recorded in (restore, master_restore):
        if "source_during_overlap_epoch" in recorded and recorded.get("source_during_sample") not in (
                "NO_SOURCE_TRANSFER_LOCAL_VERIFIED_COPY", "FULL_BOUNDED_PERIODIC_WINDOW_OBSERVED_STOP_NOT_EXERCISED"):
            interval = recorded["source_during_overlap_epoch"]
            require(isinstance(interval, list) and all(type(value) is int for value in interval),
                    "monitoring_scope_mismatch")

    manifest = version(restore["manifest_sha256"], 64)
    receipt = version(restore["receipt_sha256"], 64)
    total = count(restore, "total", 1)
    total_bytes = count(master_restore, "total_bytes", 1)
    verified = count(restore, "verified", 1)
    remaining = count(restore, "remaining", 1)
    verified_bytes = count(restore, "verified_bytes", 1)
    batches = count(restore, "completed_batches", 1)
    failed = restore.get("failed", 0)
    require(verified + remaining == total and verified_bytes <= total_bytes and batches <= verified
            and count(restore, "latest_batch_verified", 1) <= verified
            and count(restore, "latest_batch_failed") == count(master_restore, "failed") == 0
            and type(failed) is int and failed == 0
            and restore["status"] == "PARTIAL_VERIFIED_SINGLE_WORKER_RESUMED"
            and item["status"] == "OPEN_SCOPE_RECONCILIATION", "restore_scope_mismatch")

    require(ledger["status"] == "METADATA_INTEGRITY_VERIFIED_NOT_FULL_OBJECT_RESTORE"
            and all(count(ledger, key) == total for key in ("rows", "unique_asset_keys", "unique_object_keys"))
            and count(ledger, "referenced_bytes") == total_bytes
            and count(ledger, "invalid") == count(ledger, "duplicate_asset_keys") == 0
            and ledger["sqlite_integrity"] == "PASS", "manifest_inventory_mismatch")
    manifest_line = audio_line(read_text(manifest_report), "壓縮清冊[0-9]+ bytes，SHA256 ")
    recorded_manifest = match_once(r"壓縮清冊[0-9]+ bytes，SHA256 ([a-f0-9]{64})(?![0-9A-Za-z])",
                                   manifest_line, "manifest_version_mismatch")
    require(recorded_manifest == manifest, "manifest_version_mismatch")
    narrative(manifest_line, f"{total}唯一asset、{total_bytes} bytes", "清冊存在不等於音檔已還原")

    if restore.get("source_during_sample") == "FULL_BOUNDED_PERIODIC_WINDOW_OBSERVED_STOP_NOT_EXERCISED":
        return manifest, {
            "manifest_entries": total, "verified_objects": verified, "remaining_objects": remaining,
            "verified_bytes": verified_bytes, "completed_batches": batches, "receipt_sha256": receipt,
            **bounded_source_observations(read_json, read_text, path, report, restore, master_restore),
        }

    if restore.get("source_during_sample") == "NO_SOURCE_TRANSFER_LOCAL_VERIFIED_COPY":
        return manifest, {
            "manifest_entries": total, "verified_objects": verified, "remaining_objects": remaining,
            "verified_bytes": verified_bytes, "completed_batches": batches, "receipt_sha256": receipt,
            **local_reuse_observations(read_json, read_text, path, report, restore, master_restore),
        }

    round_id = audio_round(path)
    narrative(report.split("\n", 1)[0], f"# G00｜{round_id['date']}", f"{round_id['hour']}:{round_id['minute']}")
    readback = audio_line(report, r"(?:收據SHA256|receipt SHA256) ")
    recorded_receipt = match_once(r"(?:收據SHA256|receipt SHA256) ([a-f0-9]{64})(?![0-9A-Za-z])",
                                  readback, "receipt_version_mismatch")
    require(recorded_receipt == receipt, "receipt_version_mismatch")
    legacy = "receipt SHA256 " in readback
    if legacy:
        narrative(readback, f"讀回當前{verified}個物件、{verified_bytes} bytes、{batches}個完整批次",
                  f"剩{remaining}/{total}", "逐檔SHA256/長度", "SQLite integrity_check PASS",
                  "不把部分還原冒稱全部復原")
    else:
        # The published rounds use these readback formats with changing values.
        readback_formats = (
            (f"實際持久化 {verified}/{total}、{verified_bytes} bytes，餘{remaining}；{batches}批收據，"
             f"所有{verified}檔案重新讀回 SHA256及長度、0錯誤，SQLite integrity_check=ok",
             "僅公開音檔部分獨立復原，未通過完整私人資產或災難復原"),
            (f"全部當前{verified}個獨立音檔重新讀回、長度及SHA256一致、0錯誤，{verified_bytes} bytes，"
             f"SQLite integrity_check=ok；{batches}批收據、剩{remaining}。",
             "仍未驗全部公開音檔、適用私人資產或完整災難復原"),
            (f"全部當前{verified}個獨立音檔實際重新讀回，SHA256及長度一致、零錯誤，{verified_bytes} bytes，"
             f"SQLite integrity_check=ok，{batches}批收據，剩{remaining}/{total}。",
             "完整公開音檔、適用私人資產及獨立災難復原仍未驗"),
        )
        require(any(observation in readback and limit in readback for observation, limit in readback_formats),
                "narrative_mismatch")
    return manifest, {
        "manifest_entries": total, "verified_objects": verified, "remaining_objects": remaining,
        "verified_bytes": verified_bytes, "completed_batches": batches, "receipt_sha256": receipt,
        **audio_monitoring(report, restore, legacy),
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
    ("g00-audio-restore", None, "manifest_sha256", "partial_restore", audio_restore, (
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
        path = None if name is None else f"evidence/ueo/2026-12-02-{name}"
        row = {
            "gate": gate, "evidence_path": path, "version": None, "version_kind": kind,
            "scope": scope, "observations": {}, "manual_review": list(manual_review),
            "status": "MISSING_PUBLIC_EVIDENCE",
        }
        try:
            if name is None:
                current, *_ = audio_checkpoint(read_json)
                path = current["audio_restore"]["evidence"]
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
