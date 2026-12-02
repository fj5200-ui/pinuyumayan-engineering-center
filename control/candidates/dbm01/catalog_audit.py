"""DBM01 offline catalog consistency candidate. No database/network access.
Only aggregate counts leave the authorized metadata workspace. No schema or object
names, definitions, row data, connection information, or exception text emitted.
"""
import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import re
import sys

CATEGORIES = ("schemas", "relations", "columns", "constraints", "indexes",
              "triggers", "routines", "extensions")
KINDS = {"r", "p", "i", "I", "S", "v", "m", "f", "c", "t"}
MAX_INPUT = 32 * 1024 * 1024

def is_name(v):
    return isinstance(v, str) and bool(v) and "\x00" not in v

def load(path, expected):
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("invalid digest")
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("digest mismatch")
        f.seek(0)
        with gzip.GzipFile(fileobj=f) as z:
            raw = z.read(MAX_INPUT + 1)
    if len(raw) > MAX_INPUT:
        raise ValueError("catalog too large")
    def unique_pairs(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("duplicate JSON key")
            result[k] = v
        return result
    return json.loads(raw, object_pairs_hook=unique_pairs)

def audit(doc):
    counts = collections.Counter()
    findings = collections.Counter()
    review = collections.Counter()
    if not isinstance(doc, dict) or type(doc.get("schema_version")) is not int or doc["schema_version"] != 1:
        raise ValueError("unsupported schema")
    databases = doc.get("databases")
    if not isinstance(databases, list) or not databases:
        raise ValueError("missing databases")
    seen_db = set()
    for db in databases:
        if not isinstance(db, dict) or not is_name(db.get("database")):
            raise ValueError("invalid database")
        if db["database"] in seen_db:
            findings["duplicate_database"] += 1
        seen_db.add(db["database"])
        counts["databases"] += 1
        if db.get("read_only") is not True:
            findings["read_only_not_attested"] += 1
        for cat in CATEGORIES:
            if not isinstance(db.get(cat), list):
                raise ValueError("missing category")
            counts[cat] += len(db[cat])
        schemas = set(db["schemas"])
        if len(schemas) != len(db["schemas"]) or not all(map(is_name, schemas)):
            findings["invalid_schema_set"] += 1
        def key(row, *fields):
            if not isinstance(row, dict):
                raise ValueError("invalid row")
            v = tuple(row.get(f) for f in fields)
            if not all(map(is_name, v)):
                raise ValueError("invalid identifier")
            return v
        def unique(rows, fields, label):
            result = {}
            for row in rows:
                k = key(row, *fields)
                if k in result:
                    findings["duplicate_" + label] += 1
                result[k] = row
            return result
        rels = unique(db["relations"], ("nspname", "relname"), "relation")
        for (schema, _), row in rels.items():
            if schema not in schemas:
                findings["relation_schema_missing"] += 1
            if row.get("relkind") not in KINDS:
                findings["unknown_relation_kind"] += 1
            if row.get("relkind") in ("r", "p"):
                counts["tables"] += 1
                if row.get("relrowsecurity") is True:
                    counts["rls_tables"] += 1
            if row.get("relforcerowsecurity") is True and row.get("relrowsecurity") is not True:
                review["forced_rls_without_enabled"] += 1
        cols = unique(db["columns"], ("nspname", "relname", "attname"), "column")
        attnums = collections.defaultdict(set)
        for (schema, rel, _), row in cols.items():
            k = (schema, rel)
            if k not in rels:
                findings["column_relation_missing"] += 1
            num = row.get("attnum")
            if type(num) is not int or num <= 0:
                findings["invalid_column_number"] += 1
            elif num in attnums[k]:
                findings["duplicate_column_number"] += 1
            else:
                attnums[k].add(num)
        ix = unique(db["indexes"], ("nspname", "index_name"), "index")
        for (schema, name), row in ix.items():
            target = key(row, "nspname", "table_name")
            if target not in rels:
                findings["index_table_missing"] += 1
            if rels.get((schema, name), {}).get("relkind") not in ("i", "I"):
                findings["index_relation_missing"] += 1
            if row.get("indisready") is not True or row.get("indisvalid") is not True:
                review["index_not_ready_or_valid"] += 1
            n, k = row.get("indnatts"), row.get("indnkeyatts")
            if type(n) is not int or type(k) is not int or not 0 < k <= n:
                findings["invalid_index_arity"] += 1
        triggers = unique(db["triggers"], ("nspname", "relname", "tgname"), "trigger")
        for schema, rel, _ in triggers:
            if (schema, rel) not in rels:
                findings["trigger_relation_missing"] += 1
        for row in triggers.values():
            if row.get("tgenabled") == "D":
                review["disabled_trigger"] += 1
        routines = {}
        # Empty identity argument strings legitimately denote no-argument routines.
        for row in db["routines"]:
            base = key(row, "nspname", "proname")
            args = row.get("identity_arguments")
            if not isinstance(args, str):
                raise ValueError("invalid identity arguments")
            rk = (*base, args)
            if rk in routines:
                findings["duplicate_routine"] += 1
            routines[rk] = row
            if base[0] not in schemas:
                findings["routine_schema_missing"] += 1
            if row.get("prosecdef") is True:
                review["security_definer_routine"] += 1
        extensions = unique(db["extensions"], ("extname",), "extension")
        for row in extensions.values():
            if row.get("nspname") not in schemas:
                # The collector may intentionally omit a system schema.
                review["extension_schema_outside_capture"] += 1
        constraints = set()
        for row in db["constraints"]:
            schema, name = key(row, "nspname", "conname")
            rel = row.get("relname")
            if rel is None:
                # Domain constraints do not carry a relation in this snapshot;
                # domain identity wasn't captured, so uniqueness isn't inferable.
                review["domain_constraint_identity_not_captured"] += 1
                continue
            if not is_name(rel):
                raise ValueError("invalid constraint relation")
            rk = (schema, rel)
            ck = (*rk, name)
            if ck in constraints:
                findings["duplicate_relation_constraint"] += 1
            constraints.add(ck)
            if rk not in rels:
                findings["constraint_relation_missing"] += 1
            if row.get("convalidated") is not True:
                review["constraint_not_validated"] += 1
            if row.get("contype") != "f":
                continue
            counts["foreign_keys"] += 1
            local, remote = row.get("conkey"), row.get("confkey")
            if (not isinstance(local, list) or not isinstance(remote, list)
                or not local or len(local) != len(remote)
                or any(type(v) is not int or v <= 0 for v in local + remote)):
                findings["invalid_fk_key_vector"] += 1
                continue
            if not set(local) <= attnums[rk]:
                findings["fk_local_attribute_missing"] += 1
            ref = row.get("referenced_relation")
            if not is_name(ref):
                findings["fk_target_missing"] += 1
                continue
            # regclass text in this export is not a canonical OID. Only
            # match simple names uniquely; don't parse quoted SQL identifiers
            # by splitting dots or assume a search_path.
            ident = r"[a-z_][a-z0-9_$]*"
            if re.fullmatch(ident, ref):
                candidates = [x for x in rels if x[1] == ref]
            elif re.fullmatch(ident + r"\." + ident, ref):
                candidates = [tuple(ref.split("."))] if tuple(ref.split(".")) in rels else []
            else:
                review["fk_target_syntax_unresolved"] += 1
                continue
            if len(candidates) != 1:
                review["fk_target_not_uniquely_resolved"] += 1
                continue
            counts["fk_targets_resolved"] += 1
            if not set(remote) <= attnums[candidates[0]]:
                findings["fk_remote_attribute_missing"] += 1
    return {"status": "REVIEW_REQUIRED" if findings or review else "STRUCTURAL_CHECKS_ONLY",
            "counts": dict(sorted(counts.items())),
            "structural_findings": dict(sorted(findings.items())),
            "review_flags": dict(sorted(review.items())),
            "formal_acceptance": False, "data_rows_verified": False,
            "capture_completeness_verified": False}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog")
    p.add_argument("--sha256", required=True)
    a = p.parse_args()
    try:
        out = audit(load(pathlib.Path(a.catalog), a.sha256))
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps({"status": "INVALID_INPUT", "formal_acceptance": False}))
        return 2
    print(json.dumps(out, sort_keys=True))
    return 1 if out["status"] == "REVIEW_REQUIRED" else 0

if __name__ == "__main__":
    sys.exit(main())
