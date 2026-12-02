#!/usr/bin/env python3
"""Compare two pinned static API declarations; no imports of application code or HTTP calls."""
import argparse
import collections
import hashlib
import json
import pathlib
import re
import sys

VERBS = frozenset("GET PUT POST DELETE OPTIONS HEAD PATCH TRACE".split())
NAME = r"[A-Za-z_][A-Za-z0-9_]*"
PARAM = re.compile(r"^(?::(" + NAME + r")|\{(" + NAME + r")\})$")
LITERAL = re.compile(r"^[A-Za-z0-9_.~%-]+$")


def route(path, source):
    if not isinstance(path, str) or not path.startswith("/"):
        raise ValueError("nonabsolute route")
    if path == "/":
        return path, path
    parts = path[1:].split("/")
    exact, shape = [], []
    for segment in parts:
        m = PARAM.fullmatch(segment)
        if m:
            if source == "inventory" and not m.group(1):
                raise ValueError("unexpected inventory parameter syntax")
            if source == "openapi" and not m.group(2):
                raise ValueError("unexpected OpenAPI parameter syntax")
            exact.append("{" + (m.group(1) or m.group(2)) + "}")
            shape.append("{}")
        elif LITERAL.fullmatch(segment) and segment not in (".", "..") and "%" not in segment:
            exact.append(segment)
            shape.append(segment)
        else:
            raise ValueError("unsupported path syntax")
    return "/" + "/".join(exact), "/" + "/".join(shape)


def compare(inventory, spec):
    a, b = collections.defaultdict(list), collections.defaultdict(list)
    unsupported = collections.Counter()
    declarations = inventory.get("methods")
    paths = spec.get("paths")
    if not isinstance(declarations, list) or not isinstance(paths, dict):
        raise ValueError("invalid input shape")
    if not isinstance(spec.get("openapi"), str) or not spec["openapi"].startswith("3."):
        raise ValueError("unsupported OpenAPI version")
    if inventory.get("registrationUnresolved") or inventory.get("parse_diagnostics"):
        raise ValueError("inventory incomplete")
    for row in declarations:
        if not isinstance(row, dict) or row.get("verb") not in VERBS or not isinstance(row.get("paths"), list) or not row["paths"]:
            unsupported["inventory_declaration"] += 1
            continue
        for path in row["paths"]:
            try:
                exact, shape = route(path, "inventory")
                a[(row["verb"], shape)].append(exact)
            except ValueError:
                unsupported["inventory_path"] += 1
    operation_ids = collections.Counter()
    for path, item in paths.items():
        if not isinstance(item, dict):
            unsupported["openapi_path_item"] += 1
            continue
        if "$ref" in item:
            unsupported["openapi_path_item_ref"] += 1
        for verb, operation in item.items():
            if verb.upper() not in VERBS:
                if verb not in ("$ref", "summary", "description", "servers", "parameters") and not verb.startswith("x-"):
                    unsupported["openapi_unknown_path_field"] += 1
                continue
            if verb != verb.lower() or not isinstance(operation, dict):
                unsupported["openapi_operation"] += 1
                continue
            try:
                exact, shape = route(path, "openapi")
                b[(verb.upper(), shape)].append(exact)
            except ValueError:
                unsupported["openapi_path"] += 1
            op_id = operation.get("operationId")
            if isinstance(op_id, str) and op_id:
                operation_ids[op_id] += 1
    exact, parameter_mismatch, ambiguous = 0, 0, 0
    for key in a.keys() & b.keys():
        if len(a[key]) != 1 or len(b[key]) != 1:
            ambiguous += 1
        elif a[key][0] == b[key][0]:
            exact += 1
        else:
            parameter_mismatch += 1
    result = {
        "inventory_handlers": len(declarations),
        "inventory_route_entries": sum(map(len, a.values())),
        "inventory_unique_shapes": len(a),
        "openapi_path_items": len(paths),
        "openapi_operation_entries": sum(map(len, b.values())),
        "openapi_unique_shapes": len(b),
        "exact_method_and_parameter_name_matches": exact,
        "shape_only_parameter_name_mismatches": parameter_mismatch,
        "ambiguous_shared_shapes": ambiguous,
        "inventory_only_shapes": len(a.keys() - b.keys()),
        "openapi_only_shapes": len(b.keys() - a.keys()),
        "inventory_duplicate_shapes": sum(len(v) > 1 for v in a.values()),
        "openapi_duplicate_shapes": sum(len(v) > 1 for v in b.values()),
        "duplicate_operation_ids": sum(n > 1 for n in operation_ids.values()),
        "unsupported": dict(sorted(unsupported.items())),
        "scope": "STATIC_DECLARATION_COMPARISON_ONLY",
        "runtime_verified": False,
        "production_verified": False,
    }
    issues = any(result[k] for k in (
        "shape_only_parameter_name_mismatches", "ambiguous_shared_shapes",
        "inventory_only_shapes", "openapi_only_shapes", "inventory_duplicate_shapes",
        "openapi_duplicate_shapes", "duplicate_operation_ids", "unsupported"))
    result["status"] = "REVIEW_REQUIRED" if issues or not a or not b else "STATIC_SETS_MATCH"
    # Only counts are printed: never expose private route names or OpenAPI content.
    return result


def load_pinned(path, expected):
    if not re.fullmatch("[a-f0-9]{64}", expected):
        raise ValueError("invalid SHA256")
    p = pathlib.Path(path)
    if not p.is_file() or p.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("unsupported input file")
    raw = p.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("input hash mismatch")
    return json.loads(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory", required=True)
    p.add_argument("--inventory-sha256", required=True)
    p.add_argument("--openapi", required=True)
    p.add_argument("--openapi-sha256", required=True)
    args = p.parse_args()
    try:
        result = compare(load_pinned(args.inventory, args.inventory_sha256),
                         load_pinned(args.openapi, args.openapi_sha256))
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        print(json.dumps({"status": "INVALID_INPUT", "production_verified": False}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "STATIC_SETS_MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
