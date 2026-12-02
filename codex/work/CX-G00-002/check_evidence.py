"""Check CX-G00-002 evidence coverage without changing the repository."""

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

# The command also stays read-only when invoked without Python's -B flag.
sys.dont_write_bytecode = True
from evidence_catalog import collect_evidence


PACKAGE = "CX-G00-002"
WORK_PREFIX = f"codex/work/{PACKAGE}/"
RECEIPT_PATH = f"codex/results/{PACKAGE}.json"
ORIGINAL_TASKS = (
    ("AQM-V1.0", "AQM01"),
    ("INF-V2", "INF-R111"),
)
TASK_EVIDENCE = {
    "AQM01": {
        "evidence/ueo/2026-12-02-1522.md",
        "control/G00-BUILD-AND-DEPENDENCY-BASELINE.json",
    },
    "INF-R111": {
        "evidence/ueo/2026-12-02-1203.md",
        "evidence/ueo/2026-12-02-1315.md",
    },
}
CLAIM_FIELDS = {"gate", "evidence_path", "version", "scope"}
COMMIT_PATTERN = re.compile(r"[0-9a-f]{40}")
MANAGEMENT_MAIN = "refs/remotes/origin/main"


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_json_constant(_value):
    raise ValueError("invalid JSON constant")


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_keys,
                      parse_constant=reject_json_constant)


class Repository:
    def __init__(self, root, ref):
        self.root = root.resolve()
        if Path(os.fsdecode(self.git("rev-parse", "--show-toplevel").rstrip(b"\n"))) != self.root:
            raise ValueError("root must be the Git checkout's top-level directory")
        main = self.commit(MANAGEMENT_MAIN)
        self.baseline = main if ref in ("origin/main", MANAGEMENT_MAIN) else self.commit(ref)
        self.head = self.commit("HEAD")
        if not all(self.is_ancestor(self.baseline, tip) for tip in (main, self.head)):
            raise ValueError("the trusted baseline must be an ancestor of origin/main and HEAD")

    def git(self, *args, check=True):
        result = subprocess.run(
            ["git", "--no-replace-objects", "--no-optional-locks", "-C", str(self.root), *args],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=check,
        )
        return result.stdout if check else result

    def commit(self, ref):
        return self.git("rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").decode("ascii").strip()

    def is_ancestor(self, revision, tip):
        if not isinstance(revision, str) or not COMMIT_PATTERN.fullmatch(revision):
            return False
        return self.git("merge-base", "--is-ancestor", revision, tip, check=False).returncode == 0

    def has_management_revision(self, revision):
        return self.is_ancestor(revision, self.baseline)

    def read_text(self, path):
        name = PurePosixPath(path)
        if name.is_absolute() or ".." in name.parts or str(name) != path:
            raise ValueError("expected a repository-relative source path")
        result = self.git("cat-file", "blob", f"{self.baseline}:{path}", check=False)
        if result.returncode != 0:
            raise FileNotFoundError(path)
        return result.stdout.decode("utf-8")

    def read_json(self, path):
        return parse_json(self.read_text(path))

    def protected_changes(self):
        diff = ("diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--name-only", "-z")
        changes = (
            self.git(*diff, self.baseline, self.head, "--"),
            self.git(*diff, "--cached", self.baseline, "--"),
            self.git(*diff, "--"),
            self.git("ls-files", "--others", "--exclude-standard", "-z", "--"),
        )
        return sorted({
            os.fsdecode(path)
            for output in changes
            for path in output.split(b"\0")
            if path and path != RECEIPT_PATH.encode() and not path.startswith(WORK_PREFIX.encode())
        })


def original_tasks(repository, projects, master):
    queue = repository.read_json("codex/QUEUE.json")
    item, = (item for item in queue["items"] if item["id"] == PACKAGE)
    task_keys = [(task["project"], task["task_id"]) for task in item["original_tasks"]]
    if task_keys != list(ORIGINAL_TASKS):
        raise ValueError("queue original tasks do not match the package")
    binding = queue["source_bindings"]["management"]
    if not (
        queue["active_scope"] == master["scheduling"]["active_scope"] == "G00_ONLY"
        and item["status"] == "READY_MANUAL" and item["hold_reason"] is None
        and item["stage"] == "G00" and item["lane"] == "E" and item["source"] == "management"
        and binding["state"] == "BOUND_MANAGEMENT_ONLY"
        and item["allowed_write_prefix"] == WORK_PREFIX and item["result_path"] == RECEIPT_PATH
        and item["production_authority"] is False
    ):
        raise ValueError("queue package scope differs from the reviewed contract")

    results = []
    for project_id, task_id in task_keys:
        project = projects[project_id]
        document = repository.read_json(project["tasks"])
        task, = (row for row in document["tasks"] if row["id"] == task_id)
        if document["project_id"] != project_id:
            raise ValueError(f"inconsistent task identity for {task_id}")
        source_paths = [project["plan"], project["acceptance"], project["tasks"]]
        for path in source_paths[:2]:
            if not any(task_id in line and task["description"] in line
                       for line in repository.read_text(path).splitlines()):
                raise ValueError(f"{task_id} requirement differs from its original {path}")
        if not TASK_EVIDENCE[task_id].issubset(task["evidence"]):
            raise ValueError(f"original evidence links changed for {task_id}")
        results.append({
            "project": project_id,
            "task_id": task_id,
            "project_version": project["version"],
            "requirement": task["description"],
            "acceptance": task["acceptance"],
            "baseline_task_status": task["status"],
            "source_paths": source_paths,
            "baseline_evidence_paths": task["evidence"],
        })
    return results


def completion_counts(projects, master):
    def count(value):
        if type(value) is not int or value < 0:
            raise ValueError("completion counters must be nonnegative integers")
        return value

    fields = {
        "active_tasks": "tasks_total",
        "cancelled_tasks": "cancelled_tasks_total",
        "original_acceptance_count": "acceptance_total",
        "registered_implementation_passed": "implementation_passed",
        "registered_production_passed": "production_passed",
        "registered_acceptance_verified": "acceptance_verified",
    }
    totals = {"project_count": len(projects)}
    for master_field, registry_field in fields.items():
        totals[master_field] = sum(
            count(project.get(registry_field, 0) if registry_field == "cancelled_tasks_total"
                  else project[registry_field])
            for project in projects.values()
        )
    totals["task_records"] = totals["active_tasks"] + totals["cancelled_tasks"]

    for project in projects.values():
        if not (project["production_passed"] <= project["implementation_passed"] <= project["tasks_total"]
                and project["acceptance_verified"] <= project["acceptance_total"]):
            raise ValueError(f"out-of-range registry completion for {project['id']}")
    audit = master["snapshot_audit"]
    if any(count(audit[key]) != value for key, value in totals.items()):
        raise ValueError("trusted registry totals differ from the master snapshot")
    return totals


def check_claims(path, gates):
    try:
        claims = parse_json(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return [{"code": "INVALID_CLAIMS", "reason": "expected a readable JSON array"}]
    if not isinstance(claims, list):
        return [{"code": "INVALID_CLAIMS", "reason": "expected a JSON array"}]

    by_gate = {row["gate"]: row for row in gates}
    issues = []
    seen = set()
    for index, claim in enumerate(claims, start=1):
        if (not isinstance(claim, dict) or claim.keys() != CLAIM_FIELDS
                or any(not isinstance(value, str) or not value.strip() for value in claim.values())):
            issues.append({"code": "INVALID_CLAIMS", "claim": index})
            continue
        gate = claim["gate"]
        expected = by_gate.get(gate)
        if expected is None or gate in seen:
            issues.append({"code": "INVALID_CLAIMS", "claim": index})
            continue
        seen.add(gate)
        if (claim["evidence_path"] != expected["evidence_path"]
                or expected["status"] != "SCOPED_PUBLIC_EVIDENCE"):
            issues.append({"code": "EVIDENCE_MISSING", "gate": gate, "claim": index})
            continue
        if claim["version"] != expected["version"]:
            issues.append({"code": "VERSION_MISMATCH", "gate": gate, "claim": index})
        if claim["scope"] != expected["scope"]:
            issues.append({"code": "SCOPE_UNSUPPORTED", "gate": gate, "claim": index})
    return issues


def audit(root, baseline_ref, claims_path):
    report = {
        "schema_version": 1,
        "package_id": PACKAGE,
        "automatic_acceptance": False,
        "production_verified": False,
        "issues": [],
        "gates": [],
    }
    try:
        repository = Repository(root, baseline_ref)
    except (OSError, ValueError, subprocess.CalledProcessError):
        report["issues"].append({
            "code": "BASELINE_UNAVAILABLE",
            "reason": "Use a trusted local management checkout and a baseline on origin/main and HEAD.",
        })
        return report

    report.update(baseline_revision=repository.baseline, candidate_revision=repository.head)
    try:
        changed_paths = repository.protected_changes()
    except subprocess.CalledProcessError:
        report["issues"].append({"code": "PROTECTED_SCOPE_UNREADABLE"})
    else:
        if changed_paths:
            report["issues"].append({"code": "PROTECTED_SOURCE_CHANGED", "paths": changed_paths})
    try:
        registry = repository.read_json("registry.json")
        projects = {row["id"]: row for row in registry["projects"]}
        if len(projects) != len(registry["projects"]):
            raise ValueError("duplicate project ID in trusted registry")
        master = repository.read_json("control/master.json")
        report["registered_counts"] = completion_counts(projects, master)
        report["original_tasks"] = original_tasks(repository, projects, master)
    except (OSError, ValueError, TypeError, KeyError) as error:
        report["issues"].append({"code": "ORIGINAL_SOURCE_INVALID", "reason": str(error)})

    gates = collect_evidence(repository.read_json, repository.read_text,
                             repository.has_management_revision)
    report["gates"] = gates
    for row in gates:
        if row["status"] == "MISSING_PUBLIC_EVIDENCE":
            report["issues"].append({"code": "EVIDENCE_MISSING", "gate": row["gate"]})
    if claims_path is not None:
        report["issues"].extend(check_claims(claims_path, gates))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."),
                        help="management repository root")
    parser.add_argument("--baseline-ref", default="origin/main",
                        help="trusted local main ref or pinned management SHA")
    parser.add_argument("--claims", type=Path, help="optional JSON array of evidence claims")
    args = parser.parse_args()
    report = audit(args.root, args.baseline_ref, args.claims)
    report["status"] = "CHECK_FAILED" if report["issues"] else "REVIEW_REQUIRED"
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
