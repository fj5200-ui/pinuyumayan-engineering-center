"""NSR01 isolated architecture projection, not deployment or acceptance."""
import argparse, json, pathlib, re
from decimal import Decimal

REQUIRED = {"web","cms","api","postgres","valkey","media-worker","mail-worker","push-worker","av-updater","reverse-proxy","observability-agent"}
LOGICAL = {
 "clients":"Web / Android / iOS (iOS test deferred)",
 "edge":"Cloudflare / DNS (switch separately authorized)",
 "gateway":"Unified API routing, SSO, RBAC, limits and versions",
 "domains":"Culture, map, media, language, events, news, member, social, support",
 "core":"Identity, content relations, search, recommendation, events, queues, realtime, cache",
 "providers":"Provider gateway: AI, SMTP, OTP, TTS, translation, map, push",
 "external":"Approved external providers (no new paid use)",
 "storage":"Existing authoritative S3 media; unchanged identities",
 "recovery":"Android / independent recovery; incomplete public audio replica",
 "engineering":"W1 development / CI / QA only",
 "transition":"L1 remains live until separate go/no-go",
 "search":"Search index; physical implementation to be verified"
}
LOGICAL_EDGES = [
 ("clients","edge"),("edge","reverse-proxy"),("reverse-proxy","web"),("reverse-proxy","cms"),
 ("reverse-proxy","gateway"),("gateway","api"),("api","domains"),("domains","core"),
 ("core","postgres"),("core","valkey"),("core","search"),("core","storage"),
 ("core","providers"),("providers","external"),("media-worker","storage"),
 ("mail-worker","providers"),("push-worker","providers"),("storage","recovery"),
 ("postgres","recovery")
]
def dec(x):
    if type(x) not in (int,float) or not 0 < x < 1000000:
        raise ValueError("invalid resource limit")
    return Decimal(str(x))

def project(placement, cutover):
    if placement.get("status") != "INITIAL_G01_PHYSICAL_PLACEMENT_AND_BUDGET_VALIDATED_NOT_DEPLOYED":
        raise ValueError("unsupported placement status")
    rows=placement["services"]
    names=[r["role"] for r in rows]
    if len(names)!=len(set(names)) or set(names)!=REQUIRED:
        raise ValueError("missing, unknown or duplicate roles")
    cap=placement["target_capacity"]
    cpu=Decimal(0); mem=0; edges=[]
    for r in rows:
        role=r["role"]
        if r["host"]!="Z1": raise ValueError("target role outside Z1")
        cpu+=dec(r["cpu_limit"])
        if type(r["memory_limit_mib"]) is not int or r["memory_limit_mib"]<=0: raise ValueError("bad memory limit")
        mem+=r["memory_limit_mib"]
        deps=r["observed_internal_url_dependencies"]
        if len(set(deps))!=len(deps): raise ValueError("duplicate dependency")
        for dep in deps:
            if dep not in REQUIRED or dep==role: raise ValueError("invalid observed dependency")
            edges.append({"from":role,"to":dep,"kind":"HISTORICAL_CONFIGURED_REFERENCE_NOT_RUNTIME"})
    if cpu!=dec(cap["initial_Z1_cpu_limits_sum"]) or mem!=cap["initial_Z1_memory_limits_mib_sum"]:
        raise ValueError("budget summary mismatch")
    if cpu>dec(cap["Z1"]["vcpus"]) or mem>cap["Z1"]["memory_mib"]: raise ValueError("capacity exceeded")
    if not set(placement["live_basis"]["l1_main_roles"])<=REQUIRED: raise ValueError("unmapped historical service")
    if cutover["status"]!="ADOPTED_RISK_BASED_SEQUENCING_AND_PARALLEL_ADMISSION" or cutover["execution"]["actual_cutover"] is not False:
        raise ValueError("unsupported cutover state; re-review required")
    c=cutover["cutover"]["current"]
    if any(type(c[k]) is not int or c[k]<0 for k in ("verified","total","remaining")) or c["verified"]+c["remaining"]!=c["total"]:
        raise ValueError("replica snapshot arithmetic")
    if c["remaining"]==0 or c["alternate_complete_independent_copy_verified"] is not False:
        raise ValueError("changed recovery state requires new review")
    nodes=[{"id":n,"label":n,"host":"Z1","status":"INITIAL_TARGET_NOT_DEPLOYED"} for n in sorted(REQUIRED)]
    nodes += [{"id":k,"label":v,"status":"LOGICAL_CONTRACT_NOT_RUNTIME_VERIFIED"} for k,v in LOGICAL.items()]
    edges += [{"from":a,"to":b,"kind":"PROPOSED_LOGICAL_RELATION_NOT_NETWORK_OR_WRITER_AUTHORIZATION"} for a,b in LOGICAL_EDGES]
    return {"status":"CANDIDATE_REVIEW_REQUIRED","original_task":"NSR01","formal_acceptance":False,
      "runtime_verified":False,"source_cutover_verified":False,"nodes":nodes,"edges":edges,
      "initial_cpu_quota_sum":float(cpu),"initial_memory_mib":mem,
      "replica_snapshot":{"verified":c["verified"],"total":c["total"],"remaining":c["remaining"],"source":"shared-S3 contract snapshot, not a fresh receipt"},
      "open":["actual runtime and security boundaries","actual provider and search implementation","complete old feature inheritance","independent mutable/private recovery","writer and rollback","SSO and full formal acceptance"]}

def mermaid(g):
    def ident(x):return "n_"+re.sub(r"[^a-zA-Z0-9_]","_",x)
    out=["flowchart LR"]
    for n in g["nodes"]: out.append('  '+ident(n["id"])+'["'+n["label"].replace('"',"'")+'"]')
    for e in g["edges"]:out.append("  "+ident(e["from"])+(" --> " if e["kind"].startswith("HISTORICAL") else " -.-> ")+ident(e["to"]))
    return "\n".join(out)+"\n"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("placement",type=pathlib.Path);p.add_argument("cutover",type=pathlib.Path)
    p.add_argument("--mermaid",action="store_true");a=p.parse_args()
    try:g=project(json.loads(a.placement.read_text()),json.loads(a.cutover.read_text()))
    except (ValueError,KeyError,TypeError) as e:p.exit(2,"REVIEW_REQUIRED: "+str(e)+"\n")
    print(mermaid(g) if a.mermaid else json.dumps(g,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
