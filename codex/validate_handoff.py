"""Read-only structural validation of the Codex Cloud handoff.
This is not a dispatcher, lease service, security audit, or acceptance decision.
"""
import argparse
import json
from pathlib import Path
import re
import sys

PACKAGE = re.compile(r"^CX-G0[0-7]-[0-9]{3}$")
STATUSES = {"READY_MANUAL", "WAIT_SOURCE", "HOLD_STAGE"}


def read(root, path):
    root = root.resolve()
    target = (root / path).resolve(strict=True)
    if not target.is_relative_to(root) or not target.is_file():
        raise ValueError(f"Invalid source path: {path}")
    return json.loads(target.read_text(encoding="utf-8"))


def validate(root):
    root = Path(root)
    errors = []
    queue = read(root, "codex/QUEUE.json")
    assignments = read(root, "codex/ASSIGNMENTS.json")
    registry = read(root, "registry.json")
    master = read(root, "control/master.json")
    lanes = read(root, "control/G00-MULTILANE-DISPATCH.json")
    active = master["scheduling"].get("active_scope")
    agents = {a["id"]: a for a in assignments["agents"]}
    lane_ids = {a["id"] for a in lanes["lanes"]}
    projects = {p["id"]: p for p in registry["projects"]}
    tasks = {}
    for project, entry in projects.items():
        records = read(root, entry["tasks"])["tasks"]
        ids = [t["id"] for t in records]
        if len(set(ids)) != len(ids):
            errors.append(f"{project}: duplicate original task ID")
        tasks[project] = {t["id"]: t for t in records}
    items = queue["items"]
    ids = [i["id"] for i in items]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate handoff package ID")
    for name in ("branch_preference", "allowed_write_prefix", "result_path"):
        values = [i[name] for i in items]
        if len(values) != len(set(values)):
            errors.append(f"Duplicate package {name}")
    if queue["active_scope"] != active:
        errors.append("Queue scope disagrees with current master")
    for i in items:
        key = i["id"]
        def check(condition, message):
            if not condition:
                errors.append(f"{key}: {message}")
        check(bool(PACKAGE.fullmatch(key)), "invalid package ID")
        check(i["stage"] == key.split("-")[1], "stage mismatch")
        check(i["agent"] in agents, "unknown role")
        check(i["lane"] in lane_ids, "unknown lane")
        check(i["lane"] in agents.get(i["agent"], {}).get("lanes", []), "role/lane mismatch")
        check(i["status"] in STATUSES, "unknown status")
        check(i["production_authority"] is False, "unexpected production authority")
        check(i["allowed_write_prefix"] == f"codex/work/{key}/", "invalid write prefix")
        check(i["result_path"] == f"codex/results/{key}.json", "invalid result path")
        check(i["branch_preference"] == f"codex/{key.lower()}", "invalid branch preference")
        check(bool(i["original_tasks"] and i["acceptance"] and i["objective"]), "missing task mapping or requirements")
        refs = [(t["project"], t["task_id"]) for t in i["original_tasks"]]
        check(len(refs) == len(set(refs)), "duplicate task reference")
        for p, task_id in refs:
            check(task_id in tasks.get(p, {}), f"unknown original task {p}/{task_id}")
            if task_id in tasks.get(p, {}):
                check(tasks[p][task_id].get("status") not in {"CANCELLED", "CANCELED"}, f"cancelled task {p}/{task_id}")
        check(all(r in ids and r != key for r in i["requires"]), "invalid handoff dependency")
        binding = queue["source_bindings"].get(i["source"], {})
        check(bool(binding), "unknown source binding")
        if i["status"] == "READY_MANUAL":
            check(i["stage"] == "G00" and active == "G00_ONLY", "stage is not admitted")
            check(i["source"] == "management" and binding.get("state") == "BOUND_MANAGEMENT_ONLY", "source is not bound")
            check(i.get("hold_reason") is None, "ready package has unresolved hold")
        else:
            check(bool(i.get("hold_reason")), "held package missing reason")
    graph = {i["id"]: i["requires"] for i in items}
    visiting, visited = set(), set()
    def visit(key):
        if key in visiting:
            errors.append(f"Handoff dependency cycle at {key}")
            return
        if key in visited or key not in graph:
            return
        visiting.add(key)
        for dep in graph[key]:
            visit(dep)
        visiting.remove(key)
        visited.add(key)
    for key in graph:
        visit(key)
    return {
        "status": "STRUCTURE_VALID" if not errors else "INVALID",
        "projects": len(projects),
        "registered_tasks": sum(p["tasks_total"] for p in projects.values()),
        "packages": len(items),
        "manual_candidates": sum(i["status"] == "READY_MANUAL" for i in items),
        "errors": errors,
        "dispatch_performed": False,
        "production_verified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    try:
        result = validate(args.root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "INVALID", "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
