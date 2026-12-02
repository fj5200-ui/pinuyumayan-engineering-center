import copy
import gzip
import hashlib
import json
import pathlib
import tempfile
import unittest
from catalog_audit import audit, load

def fixture():
    r = lambda n,k: dict(nspname="public",relname=n,relkind=k,relrowsecurity=False,relforcerowsecurity=False)
    c = lambda n: dict(nspname="public",relname=n,attname="id",attnum=1)
    return dict(schema_version=1, databases=[dict(database="private_fixture",read_only=True,
        schemas=["public"],relations=[r("parent","r"),r("child","r"),r("child_ix","i")],
        columns=[c("parent"),c("child")],
        indexes=[dict(nspname="public",index_name="child_ix",table_name="child",indisvalid=True,
                       indisready=True,indnatts=1,indnkeyatts=1)],
        constraints=[dict(nspname="public",relname="child",conname="fk",contype="f",
                          convalidated=True,conkey=[1],confkey=[1],referenced_relation="parent")],
        triggers=[],routines=[],extensions=[])])

class Tests(unittest.TestCase):
    def test_clean(self):
        a=audit(fixture());self.assertEqual(a["status"],"STRUCTURAL_CHECKS_ONLY")
        self.assertEqual(a["counts"]["fk_targets_resolved"],1)
        self.assertFalse(a["formal_acceptance"])
    def test_no_private_names(self):
        a=json.dumps(audit(fixture()));self.assertNotIn("private_fixture",a);self.assertNotIn("child_ix",a)
    def test_readonly(self):
        d=fixture();d["databases"][0]["read_only"]=False
        self.assertEqual(audit(d)["structural_findings"]["read_only_not_attested"],1)
    def test_duplicate_db(self):
        d=fixture();d["databases"].append(copy.deepcopy(d["databases"][0]))
        self.assertEqual(audit(d)["structural_findings"]["duplicate_database"],1)
    def test_duplicate_column_number(self):
        d=fixture();r=copy.deepcopy(d["databases"][0]["columns"][0]);r["attname"]="other"
        d["databases"][0]["columns"].append(r)
        self.assertEqual(audit(d)["structural_findings"]["duplicate_column_number"],1)
    def test_missing_relation(self):
        d=fixture();d["databases"][0]["columns"][0]["relname"]="absent"
        self.assertEqual(audit(d)["structural_findings"]["column_relation_missing"],1)
    def test_invalid_index(self):
        d=fixture();d["databases"][0]["indexes"][0]["indisvalid"]=False
        self.assertEqual(audit(d)["review_flags"]["index_not_ready_or_valid"],1)
    def test_fk_remote(self):
        d=fixture();d["databases"][0]["constraints"][0]["confkey"]=[7]
        self.assertEqual(audit(d)["structural_findings"]["fk_remote_attribute_missing"],1)
    def test_fk_vector(self):
        d=fixture();d["databases"][0]["constraints"][0]["confkey"]=[1,2]
        self.assertEqual(audit(d)["structural_findings"]["invalid_fk_key_vector"],1)
    def test_fk_ambiguous(self):
        d=fixture();db=d["databases"][0];db["schemas"].append("other")
        r=copy.deepcopy(db["relations"][0]);r["nspname"]="other";db["relations"].append(r)
        self.assertEqual(audit(d)["review_flags"]["fk_target_not_uniquely_resolved"],1)
    def test_domain(self):
        d=fixture();d["databases"][0]["constraints"].append(dict(nspname="public",conname="check",relname=None))
        self.assertEqual(audit(d)["review_flags"]["domain_constraint_identity_not_captured"],1)
    def test_routine_empty_signature(self):
        d=fixture();d["databases"][0]["routines"].append(dict(nspname="public",proname="f",identity_arguments="",prosecdef=False))
        self.assertEqual(audit(d)["status"],"STRUCTURAL_CHECKS_ONLY")
    def test_missing_category(self):
        d=fixture();del d["databases"][0]["columns"]
        with self.assertRaises(ValueError):audit(d)
    def test_pinned_hash(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/"fixture.gz";p.write_bytes(gzip.compress(json.dumps(fixture()).encode()))
            with self.assertRaises(ValueError):load(p,"0"*64)
            self.assertEqual(load(p,hashlib.sha256(p.read_bytes()).hexdigest()),fixture())
    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/"fixture.gz";p.write_bytes(gzip.compress(b'{"a":1,"a":2}'))
            with self.assertRaises(ValueError):load(p,hashlib.sha256(p.read_bytes()).hexdigest())

if __name__ == "__main__":unittest.main()
