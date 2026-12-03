import unittest
from inventory import inventory, parse_tree, classify
S = "a"*40
def tree(*rows):
    return b"".join(f"{mode} {kind} {S}\t{path}\0".encode() for path,mode,kind in rows)
def row(p): return (p,"100644","blob")
class InventoryTests(unittest.TestCase):
    def test_named(self):
        self.assertEqual(classify("apps/web/src/x.test.ts","100644"),"named_test")
        self.assertEqual(classify("apps/android/src/test/FooTest.kt","100644"),"named_test")
        self.assertEqual(classify("scripts/test_example.py","100644"),"named_test")
    def test_support(self):
        self.assertEqual(classify("apps/api/test/helpers.ts","100644"),"test_directory_support_review")
    def test_fixtures(self):
        self.assertEqual(classify("apps/api/test/fixtures/x.json","100644"),"fixture_or_data_review")
    def test_ci(self):
        self.assertEqual(classify(".github/workflows/check.yml","100644"),"ci_definition")
    def test_report(self):
        self.assertEqual(classify("reports/cases.test.ts","100644"),"report_or_evidence_review")
    def test_tools(self):
        self.assertEqual(classify("apps/web/package.json","100644"),"tool_config_review")
    def test_scripts(self):
        self.assertEqual(classify("infra/deploy.py","100644"),"script_purpose_review")
    def test_link(self):
        self.assertEqual(classify("tests/link.test.ts","120000"),"nonregular_review")
    def test_counts(self):
        r=inventory(tree(row("a"),row("apps/web/a.test.ts"),row("apps/api/test/helper.ts")),S)
        self.assertEqual(sum(r["counts"].values()),3)
        self.assertEqual(r["scopes"]["apps/web"]["named_test"],1)
        self.assertEqual(r["test_execution"],"NOT_RUN")
        self.assertFalse(r["original_task_accepted"])
    def test_deterministic(self):
        a,b=row("a"),row("b")
        self.assertEqual(inventory(tree(a,b),S),inventory(tree(b,a),S))
    def test_private_path_not_emitted(self):
        self.assertNotIn("unique-private-name",str(inventory(tree(row("apps/web/unique-private-name.test.ts")),S)))
    def test_duplicate(self):
        with self.assertRaises(ValueError): parse_tree(tree(row("a"),row("a")))
    def test_invalid_path(self):
        for p in ("../a","/a","a//b","a/.git/b","a\\b","a\nb"):
            with self.subTest(p=p), self.assertRaises(ValueError): parse_tree(tree(row(p)))
    def test_truncated(self):
        with self.assertRaises(ValueError): parse_tree(tree(row("a"))[:-1])
    def test_invalid_mode(self):
        with self.assertRaises(ValueError): parse_tree(tree(("a","100600","blob")))
    def test_empty(self):
        with self.assertRaises(ValueError): inventory(b"",S)
    def test_invalid_revision(self):
        with self.assertRaises(ValueError): inventory(tree(row("a")),"main")
if __name__=="__main__": unittest.main()
