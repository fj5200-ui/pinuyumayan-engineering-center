"""Read-only Git-tree test-asset inventory. No tests, scripts, or services are run."""
import argparse
import collections
import hashlib
import json
import re
import sys

OID = re.compile(r"^[0-9a-f]{40}$")
TEST = re.compile(r"(?:\.(?:test|spec|e2e)(?:\.|$)|(?:Test|Tests)\.(?:kt|java|swift)$|^test_.*\.py$|_test\.py$)", re.I)
CODE = {".ts", ".tsx", ".js", ".mjs", ".cjs", ".mts", ".py", ".sh", ".kt", ".java", ".swift", ".sql"}

def parse_tree(raw):
    if raw and not raw.endswith(b"\0"):
        raise ValueError("unterminated tree")
    seen = set()
    records = []
    for entry in raw.split(b"\0")[:-1]:
        meta, path = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split(" ")
        path = path.decode("utf-8", "strict")
        parts = path.split("/")
        if not path or any(x in ("", ".", "..", ".git") for x in parts) or "\\" in path or any(ord(c) < 32 for c in path):
            raise ValueError("invalid path")
        if path in seen or not OID.fullmatch(oid):
            raise ValueError("duplicate path or invalid object")
        if (mode, kind) not in {("100644","blob"),("100755","blob"),("120000","blob"),("160000","commit")}:
            raise ValueError("unrecognized tree record")
        seen.add(path)
        records.append((path, mode, oid))
    return sorted(records)

def classify(path, mode):
    if mode in ("120000", "160000"):
        return "nonregular_review"
    parts = path.split("/")
    low = path.lower()
    name = parts[-1]
    n = name.lower()
    dirs = {p.lower() for p in parts[:-1]}
    suffix = "." + n.rsplit(".", 1)[-1] if "." in n else ""
    if low.startswith(".github/workflows/") or n in (".gitlab-ci.yml", "jenkinsfile"):
        return "ci_definition"
    if dirs & {"test-results", "playwright-report", "coverage", "reports", "evidence", "validation"} or n.endswith((".log", ".trx", ".junit.xml")) or n == "verification.json":
        return "report_or_evidence_review"
    if dirs & {"fixtures", "__fixtures__", "testdata", "test-data", "__snapshots__", "snapshots", "mocks", "__mocks__"} or re.search(r"(?:^|[._-])fixture(?:[._-]|$)", n):
        return "fixture_or_data_review"
    if TEST.search(name) and suffix in CODE:
        return "named_test"
    if n in ("package.json","package-lock.json","gradlew","gradlew.bat","gradle.lockfile","gradle-wrapper.properties","pyproject.toml","requirements.txt","pytest.ini","tox.ini","makefile") or re.search(r"(?:playwright|vitest|jest|cypress|test|build|settings)\.config\.|(?:build|settings)\.gradle", n):
        return "tool_config_review"
    if dirs & {"test","tests","__tests__","androidtest","uitests"}:
        return "test_directory_support_review"
    if parts[0] in ("scripts","infra") and suffix in CODE:
        return "script_purpose_review"
    return "other_unclassified"

def inventory(raw, revision):
    if not OID.fullmatch(revision):
        raise ValueError("require exact SHA-1 revision")
    rows = parse_tree(raw)
    if not rows:
        raise ValueError("empty source tree")
    counts = collections.Counter()
    scopes = collections.defaultdict(collections.Counter)
    for path, mode, oid in rows:
        category = classify(path, mode)
        parts = path.split("/")
        scope = "/".join(parts[:2]) if parts[0] == "apps" and len(parts) > 2 and parts[1] in ("web","admin","api","android","ios") else (parts[0] if parts[0] in ("scripts","infra","packages",".github") else "other")
        counts[category] += 1
        scopes[scope][category] += 1
    # Digest includes immutable Git blob identities; output deliberately omits private paths and contents.
    canonical = json.dumps(rows, ensure_ascii=True, separators=(",", ":")).encode()
    return {"schema_version":1,"source_revision":revision,"status":"CLASSIFIED_METADATA_ONLY",
            "tracked_entries":len(rows),"inventory_sha256":hashlib.sha256(canonical).hexdigest(),
            "counts":dict(sorted(counts.items())),
            "scopes":{k:dict(sorted(v.items())) for k,v in sorted(scopes.items())},
            "test_execution":"NOT_RUN","coverage":"NOT_VERIFIED","production_verified":False,
            "original_task_accepted":False,
            "limitations":["Path and Git metadata classification only; no content-based discovery, test enumeration, runner safety admission or receipt matching.",
                           "Other/unclassified and review classes remain open; no report presence implies a pass.",
                           "Exact supplied tree only; held/untracked sources, newer revisions, actual CI and deployment evidence require independent reconciliation."]}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--revision", required=True)
    args = p.parse_args()
    try:
        result = inventory(sys.stdin.buffer.read(), args.revision)
    except (ValueError, UnicodeError):
        print("INVALID_TREE_OR_REVISION", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
