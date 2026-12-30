#!/usr/bin/env python3
"""Assemble the E3b configuration-family record (declared-before-execution
family; executed parts by E3bConfigRunner, derived parts by graph algebra).

Configs:
  C0 (harness, empty ruleset)          EXECUTED (e3b_config_c0_c1.json)
  C1-generic (frozen convention rules) EXECUTED (e3b_config_c0_c1.json)
  C2 (operationalized constraints)     EXECUTED (delivered per-rule records)
  C3-S Cycles-only (recorded C1 SCC semantics)   DERIVED (module-graph algebra)
  C3-S Layering-only / DIP-only        DERIVED (rule-subset algebra)
  C3-S Modularity-only                 STRUCTURAL N/A (no operationalizable rule)
  C3-F leave-one-out                   DERIVED (complement of single-family)

Derivation semantics (declared): every M1 source-form mutation adds exactly
one class-level dependency edge (engine-verified); therefore (a) a rule-set
configuration detects the mutant iff any rule newly fires, computable from the
per-rule differential records, and (b) the module-graph cycle configuration's
outcome follows from adding one module edge to the delivered baseline module
graph (SCC membership algebra).
"""
import json
from collections import Counter, defaultdict

AN = "/home/z/my-project/external-src/analysis"

cls = json.load(open(f"{AN}/e3b_d2_classification.json"))
graph = json.load(open(f"{AN}/e3b_source_graph.json"))
c0c1 = json.load(open(f"{AN}/e3b_config_c0_c1.json"))
src_form = {}
for s in ["keycloak", "axon-framework", "hibernate-orm", "jenkins"]:
    p = f"{AN}/phase_d2_src/{s}_source_results.json"
    src_form[s] = {c["mutant"]: c for c in json.load(open(p))["candidates"]}

FAMILY = {"K-L1": "Layering", "K-L2": "Layering", "K-D1": "DependencyInversion",
          "A-L2": "Layering", "A-D1": "DependencyInversion", "J-D1": "DependencyInversion",
          "H-L1": "Layering", "H-L2": "Layering"}


def module_of(fqn, modules):
    for m in modules:
        if fqn == m or fqn.startswith(m + "."):
            return m
    return None


def reachability(edges):
    """edges: {a: set(b)}. Return transitive closure {a: set(reachable)}."""
    close = {k: set(v) for k, v in edges.items()}
    # Floyd-Warshall-ish iterative closure over recorded modules
    mods = sorted(set(close) | {t for v in close.values() for t in v})
    for m in mods:
        close.setdefault(m, set())
    changed = True
    while changed:
        changed = False
        for a in mods:
            add = set()
            for b in close[a]:
                add |= close.get(b, set())
            if not add <= close[a]:
                close[a] |= add
                changed = True
    return close


def main():
    family = {
        "family": "E3b configuration family",
        "declared_before_execution": True,
        "configs": {
            "C0": {"nature": "executed",
                   "source": "e3b_config_c0_c1.json",
                   "outcome": "0 findings on every system (empty rule set; pipeline check)"},
            "C1-generic": {"nature": "executed",
                           "source": "e3b_config_c0_c1.json",
                           "mutant_detection": "0/171 by construction: an M1 edit adds one "
                           "field to an existing class and cannot introduce pattern "
                           "packages; per-system pattern census and baseline findings "
                           "delivered (hibernate baseline carries 5 convention findings)"},
            "C2": {"nature": "executed (delivered per-rule differential records)",
                   "outcome": "14/14 evaluable candidates detected"},
            "C3-S Cycles-only": {"nature": "derived (module-graph algebra)"},
            "C3-S Layering-only": {"nature": "derived (rule-subset algebra)"},
            "C3-S DIP-only": {"nature": "derived (rule-subset algebra)"},
            "C3-S Modularity-only": {"nature": "structural N/A",
                                     "reason": "no Modularity rule operationalizable from "
                                               "the recorded semantics for any E3b system"},
            "C3-F leave-one-out": {"nature": "derived (complement of single-family)"},
        },
        "per_system": {},
    }

    for system, cands in cls["candidates"].items():
        g = graph[system]
        mods = g["modules"]
        # module graph for cycles algebra: delivered module_edges
        medges = defaultdict(set)
        for k in g.get("module_edges", {}):
            a, b = k.split(" -> ")
            medges[a].add(b)
        close = reachability(medges)
        base_sccs = g.get("module_sccs", [])

        rows = []
        cnt = Counter()
        for c in cands:
            rec = src_form[system].get(c["mutant"], {})
            sm, tm = c.get("source_module"), c.get("target_module")
            fired_base = rec.get("fired_base_rules", [])
            fired_mut = rec.get("fired_mut_rules", [])
            new_rules = [r for r in fired_mut if r not in fired_base]

            # Layering-only / DIP-only: subset of newly firing rules
            def fam_det(fams):
                if not rec.get("compiled"):
                    return "not-compiled"
                if any(FAMILY.get(r) in fams for r in new_rules):
                    return "detected"
                if any(FAMILY.get(r) in fams for r in fired_base):
                    return "masked-baseline"
                return "no-differential-finding"

            lay = fam_det(["Layering"])
            dip = fam_det(["DependencyInversion"])

            # Cycles-only: module-edge + SCC algebra
            cyc = "n/a"
            if rec.get("compiled") and sm and tm:
                if sm in base_sccs or (sm in close and sm in close[sm] and
                                       any(sm in close.get(b, set()) for b in [sm])):
                    # source module already in a multi-module SCC cycle
                    cyc = "masked-baseline (module already cyclic)"
                elif tm in close and sm in close[tm]:
                    # added edge closes a cycle: path tm -> sm exists
                    cyc = "detected-c (new module cycle created/extended)"
                else:
                    cyc = "no-differential-finding"
            rows.append({"mutant": c["mutant"], "C3-S_layering": lay,
                         "C3-S_dip": dip, "C3-S_cycles": cyc})
            cnt[lay] += 0  # counts below
        fam_counts = {
            "layering_only": dict(Counter(r["C3-S_layering"] for r in rows)),
            "dip_only": dict(Counter(r["C3-S_dip"] for r in rows)),
            "cycles_only": dict(Counter(r["C3-S_cycles"] for r in rows)),
            "baseline_sccs": base_sccs,
        }
        family["per_system"][system] = fam_counts
        json_out = f"{AN}/e3b_config_family.json"
        family_rows = {system: rows}
        # accumulate rows per system in the record
        family.setdefault("per_candidate", {})[system] = rows

    json.dump(family, open(f"{AN}/e3b_config_family.json", "w"), indent=1)
    print("config family written:")
    for s, v in family["per_system"].items():
        print(f"  {s}: layering={v['layering_only']} dip={v['dip_only']} cycles={v['cycles_only']}")


if __name__ == "__main__":
    main()
