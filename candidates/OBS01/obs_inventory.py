"""OBS01: offline candidate inventory, not a runtime monitoring system."""
import argparse
import json
from pathlib import Path

ROLES = {
    "web": "website", "cms": "cms", "api": "api", "postgres": "database",
    "valkey": "cache", "media-worker": "media", "mail-worker": "smtp",
    "push-worker": "push", "av-updater": "media",
    "reverse-proxy": "ingress", "observability-agent": "collector",
}
REQUIRED = ("website", "cms", "api", "database", "cache", "object-storage",
            "smtp", "ai-gateway", "language", "push", "search", "social")
LEGACY = "INITIAL_TARGET_INHERITS_OBSERVED_L1_LIMITS_NOT_DEPLOYED"
NEW = "INITIAL_PROPOSED_NEW_ALLOCATION"

def inventory(placement):
    if placement.get("status") != "INITIAL_G01_PHYSICAL_PLACEMENT_AND_BUDGET_VALIDATED_NOT_DEPLOYED":
        raise ValueError("unexpected placement state")
    rows = placement["services"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("missing role inventory")
    observed = placement["live_basis"]["l1_main_roles"]
    if not isinstance(observed, list) or len(set(observed)) != len(observed):
        raise ValueError("invalid observed roles")
    result = {}
    for row in rows:
        role = row["role"]
        if role not in ROLES or role in result:
            raise ValueError("unknown or duplicate role")
        if row["host"] != "Z1":
            raise ValueError("unexpected target placement")
        state = row["status"]
        if state not in (LEGACY, NEW) or (state == LEGACY) != (role in observed):
            raise ValueError("inconsistent observed/target role state")
        result[role] = {"role": role, "service_family": ROLES[role],
                        "placement_state": state, "runtime_health": "NOT_VERIFIED"}
    if set(observed) - result.keys():
        raise ValueError("observed role missing in target")
    for row in rows:
        deps = row["observed_internal_url_dependencies"]
        if not isinstance(deps, list) or len(set(deps)) != len(deps):
            raise ValueError("invalid dependencies")
        if any(d not in result or d == row["role"] for d in deps):
            raise ValueError("unresolved dependency")
    families = []
    for name in REQUIRED:
        roles = sorted(r for r in result if ROLES[r] == name)
        families.append({"family": name, "mapped_roles": roles,
                         "coverage": "ROLE_MAPPED_ONLY" if roles else "UNMAPPED",
                         "runtime_health": "NOT_VERIFIED"})
    return {"scope": "OFFLINE_INITIAL_PLACEMENT_ONLY", "runtime_verified": False,
            "roles": list(result.values()), "required_families": families,
            "mapped_family_count": sum(bool(x["mapped_roles"]) for x in families),
            "unmapped_family_count": sum(not x["mapped_roles"] for x in families),
            "observed_legacy_count": len(observed),
            "target_role_count": len(result), "formal_acceptance": False}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("placement", type=Path)
    args = p.parse_args()
    try:
        data = inventory(json.loads(args.placement.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.exit(2, "invalid inventory input: " + type(exc).__name__ + "\n")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
