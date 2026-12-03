"""Load and check the original engineering task graph without changing its sources."""

from collections import defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
import json
from pathlib import Path
from posixpath import normpath


TaskKey = tuple[str, str]
LOCAL_FIELDS = ("depends_on", "dependencies")
CANCELLED = {"CANCELLED", "CANCELED"}
PROJECT_SOURCE_FIELDS = {
    "plan", "tasks", "acceptance", "status_file", "references", "dependencies_file",
    "dependency_graph", "reference_manifest", "extensions", "revision", "historical_plan",
    "cancelled_tasks_file", "user_instructions", "requirements_file", "specifications_file",
}
EDGE_KINDS = {
    "task_completion", "production_verification", "contract_readiness",
    "milestone", "coordination",
}
MILESTONE_CONTRACT = "control/OAPI-RETIREMENT-MILESTONES.json"
SOURCE_AUDIT = "control/G00-SOURCE-CONTRACT-AUDIT.json"


class SnapshotError(ValueError):
    """The snapshot cannot be read or its basic structure is invalid."""


@dataclass(frozen=True)
class Dependency:
    target: TaskKey
    kind: str
    sources: tuple[str, ...]


@dataclass
class TaskGraph:
    registry: dict
    master: dict
    projects: dict[str, dict] = field(default_factory=dict)
    tasks: dict[TaskKey, dict] = field(default_factory=dict)
    milestones: dict[TaskKey, dict] = field(default_factory=dict)
    edges: dict[TaskKey, list[Dependency]] = field(default_factory=dict)
    coordination: list[dict] = field(default_factory=list)
    issues: list[dict] = field(default_factory=list)
    cancelled: set[TaskKey] = field(default_factory=set)
    sources: dict[TaskKey, str] = field(default_factory=dict)

    def issue(self, code, task=None, **details):
        self.issues.append({"code": code, "task": task, **details})


def _source_path(root, path):
    if not isinstance(path, str) or Path(path).is_absolute():
        raise SnapshotError(f"Invalid source path: {path!r}")
    target = (root / path).resolve()
    if ({"..", ".git"}.intersection(Path(path).parts) or
            not target.is_relative_to(root) or ".git" in target.relative_to(root).parts):
        raise SnapshotError(f"Source path leaves the snapshot: {path}")
    return target


def _source_bytes(root, path):
    try:
        return _source_path(root, path).read_bytes()
    except OSError as exc:
        raise SnapshotError(f"Cannot read snapshot source: {path}") from exc


def _json_object(content, path):
    try:
        value = json.loads(content)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise SnapshotError(f"Invalid JSON object in {path}") from exc
    if not isinstance(value, dict):
        raise SnapshotError(f"Expected a JSON object in {path}")
    return value


def read_json(root, path):
    return _json_object(_source_bytes(Path(root).resolve(), path), path)


def _array(record, key, source, *, required=False):
    value = record.get(key, None if required else [])
    if not isinstance(value, list):
        raise SnapshotError(f"Expected an array at {source}#{key}")
    return value


def _identity(record, source, alias=None):
    if not isinstance(record, dict):
        raise SnapshotError(f"Expected a record at {source}")
    identifier = record.get("id", record.get(alias) if alias else None)
    if not isinstance(identifier, str) or not identifier.strip():
        raise SnapshotError(f"Missing original ID at {source}")
    return identifier


def _project_records(graph, record, source):
    projects = {}
    for index, row in enumerate(_array(record, "projects", source, required=True)):
        location = f"{source}#projects/{index}"
        project = _identity(row, location)
        if project in projects:
            graph.issue("duplicate_project_id", project=project, source=location)
        else:
            projects[project] = row
    return projects


def _project_sources(root, registry_row, task_file):
    paths = {task_file}
    for field_name, value in registry_row.items():
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, str) and (field_name in PROJECT_SOURCE_FIELDS or
                                         item.startswith(("projects/", "control/"))):
                paths.add(item)
    directory = Path(task_file).parent
    for name in ("references.json", "dependencies.json", "dependency-graph.json",
                 "acceptance.json", "execution-state.json"):
        path = (directory / name).as_posix()
        if _source_path(root, path).exists():
            paths.add(path)
    return sorted(paths)


def _reference_sources(root, manifest_path, content):
    """Resolve structured local paths from the repository's reference manifest formats."""
    manifest = _json_object(content, manifest_path)
    entries = []
    for field_name in ("source_files", "source_attachments", "shared_references", "references",
                       "new_attachments", "shared_project_references", "shared"):
        if field_name == "new_attachments" and manifest.get(field_name) is False:
            continue
        for entry in _array(manifest, field_name, manifest_path):
            if isinstance(entry, str):
                entries.append(entry)
            elif isinstance(entry, dict):
                entries.append(entry.get("path"))
                if "project_id" in entry:
                    for value in entry.values():
                        entries.extend(item for item in (value if isinstance(value, list) else [value])
                                       if isinstance(item, str) and item.startswith("projects/"))
    entries.extend(manifest.get(key) for key in ("catalog_index", "shared_catalog_index"))
    for entry in entries:
        if not isinstance(entry, str) or not entry or "://" in entry:
            continue
        if entry.startswith(("projects/", "control/")) or entry in {
                "MASTER-CONTROL.md", "ORCHESTRATOR.md", "registry.json"}:
            path = entry
        else:
            path = normpath((Path(manifest_path).parent / entry).as_posix())
        target = _source_path(root, path)
        if target.is_dir():
            for child in sorted(target.iterdir()):
                if child.is_file():
                    yield (Path(path) / child.name).as_posix()
        else:
            yield path


def _load_projects(root, graph):
    registry = _project_records(graph, graph.registry, "registry.json")
    master = _project_records(graph, graph.master, "control/master.json")
    documents = {}
    for project, entry in master.items():
        if project not in registry:
            graph.issue("unknown_master_project", project=project, source="control/master.json")
    for project, entry in registry.items():
        task_file = entry.get("tasks")
        if not isinstance(task_file, str):
            raise SnapshotError(f"Missing task file for {project} in registry.json")
        control = master.get(project)
        if control is None:
            graph.issue("missing_master_project", project=project, source="registry.json")
        elif any(control.get(key) != entry.get(key)
                 for key in ("plan", "tasks", "acceptance", "status_file")
                 if key in control):
            graph.issue("project_source_mismatch", project=project, source="control/master.json")

        declared_paths = _project_sources(root, entry, task_file)
        payloads = {}

        def load_source(path):
            try:
                payloads[path] = _source_bytes(root, path)
            except SnapshotError:
                graph.issue("unreadable_project_source", project=project, source=path)
        for path in declared_paths:
            load_source(path)
        manifest_path = entry.get("reference_manifest",
                                  (Path(task_file).parent / "references.json").as_posix())
        if manifest_path in payloads:
            for path in _reference_sources(root, manifest_path, payloads[manifest_path]):
                if path not in payloads:
                    load_source(path)
        dependency_paths = {
            path for path in declared_paths
            if Path(path).name in {"dependencies.json", "dependency-graph.json"}
        }
        for name in ("dependencies_file", "dependency_graph"):
            if name in entry:
                dependency_paths.add(entry[name])
        cancellation_file = entry.get("cancelled_tasks_file")
        input_paths = {task_file, *dependency_paths}
        if cancellation_file is not None:
            input_paths.add(cancellation_file)
        graph.projects[project] = {
            "registry": entry,
            "master": control,
            "source_sha256": {path: sha256(content).hexdigest() for path, content in payloads.items()},
            "dependency_files": sorted(dependency_paths),
        }
        absent = sorted(input_paths - payloads.keys())
        if absent:
            raise SnapshotError(f"Cannot read snapshot source: {absent[0]}")
        files = documents[project] = {path: _json_object(payloads[path], path)
                                      for path in sorted(input_paths)}
        for path, document in files.items():
            if document.get("project_id", project) != project:
                graph.issue("project_source_mismatch", project=project, source=path)

        for index, record in enumerate(_array(files[task_file], "tasks", task_file, required=True)):
            source = f"{task_file}#tasks/{index}"
            key = (project, _identity(record, source, "task_id"))
            if record.get("task_id", key[1]) != key[1]:
                graph.issue("task_id_mismatch", key, source=source)
            if key in graph.tasks:
                graph.issue("duplicate_task_id", key, source=source, first_source=graph.sources[key])
                continue
            graph.tasks[key] = record
            graph.sources[key] = source
            if record.get("status") in CANCELLED:
                graph.cancelled.add(key)
    return documents


def _mark_cancellations(graph, documents):
    matches = defaultdict(list)
    for key in graph.tasks:
        matches[key[1]].append(key)
    for task_id in _array(graph.master, "cancelled", "control/master.json"):
        keys = matches.get(task_id, []) if isinstance(task_id, str) else []
        if len(keys) == 1:
            graph.cancelled.add(keys[0])
        else:
            graph.issue("unknown_or_ambiguous_cancelled_task", target=task_id,
                        source="control/master.json#cancelled")
    for project, files in documents.items():
        for path, document in files.items():
            ids = _array(document, "cancelled_tasks", path)
            if path == graph.projects[project]["registry"].get("cancelled_tasks_file"):
                ids = [_identity(row, f"{path}#items/{index}", "task_id") for index, row in
                       enumerate(_array(document, "items", path, required=True))]
            for task_id in ids:
                if not isinstance(task_id, str):
                    raise SnapshotError(f"Invalid cancelled task ID in {path}")
                target = (project, task_id)
                if target in graph.tasks:
                    graph.cancelled.add(target)
                else:
                    graph.issue("unknown_cancelled_task", target,
                                source=f"{path}#cancelled_tasks")

    active_counts = defaultdict(int)
    for project, task_id in graph.tasks.keys() - graph.cancelled:
        active_counts[project] += 1
    for project, metadata in graph.projects.items():
        actual = active_counts[project]
        registered = metadata["registry"].get("tasks_total", actual)
        master = metadata["master"] or {}
        if actual != registered or actual != master.get("active_count", actual):
            graph.issue("active_task_count_mismatch", project=project, actual=actual,
                        registered=registered, master=master.get("active_count"))


class _Dependencies:
    def __init__(self, graph):
        self.graph = graph
        self._edges = defaultdict(lambda: defaultdict(list))
        self._coordination = {}
        self._milestone_names = defaultdict(set)

    def edge(self, task, target, kind, source):
        sources = self._edges[task][target, kind]
        if source not in sources:
            sources.append(source)

    def coordination(self, project, task, entry, source, *, shared_owner=False):
        graph = self.graph
        if isinstance(entry, str):
            provider = entry
            task_id = None
        elif isinstance(entry, dict):
            provider = entry.get("project_id", entry.get("project", entry.get("id")))
            task_id = entry.get("task_id")
        else:
            raise SnapshotError(f"Invalid coordination reference at {source}")
        if shared_owner and isinstance(entry, str) and provider not in graph.projects:
            matches = [key for key in graph.tasks if key[1] == entry]
            if len(matches) == 1:
                provider, task_id = matches[0]
        if (not isinstance(provider, str) or provider not in graph.projects or
                (task_id is not None and (not isinstance(task_id, str) or
                                          (provider, task_id) not in graph.tasks))):
            graph.issue("unknown_coordination_reference", task, project=project,
                        target=entry, source=source)
            return
        identity = (project, task, json.dumps(entry, sort_keys=True))
        record = self._coordination.setdefault(identity, {
            "project": project, "task": task, "related_project": provider,
            "related_task": task_id, "original": entry, "sources": [],
        })
        if source not in record["sources"]:
            record["sources"].append(source)

    def refs(self, task, references, source, *, cross_project=False, kind="task_completion"):
        for ref in references:
            if isinstance(ref, str):
                if cross_project:
                    self.coordination(task[0], task, ref, source)
                    continue
                target = (task[0], ref)
                edge_kind = "milestone" if "#" in ref else kind
            elif isinstance(ref, dict):
                target = (ref.get("project_id", ref.get("project", task[0])), ref.get("task_id"))
                edge_kind = ref.get("kind", ref.get("edge_type", "coordination" if
                                                  cross_project else kind))
                if edge_kind == "coordination":
                    self.coordination(task[0], task, ref, source)
                    continue
            else:
                raise SnapshotError(f"Invalid dependency reference at {source}")
            if (not isinstance(edge_kind, str) or edge_kind not in EDGE_KINDS or
                    not all(isinstance(value, str) and value for value in target)):
                self.graph.issue("invalid_dependency_reference", task, target=ref, source=source)
                continue
            self.edge(task, target, edge_kind, source)

    def fields(self, task, record, source):
        for key in LOCAL_FIELDS:
            self.refs(task, _array(record, key, source), f"{source}/{key}")
        for key in ("cross_project_dependencies", "related_engineering"):
            self.refs(task, _array(record, key, source), f"{source}/{key}", cross_project=True)
        for key in ("requires_milestones", "precompletion_milestones"):
            for ref in _array(record, key, source):
                target = self._milestone_target(task[0], ref)
                self.edge(task, target, "milestone", f"{source}/{key}")

    def _milestone_target(self, project, name):
        if not isinstance(name, str):
            raise SnapshotError(f"Invalid milestone reference in {project}")
        matches = self._milestone_names[project, name]
        return next(iter(matches)) if len(matches) == 1 else (project, name)

    def milestone(self, project, record, source, *, expanded=False):
        identifier = _identity(record, source)
        owner = record.get("owner" if expanded else "owner_task")
        if not isinstance(owner, str) or not owner:
            raise SnapshotError(f"Missing original milestone owner at {source}")
        key = (project, identifier if expanded else f"{owner}#{identifier}")
        owner_key = (project, owner)
        if owner_key not in self.graph.tasks:
            self.graph.issue("unknown_milestone_owner", key, target=owner_key, source=source)
        elif owner_key in self.graph.cancelled:
            self.graph.issue("cancelled_milestone_owner", key, target=owner_key, source=source)
        self._milestone_names[project, identifier].add(key)
        previous = self.graph.milestones.get(key)
        if key in self.graph.tasks or (previous is not None and previous != record):
            self.graph.issue("duplicate_milestone_id", key, source=source)
            return
        self.graph.milestones[key] = record
        self.graph.sources.setdefault(key, source)
        field = "requires" if expanded else "start_after"
        self.refs(key, _array(record, field, source, required=True), f"{source}/{field}")

    def file(self, project, document, path):
        for key in ("task_dependencies", "local", "tasks"):
            for index, row in enumerate(_array(document, key, path)):
                source = f"{path}#{key}/{index}"
                task = (project, _identity(row, source, "task_id"))
                if task not in self.graph.tasks:
                    self.graph.issue("unknown_dependency_owner", task, source=source)
                    continue
                self.fields(task, row, source)
                for entry in _array(row, "shared_owner_candidates", source):
                    self.coordination(project, task, entry, f"{source}/shared_owner_candidates",
                                      shared_owner=True)
        for key in ("related_projects", "other_business_projects", "cross_project",
                    "additional_prerequisites", "cross_project_contracts"):
            for entry in _array(document, key, path):
                self.coordination(project, None, entry, f"{path}#{key}")
        if "architecture_dependency" in document:
            self.coordination(project, None, document["architecture_dependency"],
                              f"{path}#architecture_dependency")

    def finish(self):
        graph = self.graph
        graph.coordination = list(self._coordination.values())
        nodes = graph.tasks.keys() | graph.milestones.keys()
        for task, dependencies in self._edges.items():
            valid_edges = graph.edges.setdefault(task, [])
            for (target, kind), sources in dependencies.items():
                valid_edges.append(Dependency(target, kind, tuple(sources)))
                if target not in nodes or ((kind == "milestone") != (target in graph.milestones)):
                    graph.issue("unknown_dependency", task, target=target,
                                kind=kind, sources=sources)
                elif target in graph.cancelled and task not in graph.cancelled:
                    graph.issue("cancelled_dependency", task, target=target,
                                kind=kind, sources=sources)

        active = nodes - graph.cancelled
        # Contract evidence can exist before the provider's final task is complete.
        adjacency = {
            task: {edge.target for edge in graph.edges.get(task, ())
                   if edge.target in active and edge.kind != "contract_readiness"}
            for task in sorted(active)
        }
        for component in _components(adjacency):
            if len(component) > 1 or component[0] in adjacency[component[0]]:
                for task in component:
                    graph.issue("dependency_cycle", task, members=component)


def _components(adjacency):
    """Find all strongly connected components without a recursive depth limit."""
    incoming = defaultdict(list)
    completed = []
    seen = set()
    for task, targets in adjacency.items():
        for target in sorted(targets):
            incoming[target].append(task)
        if task in seen:
            continue
        seen.add(task)
        stack = [(task, iter(sorted(targets)))]
        while stack:
            node, children = stack[-1]
            child = next(children, None)
            if child is None:
                completed.append(node)
                stack.pop()
            elif child not in seen:
                seen.add(child)
                stack.append((child, iter(sorted(adjacency[child]))))
    seen.clear()
    for task in reversed(completed):
        if task in seen:
            continue
        seen.add(task)
        stack = [task]
        component = []
        while stack:
            node = stack.pop()
            component.append(node)
            for source in incoming[node]:
                if source not in seen:
                    seen.add(source)
                    stack.append(source)
        yield sorted(component)


def _control_milestones(root, deps):
    checkpoint = deps.graph.master.get("runtime_checkpoint", {})
    retirement = checkpoint.get("oapi_retirement_contract", {})
    milestone_path = retirement.get("path", MILESTONE_CONTRACT)
    if _source_path(root, milestone_path).exists():
        contract = read_json(root, milestone_path)
        project = contract.get("project")
        if project not in deps.graph.projects:
            raise SnapshotError(f"Unknown project in {milestone_path}")
        for index, row in enumerate(_array(contract, "children", milestone_path, required=True)):
            deps.milestone(project, row, f"{milestone_path}#children/{index}", expanded=True)
        final = contract.get("additional_final_dependencies")
        if not isinstance(final, dict):
            raise SnapshotError(f"Expected final dependencies in {milestone_path}")
        for task_id in final:
            task = (project, task_id)
            if task not in deps.graph.tasks:
                deps.graph.issue("unknown_dependency_owner", task, source=milestone_path)
            deps.refs(task, _array(final, task_id, milestone_path),
                      f"{milestone_path}#additional_final_dependencies/{task_id}",
                      kind="milestone")
    elif "path" in retirement:
        deps.graph.issue("missing_control_source", project="OAPI-V1.0", source=milestone_path)

    audit_checkpoint = checkpoint.get("source_contract_audit", {})
    audit_path = audit_checkpoint.get("index", SOURCE_AUDIT)
    if _source_path(root, audit_path).exists():
        audit = read_json(root, audit_path)
        for index, row in enumerate(_array(audit, "retirement_contracts", audit_path)):
            milestone = row.get("milestone")
            if milestone is None:
                continue
            project = row["project"]
            if project not in deps.graph.projects:
                continue
            source = f"{audit_path}#retirement_contracts/{index}"
            target = (project, f"{row['owner']}#{milestone}")
            for role in ("actual_retirement", "final_completion"):
                task = (project, row[role])
                if task not in deps.graph.tasks:
                    deps.graph.issue("unknown_dependency_owner", task, source=source)
                deps.edge(task, target, "milestone", source)
    elif "index" in audit_checkpoint:
        for project in sorted({key[0] for key in deps.graph.milestones} - {"OAPI-V1.0"}):
            deps.graph.issue("missing_control_source", project=project, source=audit_path)


def load_graph(root):
    """Build a graph from the locally checked-out registry and UEO source files."""
    root = Path(root).resolve()
    graph = TaskGraph(read_json(root, "registry.json"), read_json(root, "control/master.json"))
    documents = _load_projects(root, graph)
    _mark_cancellations(graph, documents)
    deps = _Dependencies(graph)
    for project, files in documents.items():
        for path, document in files.items():
            for index, row in enumerate(_array(document, "milestones", path)):
                deps.milestone(project, row, f"{path}#milestones/{index}")
    _control_milestones(root, deps)
    for task, record in graph.tasks.items():
        deps.fields(task, record, graph.sources[task])
    for project, files in documents.items():
        task_file = graph.projects[project]["registry"]["tasks"]
        for path, document in files.items():
            if path != task_file:
                deps.file(project, document, path)
    deps.finish()
    return graph
