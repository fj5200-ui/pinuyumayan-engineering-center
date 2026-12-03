"""Validate the G00 candidate's references and responsibility mapping locally."""

import argparse
import json
from pathlib import Path
import re
import sys


PACKAGE = "CX-G00-003"
DEPENDENCY_KINDS = {
    "contract_readiness",
    "task_completion",
    "production_verification",
    "coordination",
}
CANCELLED = {"CANCELLED", "CANCELED"}
BASELINE_INTERFACES = {
    "BAPI01": "legacy-backend-route-and-service-inventory",
    "DBM01": "legacy-database-inventory",
}
LIVE_BASELINE = "control/G00-LIVE-BASELINE.json"


class ValidationError(ValueError):
    """A source or mapping failed a structural check."""


def require(condition, message):
    if not condition:
        raise ValidationError(message)


def read_json(path):
    def object_from_pairs(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"{path.name}: duplicate JSON key {key}")
            result[key] = value
        return result

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=object_from_pairs)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValidationError(f"{path.name}: {exc}") from exc


def record(value, fields, label):
    require(isinstance(value, dict) and value.keys() == set(fields.split()),
            f"{label}: expected fields {fields}")


def nonempty_list(value, label):
    require(isinstance(value, list) and value, f"{label}: expected a nonempty list")
    return value


def strings(value, label):
    items = nonempty_list(value, label)
    require(all(isinstance(item, str) and item.strip() for item in items),
            f"{label}: expected nonempty text")
    require(len(set(items)) == len(items), f"{label}: duplicate entry")
    return items


class Sources:
    def __init__(self, root):
        self.root = root.resolve()
        registry = self.read("registry.json")
        self.projects = {project["id"]: project for project in registry["projects"]}
        self.tasks = {}

    def path(self, value, label):
        require(isinstance(value, str) and value.strip(), f"{label}: missing source path")
        relative = Path(value)
        require(not relative.is_absolute() and relative.as_posix() == value
                and not any(part == ".." or part.startswith(".") for part in relative.parts),
                f"{label}: invalid repository-relative source path {value!r}")
        path = (self.root / relative).resolve()
        require(path.is_relative_to(self.root) and path.is_file(),
                f"{label}: unknown or invalid source path {value!r}")
        return path

    def read(self, path):
        return read_json(self.path(path, "source"))

    def participant(self, value, label, *, task_required=False):
        record(value, "project task_id", label)
        project, task_id = value["project"], value["task_id"]
        require(isinstance(project, str) and project in self.projects,
                f"{label}: unknown project {project!r}")
        if task_id is not None or task_required:
            require(isinstance(task_id, str) and task_id in self.project_tasks(project),
                    f"{label}: unknown task {project}/{task_id}")
            require(self.tasks[project][task_id].get("status") not in CANCELLED,
                    f"{label}: cancelled task {project}/{task_id}")
        return project, task_id

    def project_tasks(self, project):
        if project not in self.tasks:
            source = self.read(self.projects[project]["tasks"])
            tasks = {task["id"]: task for task in source["tasks"]}
            require(len(tasks) == len(source["tasks"]), f"{project}: duplicate source task ID")
            self.tasks[project] = tasks
        return self.tasks[project]


def check_responsibilities(rows, label, sources, interfaces, claims, original):
    completions = set()
    for row in nonempty_list(rows, f"{label} responsibilities"):
        record(row, "interface description provider consumers dependency_kind evidence pending", label)
        interface = row["interface"]
        require(isinstance(interface, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", interface),
                f"{label}: invalid interface {interface!r}")
        context = f"{label}/{interface}"
        require(interface not in interfaces,
                f"{context}: duplicate responsibility for interface {interface}")
        interfaces.add(interface)
        strings([row["description"]], f"{context} description")
        kind = row["dependency_kind"]
        require(isinstance(kind, str) and kind in DEPENDENCY_KINDS,
                f"{context}: invalid dependency kind {kind!r}")
        provider = sources.participant(row["provider"], f"{context} provider")
        consumers = [sources.participant(consumer, f"{context} consumer")
                     for consumer in nonempty_list(row["consumers"], f"{context} consumers")]
        require(len(set(consumers)) == len(consumers), f"{context}: duplicate consumer")
        require(provider not in consumers, f"{context}: interface cannot consume itself")
        claim = row["description"].strip(), frozenset(consumers)
        require(claim not in claims, f"{context}: duplicate responsibility under a different interface")
        claims.add(claim)
        if kind == "task_completion":
            require(consumers == [original], f"{context}: task completion must target its original task")
            require(provider not in completions, f"{context}: duplicate task completion dependency")
            completions.add(provider)
        evidence_paths = []
        for evidence in nonempty_list(row["evidence"], f"{context} evidence"):
            record(evidence, "path scope", f"{context} evidence")
            evidence_paths.append(sources.path(evidence["path"], f"{context} evidence"))
            strings([evidence["scope"]], f"{context} evidence scope")
        require(len(set(evidence_paths)) == len(evidence_paths), f"{context}: duplicate evidence path")
        strings(row["pending"], f"{context} pending conditions")
    return completions


def check_baseline_handoff(mapping, sources, original):
    project, task_id = original
    baseline = sources.read(LIVE_BASELINE)
    handoff, = (entry for entry in baseline["handoff"]
                if entry["owner"] == project and task_id in entry["tasks"])
    interface = BASELINE_INTERFACES[task_id]
    row = next((row for row in mapping["responsibilities"] if row["interface"] == interface), None)
    require(row is not None, f"{task_id}: missing live baseline handoff {interface}")
    require(row["provider"] == mapping["original_task"],
            f"{task_id}: live baseline handoff has an unexpected provider")
    require(row["dependency_kind"] == "contract_readiness",
            f"{task_id}: live baseline handoff must use the contract readiness dependency kind")
    consumers = {consumer["project"] for consumer in row["consumers"]}
    require(consumers == set(handoff["consumers"]),
            f"{task_id}: live baseline handoff has unexpected consumers")
    require(any(evidence["path"] == LIVE_BASELINE for evidence in row["evidence"]),
            f"{task_id}: missing live baseline handoff evidence")


def check_infrastructure(mapping, sources):
    source = sources.read("control/G00-INITIAL-PHYSICAL-PLACEMENT.json")
    roles = source["services"]
    edges = [{"provider": provider, "consumer": role["role"]}
             for role in roles for provider in role["observed_internal_url_dependencies"]]
    require(mapping["observed_l1_dependencies"] == edges,
            "INF-R03: observed L1 dependencies differ from recorded configuration evidence")
    require(mapping["initial_z1_roles"] == [role["role"] for role in roles if role["host"] == "Z1"],
            "INF-R03: initial Z1 roles differ from the initial-placement decision")


def check_openapi(mapping, sources):
    source = sources.read("projects/OAPI-V1.0/dependencies.json")
    expected = {}
    for task_range in source["original_related"]:
        match = re.fullmatch(r"([A-Z]+)(\d+)–(\d+)", task_range)
        require(match, f"OAPI06: unrecognized original audit range {task_range}")
        prefix, start, end = match.groups()
        project, = (project for project in sources.projects if project.startswith(f"{prefix}-"))
        expected[project] = [f"{prefix}{number:0{len(start)}d}" for number in range(int(start), int(end) + 1)]
        for task_id in expected[project]:
            sources.participant({"project": project, "task_id": task_id}, "OAPI06 audit scope")
    require(mapping["audit_scope"] == expected, "OAPI06: audit scope differs from original task ranges")
    require(mapping["related_contracts"] == source["cross_project"],
            "OAPI06: related contracts differ from original cross-project records")
    for contract in mapping["related_contracts"]:
        sources.participant({"project": contract["project_id"], "task_id": None}, "OAPI06 related contract")
    shared_candidates = [row for row in source["local"] if row["shared_owner_candidates"]]
    require(mapping["shared_owner_candidates"] == shared_candidates,
            "OAPI06: shared owner candidates differ from original task references")


def validate(root, mapping_dir=None):
    root = Path(root)
    mapping_dir = Path(mapping_dir) if mapping_dir is not None else root / "codex/work" / PACKAGE / "mappings"
    sources = Sources(root)
    queue = sources.read("codex/QUEUE.json")
    package, = (item for item in queue["items"] if item["id"] == PACKAGE)
    expected_paths = {mapping_dir / f"{item['task_id']}.json" for item in package["original_tasks"]}
    require(set(mapping_dir.glob("*.json")) == expected_paths, "Mapping files differ from the five original tasks")
    interfaces = set()
    claims = set()

    for item in package["original_tasks"]:
        task_id = item["task_id"]
        mapping = read_json(mapping_dir / f"{task_id}.json")
        fields = "original_task sources requirements responsibilities unknowns"
        if task_id == "INF-R03":
            fields += " observed_l1_dependencies initial_z1_roles"
        if task_id == "OAPI06":
            fields += " audit_scope related_contracts shared_owner_candidates"
        record(mapping, fields, task_id)
        require(mapping["original_task"] == item, f"{task_id}: original task differs from the queue")
        original = sources.participant(item, task_id, task_required=True)
        project = sources.projects[original[0]]
        paths = set(strings(mapping["sources"], f"{task_id} sources"))
        for path in paths:
            sources.path(path, task_id)
        authoritative = {project[field] for field in ("plan", "tasks", "acceptance", "reference_manifest")}
        if project.get("machine_acceptance"):
            authoritative.add(project["machine_acceptance"])
        require(authoritative.issubset(paths), f"{task_id}: missing authoritative source paths")
        for requirement in nonempty_list(mapping["requirements"], f"{task_id} requirements"):
            record(requirement, "text sources", f"{task_id} requirement")
            strings([requirement["text"]], f"{task_id} requirement text")
            citations = set(strings(requirement["sources"], f"{task_id} requirement sources"))
            require(citations.issubset(paths), f"{task_id}: undeclared requirement sources {sorted(citations - paths)}")
        strings(mapping["unknowns"], f"{task_id} unknowns")
        completions = check_responsibilities(mapping["responsibilities"], task_id, sources, interfaces, claims, original)
        task = sources.tasks[original[0]][task_id]
        expected = {(original[0], dependency) for dependency in task["depends_on"]}
        require(completions == expected,
                f"{task_id}: task completion dependency kind must match original depends_on references")
        if task_id == "INF-R03":
            check_infrastructure(mapping, sources)
        if task_id == "OAPI06":
            check_openapi(mapping, sources)
        if task_id in BASELINE_INTERFACES:
            check_baseline_handoff(mapping, sources, original)

    return {
        "status": "STRUCTURE_VALID",
        "package_id": PACKAGE,
        "mapped_tasks": len(expected_paths),
        "responsibilities": len(interfaces),
        "production_verified": False,
        "automatic_acceptance": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="root of the management checkout")
    args = parser.parse_args()
    try:
        result = validate(args.root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "INVALID", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
