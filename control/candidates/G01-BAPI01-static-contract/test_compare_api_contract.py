import hashlib
import json
import pathlib
import tempfile
import unittest

from compare_api_contract import compare, route, load_pinned


def inv(*rows, **extra):
    return {"methods": [{"verb": v, "paths": [p]} for v, p in rows],
            "registrationUnresolved": [], "parse_diagnostics": [], **extra}


def spec(paths):
    return {"openapi": "3.0.0", "paths": paths}


class ContractTest(unittest.TestCase):
    def test_exact(self):
        r = compare(inv(("GET", "/item/:id")), spec({"/item/{id}": {"get": {}}}))
        self.assertEqual(r["status"], "STATIC_SETS_MATCH")
        self.assertEqual(r["exact_method_and_parameter_name_matches"], 1)
        self.assertFalse(r["production_verified"])

    def test_parameter_mismatch(self):
        r = compare(inv(("GET", "/item/:id")), spec({"/item/{key}": {"get": {}}}))
        self.assertEqual(r["shape_only_parameter_name_mismatches"], 1)
        self.assertEqual(r["status"], "REVIEW_REQUIRED")

    def test_method_separate(self):
        r = compare(inv(("GET", "/item")), spec({"/item": {"post": {}}}))
        self.assertEqual((r["inventory_only_shapes"], r["openapi_only_shapes"]), (1, 1))

    def test_duplicate_inventory(self):
        r = compare(inv(("GET", "/item/:id"), ("GET", "/item/:id")),
                    spec({"/item/{id}": {"get": {}}}))
        self.assertEqual(r["ambiguous_shared_shapes"], 1)
        self.assertEqual(r["inventory_duplicate_shapes"], 1)

    def test_duplicate_spec_shape(self):
        r = compare(inv(("GET", "/item/:id")), spec({
            "/item/{id}": {"get": {}}, "/item/{other}": {"get": {}}}))
        self.assertEqual(r["openapi_duplicate_shapes"], 1)
        self.assertEqual(r["ambiguous_shared_shapes"], 1)

    def test_unsupported_paths(self):
        for p in ["/item/*", "/item/:id?", "/item//id", "/item/..", "/item/%2F", "/item/"]:
            with self.subTest(p=p), self.assertRaises(ValueError):
                route(p, "inventory")

    def test_literal_not_parameter(self):
        r = compare(inv(("GET", "/item/list")), spec({"/item/{id}": {"get": {}}}))
        self.assertEqual(r["inventory_only_shapes"], 1)

    def test_unsupported_spec_ref(self):
        r = compare(inv(("GET", "/item")), spec({"/item": {"$ref": "#/components/x"}}))
        self.assertEqual(r["unsupported"]["openapi_path_item_ref"], 1)

    def test_metadata_not_verb(self):
        r = compare(inv(("GET", "/item")), spec({"/item": {
            "get": {}, "parameters": [], "summary": "Synthetic", "x-fixture": True}}))
        self.assertEqual(r["status"], "STATIC_SETS_MATCH")

    def test_empty_not_match(self):
        self.assertEqual(compare(inv(), spec({}))["status"], "REVIEW_REQUIRED")

    def test_incomplete_inventory(self):
        with self.assertRaises(ValueError):
            compare(inv(("GET", "/item"), registrationUnresolved=["x"]), spec({}))

    def test_duplicate_operation_id(self):
        r = compare(inv(("GET", "/a"), ("GET", "/b")), spec({
            "/a": {"get": {"operationId": "same"}}, "/b": {"get": {"operationId": "same"}}}))
        self.assertEqual(r["duplicate_operation_ids"], 1)
        self.assertEqual(r["status"], "REVIEW_REQUIRED")

    def test_pinned_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "fixture.json"
            p.write_bytes(b"{}")
            self.assertEqual(load_pinned(p, hashlib.sha256(b"{}").hexdigest()), {})
            with self.assertRaises(ValueError):
                load_pinned(p, "0" * 64)

    def test_no_route_names_in_output(self):
        r = compare(inv(("GET", "/fixture-only")), spec({}))
        self.assertNotIn("fixture-only", json.dumps(r))


if __name__ == "__main__":
    unittest.main()
