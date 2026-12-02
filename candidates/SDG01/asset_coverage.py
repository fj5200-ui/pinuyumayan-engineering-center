#!/usr/bin/env python3
"""SDG01 offline coverage contract. Only accepts sanitized asset counts.
Never discovers hosts, probes services or reads credentials. Coverage is not acceptance.
"""
import json
import sys
import unittest

KINDS = ("domain", "host", "container", "api", "database", "storage", "external_service")
STATES = ("PARTIAL", "NOT_VERIFIED")
def summarize(rows):
    if not isinstance(rows, list):
        raise ValueError("rows must be a list")
    found = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"kind","count","state","evidence"}:
            raise ValueError("exact sanitized fields required")
        kind, count, state, evidence = (row[k] for k in ("kind","count","state","evidence"))
        if kind not in KINDS or kind in found or state not in STATES:
            raise ValueError("invalid or duplicate kind/state")
        if state == "NOT_VERIFIED" and count is not None:
            raise ValueError("unknown count must be null")
        if state == "PARTIAL" and (type(count) is not int or count < 0):
            raise ValueError("observed count must be nonnegative integer")
        if not isinstance(evidence,str) or (state == "PARTIAL" and not evidence):
            raise ValueError("observed evidence required")
        if evidence and (not evidence.startswith("evidence/ueo/") or ".." in evidence or not evidence.endswith(".md")):
            raise ValueError("only public evidence index allowed")
        found[kind] = dict(row)
    return {"categories":[found.get(k,{"kind":k,"count":None,"state":"NOT_VERIFIED","evidence":""}) for k in KINDS],
            "partial_categories":sum(r["state"]=="PARTIAL" for r in found.values()),
            "original_acceptance":False,"runtime_security_verified":False}

class Tests(unittest.TestCase):
    def row(self, **kw):
        r={"kind":"host","count":5,"state":"PARTIAL","evidence":"evidence/ueo/example.md"}
        r.update(kw); return r
    def test_empty(self): self.assertEqual(len(summarize([])["categories"]),7)
    def test_partial(self): self.assertEqual(summarize([self.row()])["partial_categories"],1)
    def test_unknown_null(self): self.assertIsNone(summarize([self.row(state="NOT_VERIFIED",count=None)])["categories"][1]["count"])
    def test_unknown_zero_rejected(self):
        with self.assertRaises(ValueError): summarize([self.row(state="NOT_VERIFIED",count=0)])
    def test_boolean_rejected(self):
        with self.assertRaises(ValueError): summarize([self.row(count=True)])
    def test_negative_rejected(self):
        with self.assertRaises(ValueError): summarize([self.row(count=-1)])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): summarize([self.row(),self.row()])
    def test_private_fields_rejected(self):
        with self.assertRaises(ValueError): summarize([self.row(address="fixture")])
    def test_private_path_rejected(self):
        with self.assertRaises(ValueError): summarize([self.row(evidence="/private/example.md")])
    def test_pass_rejected(self):
        with self.assertRaises(ValueError): summarize([self.row(state="PASS")])
    def test_missing_evidence(self):
        with self.assertRaises(ValueError): summarize([self.row(evidence="")])
    def test_no_acceptance(self): self.assertFalse(summarize([self.row()])["original_acceptance"])

if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        unittest.main(argv=[sys.argv[0]])
    elif len(sys.argv) == 2:
        with open(sys.argv[1],encoding="utf-8") as f: print(json.dumps(summarize(json.load(f)),indent=2))
    else:
        raise SystemExit("usage: asset_coverage.py --self-test | sanitized_inventory.json")
