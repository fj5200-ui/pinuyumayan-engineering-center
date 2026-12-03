"""Report read-only UEO readiness from a public management repository snapshot."""

import argparse
from collections import defaultdict, deque
import json
from pathlib import Path
import sys

# Keep direct CLI runs read-only, including imports from this directory.
if __name__ == "__main__":
    sys.dont_write_bytecode = True

from task_graph import load_graph, read_json


PACKAGE = "CX-G00-001"
QUEUE = "codex/QUEUE.json"
ASSIGNMENTS = "codex/ASSIGNMENTS.json"
MULTILANE = "control/G00-MULTILANE-DISPATCH.json"
DISPOSITION = "control/G00-ISSUE-DISPOSITION.json"
CVE = "control/CVE-GATE-SCOPE.json"
MODES = {"read_only", "exclusive"}
PRODUCTION_STATES = {"PRODUCTION_VERIFIED", "PRODUCTION_PASS"}
COMPLETION_STATES = {"PASS", "VERIFIED", "IMPLEMENTATION_VERIFIED", "IMPLEMENTATION_PASS"} | PRODUCTION_STATES


def reason(code, **details):
    return {"code": code, **details}


def ref(key):
    return {"project_id": key[0], "task_id": key[1]}


def original_key(record):
    return record["project"], record["task_id"]


def unique_records(rows, name):
    indexed = {}
    for row in rows:
        key = row["id"]
        if key in indexed:
            raise ValueError(f"Duplicate {name} ID: {key}")
        indexed[key] = row
    return indexed


def set_of_names(values):
    if not isinstance(values, list) or any(not isinstance(value, str) or not value for value in values):
        raise ValueError("Expected a list of nonempty names")
    return set(values)


def read_resource_snapshot(snapshot, lanes):
    if snapshot is None:
        return None, "read_only"
    if not isinstance(snapshot, dict) or set(snapshot) - {"active_jobs", "candidate_mode"}:
        raise ValueError("Expected active_jobs and optional candidate_mode in resource snapshot")
    mode = snapshot.get("candidate_mode", "read_only")
    if mode not in MODES or not isinstance(snapshot.get("active_jobs"), list):
        raise ValueError("Invalid active_jobs or candidate_mode in resource snapshot")

    known_hosts = {host for lane in lanes.values() for host in lane["hosts"]}
    jobs = []
    for entry in snapshot["active_jobs"]:
        if not isinstance(entry, dict) or entry.keys() != {"lane", "hosts", "resources", "mode"}:
            raise ValueError("Each active job requires lane, hosts, resources and mode")
        lane = entry["lane"]
        if lane not in lanes or entry["mode"] not in MODES:
            raise ValueError("Unknown active job lane or mode")
        hosts = set_of_names(entry["hosts"])
        if not hosts <= known_hosts or (entry["mode"] == "exclusive" and not hosts):
            raise ValueError("An exclusive job requires a known target host")
        resources = set_of_names(entry["resources"]) | {lanes[lane]["scope_lock"]}
        jobs.append((lane, hosts, resources, entry["mode"]))
    return jobs, mode


def resource_blockers(lane, jobs, mode, coordinator):
    if jobs is None:
        return []
    maximum_jobs = coordinator["max_concurrent_lane_jobs_initial"]
    maximum_host_jobs = coordinator["max_active_workloads_per_target_host_initial"]
    blockers = []
    if len(jobs) >= maximum_jobs:
        blockers.append(reason("LANE_CAPACITY_REACHED", active_jobs=len(jobs), limit=maximum_jobs))
    resources = {lane["scope_lock"], *lane["resources"]}
    exclusive_hosts = defaultdict(int)
    for job_lane, hosts, claimed_resources, job_mode in jobs:
        if job_lane == lane["id"]:
            blockers.append(reason("LANE_CONFLICT", lane=job_lane))
        overlap = resources & claimed_resources
        if overlap:
            blockers.append(reason("RESOURCE_CONFLICT", lane=job_lane, resources=sorted(overlap)))
        if job_mode == "exclusive":
            for host in hosts:
                exclusive_hosts[host] += 1
    if mode == "exclusive":
        conflicts = sorted(host for host in lane["hosts"] if exclusive_hosts[host] >= maximum_host_jobs)
        if conflicts:
            blockers.append(reason("HOST_CONFLICT", hosts=conflicts, limit=maximum_host_jobs))
    return blockers


def implementation_recorded(task):
    return (task.get("implementation_verified") is True
            and task.get("status") in COMPLETION_STATES
            and bool(task.get("evidence") or task.get("test_evidence")))


def dependency_satisfied(graph, edge):
    if edge.kind == "milestone":
        target = graph.milestones.get(edge.target, {})
        return target.get("status") == "VERIFIED" and bool(target.get("evidence"))
    target = graph.tasks.get(edge.target, {})
    if edge.kind == "production_verification":
        return (target.get("production_verified") is True
                and target.get("status") in COMPLETION_STATES
                and bool(target.get("production_evidence")
                         or (target.get("status") in PRODUCTION_STATES and target.get("evidence"))))
    if edge.kind == "task_completion":
        return implementation_recorded(target)
    if edge.kind == "contract_readiness":
        return target.get("contract_verified") is True and bool(target.get("contract_evidence"))
    return False


def integrity_blockers(graph):
    blockers = defaultdict(list)
    by_project = defaultdict(list)
    global_issues = []
    for issue in graph.issues:
        if issue.get("severity") in {"info", "warning"}:
            continue
        task = issue.get("task")
        if task:
            blockers[tuple(task)].append(issue)
        elif issue.get("project"):
            by_project[issue["project"]].append(issue)
        else:
            global_issues.append(issue)
    for key in (*graph.tasks, *graph.milestones):
        blockers[key].extend(by_project[key[0]] + global_issues)

    dependents = defaultdict(set)
    for key, edges in graph.edges.items():
        for edge in edges:
            if edge.kind != "coordination":
                dependents[edge.target].add(key)
    pending = deque(key for key, issues in blockers.items() if issues)
    reached = set(pending)
    while pending:
        broken = pending.popleft()
        for dependent in sorted(dependents[broken]):
            if dependent not in reached:
                blockers[dependent].append(reason("INVALID_PREREQUISITE_GRAPH", target=ref(broken)))
                reached.add(dependent)
                pending.append(dependent)
    return blockers


def dependency_record(edge):
    return {"target": ref(edge.target), "kind": edge.kind, "sources": edge.sources}


def dependency_blockers(graph):
    blockers_by_task = integrity_blockers(graph)
    dependents = defaultdict(list)
    for key in (*graph.tasks, *graph.milestones):
        blockers = blockers_by_task[key]
        if key in graph.cancelled:
            blockers.append(reason("CANCELLED_TASK"))
        for edge in graph.edges.get(key, []):
            if edge.kind == "coordination":
                continue
            if edge.target in graph.cancelled:
                blockers.append(reason("CANCELLED_PREREQUISITE", **dependency_record(edge)))
            elif edge.target not in graph.tasks and edge.target not in graph.milestones:
                blockers.append(reason("UNKNOWN_PREREQUISITE", **dependency_record(edge)))
            elif not dependency_satisfied(graph, edge):
                blockers.append(reason("DEPENDENCY_UNMET", **dependency_record(edge)))
            elif edge.kind != "contract_readiness":
                dependents[edge.target].append((key, edge))

    # A final result or milestone with unresolved prerequisites does not satisfy downstream work.
    pending = deque(key for key, blockers in blockers_by_task.items() if blockers)
    while pending:
        target = pending.popleft()
        for key, edge in dependents[target]:
            if not blockers_by_task[key]:
                blockers_by_task[key].append(reason("PREREQUISITE_DEPENDENCIES_UNMET", **dependency_record(edge)))
                pending.append(key)
    return blockers_by_task


def task_assessments(graph):
    blockers_by_task = dependency_blockers(graph)
    result = {}
    for key, record in graph.tasks.items():
        blockers = blockers_by_task[key]
        result[key] = {
            **ref(key),
            "source": graph.sources[key],
            "original": record,
            "dependencies": [dependency_record(edge) for edge in graph.edges.get(key, [])],
            "dependency_ready": not blockers,
            "dependency_blockers": blockers,
            "authorized_to_dispatch": False,
        }
    return result


def handoff_blockers(item, queue, scope, graph, lanes, agents, packages):
    blockers = []
    if item["id"] != PACKAGE:
        blockers.append(reason("PACKAGE_NOT_SELECTED"))
    if scope != "G00_ONLY" or item["stage"] != "G00" or not item["id"].startswith("CX-G00-"):
        blockers.append(reason("STAGE_NOT_ALLOWED", stage=item["stage"], active_scope=scope))
    if item["status"] != "READY_MANUAL" or item.get("hold_reason"):
        blockers.append(reason("PACKAGE_ON_HOLD", status=item["status"], detail=item.get("hold_reason")))
    if item["production_authority"] is not False:
        blockers.append(reason("PRODUCTION_OUTSIDE_PACKAGE"))
    binding = queue["source_bindings"].get(item["source"], {})
    if (item["source"] != "management" or binding.get("state") != "BOUND_MANAGEMENT_ONLY"
            or binding.get("repository") != graph.registry["repository"]
            or binding.get("visibility") != "public" or graph.registry["visibility"] != "public"):
        blockers.append(reason("SOURCE_NOT_BOUND", source=item["source"], state=binding.get("state")))
    if item["lane"] not in lanes or item["lane"] not in agents.get(item["agent"], {}).get("lanes", []):
        blockers.append(reason("LANE_OR_ROLE_INVALID", lane=item["lane"], agent=item["agent"]))
    for required in item["requires"]:
        code = "PACKAGE_PREREQUISITE_UNVERIFIED" if required in packages else "UNKNOWN_PACKAGE_PREREQUISITE"
        blockers.append(reason(code, package_id=required))
    return blockers


def assess(root, resource_snapshot=None):
    root = Path(root).resolve(strict=True)
    graph = load_graph(root)
    queue = read_json(root, QUEUE)
    assignments = read_json(root, ASSIGNMENTS)
    policy = read_json(root, MULTILANE)
    disposition = read_json(root, DISPOSITION)
    cve = read_json(root, CVE)
    scope = graph.master["scheduling"]["active_scope"]
    if queue["active_scope"] != scope or not policy["scope"].startswith(scope + "_"):
        raise ValueError("Handoff queue, master and multi-lane scopes disagree")
    registry_scope = graph.registry["execution_policy"]["current_scope"]
    if scope == "G00_ONLY" and not registry_scope.startswith("G00_PREFLIGHT_ONLY_"):
        raise ValueError("Registry execution scope disagrees with the G00-only master")
    lanes = unique_records(policy["lanes"], "lane")
    coordinator = policy["coordinator"]
    if coordinator["instances"] != 1:
        raise ValueError("Multi-lane policy must have exactly one coordinator")
    for field in ("max_concurrent_lane_jobs_initial", "max_active_workloads_per_target_host_initial"):
        if type(coordinator[field]) is not int or coordinator[field] < 1:
            raise ValueError(f"Invalid multi-lane limit: {field}")
    agents = unique_records(assignments["agents"], "agent")
    packages = unique_records(queue["items"], "package")
    if PACKAGE not in packages:
        raise ValueError(f"Missing selected package {PACKAGE}")
    jobs, mode = read_resource_snapshot(resource_snapshot, lanes)
    task_results = task_assessments(graph)
    candidate_assessments = []
    by_task = defaultdict(list)
    for item in packages.values():
        refs = [original_key(record) for record in item["original_tasks"]]
        if not refs or len(refs) != len(set(refs)):
            raise ValueError(f"Missing or duplicate original task mapping in {item['id']}")
        common = handoff_blockers(item, queue, scope, graph, lanes, agents, packages)
        lane = lanes.get(item["lane"])
        if lane is not None:
            common.extend(resource_blockers(lane, jobs, mode, coordinator))
        for key in refs:
            blockers = list(common)
            task = task_results.get(key)
            if task is None:
                blockers.append(reason("UNKNOWN_ORIGINAL_TASK"))
            else:
                blockers.extend(task["dependency_blockers"])
                record = task["original"]
                # Numeric phases and project milestone groups are not UEO stage IDs.
                if record.get("stage", "G00") != "G00":
                    blockers.append(reason("STAGE_NOT_ALLOWED", stage=record["stage"], active_scope=scope))
                if implementation_recorded(record):
                    blockers.append(reason("TASK_ALREADY_VERIFIED"))
                elif record.get("implementation_verified") is True:
                    blockers.append(reason("ORIGINAL_VERIFICATION_INCONSISTENT"))
                if record.get("blockers"):
                    blockers.append(reason("ORIGINAL_TASK_BLOCKED", details=record["blockers"]))
                if record.get("status") in {"BLOCKED", "ON_HOLD"}:
                    blockers.append(reason("ORIGINAL_TASK_ON_HOLD", status=record["status"]))
            assessment = {
                **ref(key),
                "package_id": item["id"],
                "stage": item["stage"],
                "lane": item["lane"],
                "status": "BLOCKED" if blockers else "CANDIDATE",
                "blockers": blockers,
                "authorized_to_dispatch": False,
            }
            candidate_assessments.append(assessment)
            by_task[key].append(assessment)

    for key, task in task_results.items():
        # References from other packages describe scope only.
        assessment = next((item for item in by_task[key] if item["package_id"] == PACKAGE), None)
        if assessment is not None:
            task["status"] = assessment["status"]
            task["blockers"] = assessment["blockers"]
        else:
            task["status"] = "CANCELLED" if key in graph.cancelled else "OUT_OF_SCOPE"
            task["blockers"] = task["dependency_blockers"] + [reason("OUTSIDE_HANDOFF_SCOPE")]
            for other in by_task[key]:
                task["blockers"].extend(blocker for blocker in other["blockers"]
                                        if blocker["code"] == "STAGE_NOT_ALLOWED")

    return {
        "package_id": PACKAGE,
        "active_scope": scope,
        "authorization_basis": "UEO_ACTUAL_AUTHORIZATION_AND_LOCKS_REQUIRED",
        "resource_snapshot": {"status": "UNOBSERVED" if jobs is None else "SUPPLIED_FOR_ANALYSIS",
                              "candidate_mode": mode, "live_locks_verified": False},
        "summary": {
            "projects": len(graph.projects),
            "task_records": len(graph.tasks),
            "active_tasks": len(graph.tasks) - len(graph.cancelled),
            "cancelled_tasks": len(graph.cancelled),
            "original_acceptance_count": sum(entry["acceptance_total"] for entry in graph.registry["projects"]),
            "dependency_ready": sum(task["dependency_ready"] for task in task_results.values()),
            "candidates": sum(item["status"] == "CANDIDATE" for item in candidate_assessments),
        },
        "projects": [{"project_id": key, **value} for key, value in graph.projects.items()],
        "tasks": list(task_results.values()),
        "milestones": [{**ref(key), "source": graph.sources[key], "original": record,
                        "dependencies": [dependency_record(edge) for edge in graph.edges.get(key, [])]}
                       for key, record in graph.milestones.items()],
        "coordination": graph.coordination,
        "candidate_assessments": candidate_assessments,
        "issues": graph.issues,
        "policy": {
            "source": MULTILANE,
            "registry_scope": registry_scope,
            "coordinator": coordinator,
            "master_gates": graph.master["gates"],
            "lanes": list(lanes.values()),
            "conflicts": policy["conflicts"],
            "issue_disposition": {"source": DISPOSITION, "open": [
                {"id": item["id"], "status": item["status"]} for item in disposition["open"]]},
            "cve_gate_scope": {"source": CVE, "status": cve["status"], "stage_gates": cve["stage_gates"]},
        },
        "authorized_to_dispatch": False,
        "dispatch_performed": False,
        "production_verified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--resource-snapshot", type=Path, help="Optional offline active job JSON")
    args = parser.parse_args()
    try:
        snapshot = None
        if args.resource_snapshot:
            snapshot = json.loads(args.resource_snapshot.read_text(encoding="utf-8"))
            if snapshot is None:
                raise ValueError("A resource snapshot must be an object")
        report = assess(args.root, snapshot)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "INVALID", "error": str(exc),
                          "authorized_to_dispatch": False, "dispatch_performed": False,
                          "production_verified": False},
                         ensure_ascii=False))
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(any(issue.get("severity") not in {"info", "warning"} for issue in report["issues"])
               or any(reason["code"] == "UNKNOWN_ORIGINAL_TASK"
                      for item in report["candidate_assessments"] for reason in item["blockers"]))


if __name__ == "__main__":
    sys.exit(main())
