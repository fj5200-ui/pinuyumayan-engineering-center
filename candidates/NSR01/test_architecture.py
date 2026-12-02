import json
from architecture import project, mermaid
from pathlib import Path
P=json.loads(Path('control/G00-INITIAL-PHYSICAL-PLACEMENT.json').read_text())
C=json.loads(Path('control/SHARED-S3-CUTOVER-PARALLEL-WORK.json').read_text())
"""Synthetic negative and real pinned public-contract tests."""
import copy, json, unittest
class Cases(unittest.TestCase):
    def setUp(self):self.p=copy.deepcopy(P);self.c=copy.deepcopy(C)
    def reject(self):self.assertRaises((ValueError,KeyError,TypeError),project,self.p,self.c)
    def test_actual(self):
        g=project(self.p,self.c);self.assertEqual(g["initial_cpu_quota_sum"],7.5);self.assertEqual(g["initial_memory_mib"],9632);self.assertFalse(g["formal_acceptance"]);self.assertFalse(g["runtime_verified"]);self.assertIn("flowchart LR",mermaid(g));self.assertEqual(len({n["id"] for n in g["nodes"]}),len(g["nodes"]))
    def test_duplicate_role(self):self.p["services"].append(copy.deepcopy(self.p["services"][0]));self.reject()
    def test_missing_role(self):self.p["services"].pop();self.reject()
    def test_wrong_host(self):self.p["services"][0]["host"]="W1";self.reject()
    def test_unknown_dependency(self):self.p["services"][0]["observed_internal_url_dependencies"]=["unknown"];self.reject()
    def test_self_dependency(self):self.p["services"][0]["observed_internal_url_dependencies"]=[self.p["services"][0]["role"]];self.reject()
    def test_cpu_summary(self):self.p["services"][0]["cpu_limit"]+=1;self.reject()
    def test_ram_summary(self):self.p["services"][0]["memory_limit_mib"]+=1;self.reject()
    def test_cpu_capacity(self):self.p["target_capacity"]["Z1"]["vcpus"]=2;self.reject()
    def test_boolean_memory(self):self.p["services"][0]["memory_limit_mib"]=True;self.reject()
    def test_deployed_state(self):self.c["execution"]["actual_cutover"]=True;self.reject()
    def test_bad_replica(self):self.c["cutover"]["current"]["remaining"]+=1;self.reject()
    def test_claim_full_replica(self):self.c["cutover"]["current"]["alternate_complete_independent_copy_verified"]=True;self.reject()
    def test_missing_historical_role(self):self.p["live_basis"]["l1_main_roles"].append("unknown");self.reject()

if __name__ == '__main__': unittest.main()
