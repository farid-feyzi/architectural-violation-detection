#!/usr/bin/env python3
"""Task 3: E3b rule-operationalization audit (directive §6).

Inputs (all delivered records):
  - e3b_d2_classification.json : 180 candidates with module pairs + verdicts
  - e3b_source_graph.json      : baseline class-level edges (per system)
  - phase_d2_src/*_source_results.json : executed source-form records
    (new_edge_verified per candidate)
  - independent_constraint_validation.json : two-agent blind derivation of
    module-pair constraints from build-module structure, javadoc, import facts

What this does:
  1. Defines Tier-B (independently-agreed, build-module) constraints from the
     two-agent validation: the agreed forbidden pairs (keycloak
     representations->{services,models,authentication,provider}; axon
     {queryhandling,messaging}->modelling). Tier-A = the recorded-semantics
     operationalizations (K-L1/K-D1/K-L2, A-L2/A-D1, J-D1, H-L1/H-L2).
  2. Evaluates every candidate under the Tier-B constraints by edge-set
     algebra over the delivered baseline source graph: a compiled M1 mutation
     adds exactly one class-level dependency edge (engine-verified in the
     executed source-form runs), so the mutant fires a forbidden-pair
     constraint iff the pair is covered and the baseline does not already
     contain an edge from the same source class into the forbidden target
     module (masking). Label: DERIVED (model-evaluated from executed edge
     records), never "executed".
  3. Produces the per-candidate operationalization audit for all 180
     candidates: pair, Tier-A/Tier-B coverage, blocking reason, and the
     audit classification for the 143 non-evaluable (structural / allowed /
     no-recorded-constraint / no-defensible-form / newly-evaluable).
  4. Emits e3b_operationalization_audit.tsv + tier_b_evaluation.json.
"""
import csv
import json
import os
from collections import Counter, defaultdict

AMB = "/home/z/my-project/external-src"
AN = f"{AMB}/analysis"

cls = json.load(open(f"{AN}/e3b_d2_classification.json"))
graph = json.load(open(f"{AN}/e3b_source_graph.json"))
src_form = {}
for s in ["keycloak", "axon-framework", "hibernate-orm", "jenkins"]:
    p = f"{AN}/phase_d2_src/{s}_source_results.json"
    src_form[s] = {c["mutant"]: c for c in json.load(open(p))["candidates"]}

# ---- Tier A: recorded-semantics operationalizations (delivered) -----------
TIER_A = {
    "keycloak": {"org.keycloak.models|org.keycloak.services": ["K-L1", "K-D1"],
                 "org.keycloak.representations|org.keycloak.services": ["K-L2"],
                 "org.keycloak.representations|org.keycloak.models": ["K-L2"]},
    "axon-framework": {
        "org.axonframework.modelling|org.axonframework.commandhandling": ["A-L2"],
        "org.axonframework.modelling|org.axonframework.eventhandling": ["A-L2"],
        "org.axonframework.commandhandling|org.axonframework.eventhandling": ["A-D1"],
        "org.axonframework.eventhandling|org.axonframework.commandhandling": ["A-D1"]},
    "jenkins": {"hudson.tasks|hudson.model": ["J-D1"]},
    "hibernate-orm": {"org.hibernate.query|org.hibernate.persister": ["H-L1"],
                      "org.hibernate.cfg|org.hibernate.internal": ["H-L2"]},
}

# ---- Tier B: independently-agreed build-module constraints ---------------
TIER_B = {
    "keycloak": {
        "org.keycloak.representations|org.keycloak.services": "KB-1",
        "org.keycloak.representations|org.keycloak.models": "KB-2",
        "org.keycloak.representations|org.keycloak.authentication": "KB-3",
        "org.keycloak.representations|org.keycloak.provider": "KB-4",
    },
    "axon-framework": {
        "org.axonframework.queryhandling|org.axonframework.modelling": "AB-1",
        "org.axonframework.messaging|org.axonframework.modelling": "AB-2",
    },
    "jenkins": {},      # independent validation: all 20 pairs allowed
    "hibernate-orm": {},  # independent validation: all 20 pairs allowed
}

TIER_A_DOC = {
    "K-L1": "services layer must reach persistence only via the model API "
            "(recorded semantics; contradicted by the independent validation)",
    "K-D1": "models must not depend on services (recorded; contradicted)",
    "K-L2": "representations must not reach services/models (recorded; "
             "independently agreed)",
    "A-L2": "modelling must not reach commandhandling/eventhandling (recorded; "
             "contradicted - deliberate imports in Aggregate.java, sagas)",
    "A-D1": "commandhandling and eventhandling must not depend on each other "
            "(recorded; no defensible basis per the validation)",
    "J-D1": "tasks must not depend on model (recorded; contradicted - "
             "BuildStepCompatibilityLayer and 19-108 files import)",
    "H-L1": "query must not reach persister (recorded; contradicted - SPI vs "
            "internals distinction not expressible at module granularity)",
    "H-L2": "cfg must not reach internal (recorded; contradicted - 6-10 real files)",
}


def module_of(fqn, modules):
    for m in modules:
        if fqn == m or fqn.startswith(m + "."):
            return m
    return None


def load_graph_edges(system):
    """Return {source_fqn: set(target_fqn)} over the recorded module scope."""
    sys_graph = graph[system] if isinstance(graph, dict) else None
    edges = defaultdict(set)
    if isinstance(sys_graph, dict) and "class_edges" in sys_graph:
        for s, ts in sys_graph["class_edges"].items():
            edges[s] = set(ts)
    elif isinstance(sys_graph, dict):
        for s, ts in sys_graph.items():
            edges[s] = set(ts)
    return edges


def main():
    rows = ["\t".join(["system", "mutant", "source_class", "target_class",
                       "source_module", "target_module", "pair_class",
                       "d2_verdict", "tier_a_rules", "tier_b_rule",
                       "tier_b_derived_outcome", "audit_reason"])]
    audit = Counter()
    tier_b_results = {"constraints": TIER_B, "method":
                      "derived by edge-set algebra from the delivered baseline "
                      "source graphs and the executed source-form edge "
                      "verification (each M1 mutation adds exactly one "
                      "class-level dependency edge); model-evaluated, not an "
                      "engine execution",
                      "per_system": {}, "candidates": []}
    for system, cands in cls["candidates"].items():
        edges = load_graph_edges(system)
        ta, tb = TIER_A.get(system, {}), TIER_B.get(system, {})
        sf = src_form.get(system, {})
        cnt = Counter()
        for c in cands:
            src, tgt = c["source_class"], c["target_class"]
            sm, tm = c.get("source_module"), c.get("target_module")
            pair = f"{sm}|{tm}" if (sm and tm) else None
            v = c["d2_verdict"]
            ta_rules = ta.get(pair, []) if pair else []
            tb_rule = tb.get(pair) if pair else None
            rec = sf.get(c["mutant"], {})
            compiled = bool(rec.get("compiled"))
            edge_verified = bool(rec.get("new_edge_verified"))

            tb_outcome = "n/a (no Tier-B constraint covers the pair)"
            if tb_rule:
                if v == "invalid-already-present":
                    tb_outcome = "invalid-already-present (no new edge)"
                elif v == "not-reproducible":
                    tb_outcome = "not-reproducible"
                elif not compiled:
                    tb_outcome = "not-compiled (source form)"
                else:
                    base_edges = edges.get(src, set())
                    # any baseline edge from src into the forbidden target module?
                    base_hit = any(module_of(t, [tm]) == tm for t in base_edges)
                    if base_hit:
                        tb_outcome = f"masked-baseline ({tb_rule} fires in baseline)"
                    elif edge_verified:
                        tb_outcome = f"detected-b ({tb_rule}; derived: new edge fires)"
                    else:
                        tb_outcome = (f"not-detected-b ({tb_rule}; target "
                                      "outside recorded module scope)")
            # audit reason for non-evaluable candidates
            if v.startswith("detected-A"):
                reason = "Tier-A evaluable (detected)"
            elif v == "invalid-already-present":
                reason = "invalid: proposed dependency already present"
            elif v == "not-reproducible":
                reason = "anchor absent from pinned version"
            elif v == "structurally-unevaluable-intra-module":
                reason = ("structural: source and target in the same recorded "
                          "module; inter-module constraints cannot apply")
            elif v == "executed-negative-not-a-violation":
                reason = ("module pair allowed by the documented architecture "
                          "(recorded semantics; also allowed by the "
                          "independent validation where covered)")
            elif v == "not-evaluable-outside-contract-scope":
                if tb_rule:
                    reason = (f"now Tier-B evaluable ({tb_rule}): "
                              "independently-agreed build-module constraint")
                else:
                    reason = ("module pair covered by no recorded constraint "
                              "and no independently-agreed constraint")
            elif v == "not-evaluable-no-defensible-constraint":
                reason = ("no defensible constraint from the recorded "
                          "semantics; independent validation confirms no "
                          "agreed basis" + (" (but a Tier-B constraint "
                                             "covers the pair)" if tb_rule else ""))
            else:
                reason = v
            rows.append("\t".join([system, c["mutant"], src, tgt,
                                    str(sm), str(tm), c["pair_class"], v,
                                    ",".join(ta_rules) or "-", tb_rule or "-",
                                    tb_outcome, reason]))
            cnt[reason.split(" (")[0].split(":")[0]] += 1
            if tb_rule:
                tier_b_results["candidates"].append({
                    "mutant": c["mutant"], "system": system,
                    "pair": pair, "tier_b_rule": tb_rule,
                    "d2_verdict": v, "compiled": compiled,
                    "new_edge_verified": edge_verified,
                    "derived_outcome": tb_outcome})
            if v not in ("invalid-already-present", "not-reproducible") \
                    and not v.startswith("detected-A"):
                audit[reason.split(" (")[0].split(":")[0]] += 1
        tier_b_results["per_system"][system] = dict(cnt)
        print(f"{system:16s} {dict(cnt)}")
    open(f"{AN}/e3b_operationalization_audit.tsv", "w").write("\n".join(rows) + "\n")
    tb_outcomes = Counter(c["derived_outcome"].split(" (")[0].split(":")[0]
                          for c in tier_b_results["candidates"])
    tier_b_results["derived_outcome_counts"] = dict(tb_outcomes)
    json.dump(tier_b_results, open(f"{AN}/tier_b_evaluation.json", "w"), indent=1)
    print("\nTier-B covered candidates:", len(tier_b_results["candidates"]))
    print("Tier-B derived outcomes:", dict(tb_outcomes))
    print("audit totals:", dict(audit))


if __name__ == "__main__":
    main()
