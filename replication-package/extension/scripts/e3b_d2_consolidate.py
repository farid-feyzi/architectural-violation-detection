#!/usr/bin/env python3
"""Final D2 consolidation: every one of the 180 E3b candidates with its
complete executed status across all execution forms.

Inputs:
  e3b_d2_classification.json   pair classes + D2 verdicts (A/B/allowed/unknown)
  phase_d/phase_d_results.json      bytecode-form mutations (all 180)
  phase_d2_src/<sys>_source_results.json  source-form mutations (built systems)
  builds/<sys>.log             real-build status per system

Outputs:
  analysis/e3b_d2_final.tsv        complete per-candidate table
  analysis/e3b_d2_summary.json     system-level summary for the paper
"""
import json
import os
import re
from collections import Counter

AMB = os.environ.get("AMB_ROOT", "/home/z/my-project/external-src")
ASRC = f"{AMB}/analysis"
PKG = "/home/z/my-project/download/AMB-Replication-Package"

cls = json.load(open(f"{ASRC}/e3b_d2_classification.json"))
pd_ = json.load(open(f"{ASRC}/phase_d/phase_d_results.json"))

src_form = {}
for s in ["axon-framework", "hibernate-orm", "keycloak", "jenkins"]:
    p = f"{ASRC}/phase_d2_src/{s}_source_results.json"
    src_form[s] = {c["mutant"]: c for c in json.load(open(p))["candidates"]} \
        if os.path.exists(p) else {}

BUILD = {
    "keycloak": "BUILT (Maven, services -am, JDK 21.0.13.1+2)",
    "axon-framework": "BUILT (Maven, messaging standalone; the tag carries a broken "
                      "hibernate-6-integrationtests POM - build performed without "
                      "it, no source modified)",
    "hibernate-orm": "BUILT (Gradle 8.4, hibernate-core, in a build-only settings "
                     "copy that excludes the unbuildable 'documentation' project)",
    "jenkins": "BUILD FAILED (exit 137: environment memory limit killed javac during "
               ":dependency compilation); source-form executed against the pinned "
               "released jenkins-core artifact and its Maven-resolved dependency "
               "classpath (45/45 compiled; module-build equivalence not verified)",
}


def main():
    rows = ["\t".join(["system", "mutant", "source_class", "target_class",
                       "pair_class", "d2_verdict",
                       "bytecode_form", "source_form_compiled",
                       "source_form_verdict", "final_status"])]
    summary = {}
    tot = Counter()
    for s, cands in cls["candidates"].items():
        dmap = {x["mutant"]: x for x in pd_["systems"][s]["candidates"]}
        cnt = Counter()
        build_status = BUILD[s]
        for c in cands:
            mid = c["mutant"]
            d = dmap.get(mid, {})
            bc = d.get("verdict") or d.get("status", "not-run")
            sf = src_form.get(s, {}).get(mid)
            if sf is None:
                sf_compiled = "not-built"
                sf_verdict = "n/a"
            elif sf.get("status"):
                sf_compiled = "source-not-found"
                sf_verdict = "n/a"
            elif sf.get("compiled"):
                sf_compiled = "yes"
                sf_verdict = sf.get("verdict", "?")
            else:
                sf_compiled = "no"
                log = sf.get("compile_log", "")
                if "FunctionalInterface" in log:
                    sf_verdict = "compile-failed: functional interface (field form inapplicable)"
                elif "does not exist" in log and "import" in log:
                    sf_verdict = "compile-failed: unresolved import (target absent or out-of-module dep)"
                else:
                    sf_verdict = "compile-failed"
            # final status synthesizes the pair class and the executed forms
            v = c["d2_verdict"]
            if v.startswith("detected-A"):
                final = "detected-A"
                if sf_verdict in ("detected", "masked", "no-differential-finding"):
                    final += "+source-form-confirmed" if sf_verdict == "detected" else \
                             f"+source-form:{sf_verdict}"
            elif v == "invalid-already-present":
                final = "invalid-already-present"
            elif v == "executed-negative-not-a-violation":
                final = "executed-negative-not-a-violation"
                if sf_verdict == "masked":
                    final += "+source-form:masked"
            elif v == "not-reproducible":
                final = "not-reproducible"
                if sf_verdict.startswith("compile-failed: unresolved import"):
                    final += " (source compilation confirms the absent target)"
            else:
                final = v
            cnt[v] += 1
            tot[v] += 1
            rows.append("\t".join([s, mid, c["source_class"], c["target_class"],
                                   c["pair_class"], v, bc, sf_compiled,
                                   sf_verdict, final]))
        # per-system executed counts
        sf_run = src_form.get(s, {})
        compiled = sum(1 for x in sf_run.values() if x.get("compiled"))
        detected_sf = sum(1 for x in sf_run.values() if x.get("verdict") == "detected")
        summary[s] = {
            "build": build_status,
            "candidates": len(cands),
            "d2_counts": dict(cnt),
            "source_form": {
                "attempted": len(sf_run),
                "compiled": compiled,
                "detected": detected_sf,
                "masked": sum(1 for x in sf_run.values() if x.get("verdict") == "masked"),
                "no_differential": sum(1 for x in sf_run.values()
                                       if x.get("verdict") == "no-differential-finding"),
                "compile_failed": sum(1 for x in sf_run.values() if not x.get("compiled")),
            } if sf_run else None,
        }
    summary["_totals"] = {
        "candidates": 180,
        "d2_counts": dict(tot),
        "source_form_compiled": sum(summary[s]["source_form"]["compiled"]
                                     for s in BUILD if summary[s]["source_form"]),
        "source_form_detected": sum(summary[s]["source_form"]["detected"]
                                    for s in BUILD if summary[s]["source_form"]),
    }
    json.dump(summary, open(f"{ASRC}/e3b_d2_summary.json", "w"), indent=1)
    open(f"{ASRC}/e3b_d2_final.tsv", "w").write("\n".join(rows) + "\n")
    print("TOTALS:", dict(tot))
    for s in BUILD:
        print(f"  {s:16s} {summary[s]['d2_counts']} | src-form: {summary[s]['source_form']}")


if __name__ == "__main__":
    main()
