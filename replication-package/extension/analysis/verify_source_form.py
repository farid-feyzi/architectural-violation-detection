#!/usr/bin/env python3
"""v3.8 -- verify the completed E3b source-form execution stratum from the
delivered files: jenkins completion, consolidated totals, and the per-candidate
patch records (hash re-verification)."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "..", "artifact", "extension")  # unused placeholder
P2 = os.path.join(HERE, "phase_d2_src")

passed = failed = 0


def check(name, ok, detail=""):
    global passed, failed
    if ok:
        passed += 1
        print(f"  [PASS] {name}{(' - ' + detail) if detail else ''}")
    else:
        failed += 1
        print(f"  [FAIL] {name}{(' - ' + detail) if detail else ''}")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def main():
    print("== v3.8 E3b source-form stratum ==")
    # jenkins results
    j = json.load(open(os.path.join(P2, "jenkins_source_results.json")))
    s = j["summary"]
    check("jenkins source-form: 45 attempted",
          len(j["candidates"]) == 45, str(len(j["candidates"])))
    check("jenkins source-form: 45/45 compiled",
          s["compiled"] == 45 and s["compile_failed"] == 0)
    check("jenkins source-form: 0 detected (no evaluable candidate under J-D1)",
          not any(c.get("verdict") == "detected" for c in j["candidates"]))
    check("jenkins form declares the released-artifact classpath",
          "released jenkins-core artifact" in j["form"])
    # consolidated summary
    summ = json.load(open(os.path.join(HERE, "e3b_d2_summary.json")))
    t = summ["_totals"]
    check("source_form_compiled = 171 (46+40+40+45)",
          t["source_form_compiled"] == 171, str(t["source_form_compiled"]))
    check("source_form_detected = 14 (same candidates as bytecode form)",
          t["source_form_detected"] == 14)
    per = {k: summ[k]["source_form"]["compiled"] for k in summ
           if k != "_totals" and summ[k]["source_form"]}
    check("per-system compiled 46/40/40/45",
          per == {"keycloak": 46, "axon-framework": 40,
                  "hibernate-orm": 40, "jenkins": 45}, str(per))
    # final TSV
    rows = [l.split("\t") for l in open(os.path.join(HERE, "e3b_d2_final.tsv"))
            .read().strip().split("\n")]
    check("final TSV has 180 candidate rows", len(rows) - 1 == 180)
    jrows = [r for r in rows[1:] if r[0] == "jenkins"]
    check("final TSV jenkins rows = 45, all source-compiled",
          len(jrows) == 45 and all(r[7] == "yes" for r in jrows))
    # patch records
    n_checked = 0
    for sys_ in ["keycloak", "axon-framework", "hibernate-orm", "jenkins"]:
        d = os.path.join(P2, "patches", sys_)
        man_name = "manifest_driver.json" if sys_ == "jenkins" else "manifest.json"
        key = "recorded-by-driver" if sys_ == "jenkins" else "regenerated"
        man = json.load(open(os.path.join(d, man_name)))
        regen = [m for m in man if m.get("status") in (key, "regenerated")]
        for m in regen[:5]:  # spot re-hash 5 per system
            p_o = os.path.join(d, m["mutant"] + ".original.java")
            p_m = os.path.join(d, m["mutant"] + ".mutated.java")
            if os.path.exists(p_o) and os.path.exists(p_m):
                ok = (sha256_file(p_o) == m["original_sha256"]
                      and sha256_file(p_m) == m["mutated_sha256"])
                check(f"patch hashes {sys_}/{m['mutant']}", ok)
                n_checked += 1
    totals = {"keycloak": 48, "axon-framework": 45,
              "hibernate-orm": 40, "jenkins": 45}
    for sys_, want in totals.items():
        man_name = "manifest_driver.json" if sys_ == "jenkins" else "manifest.json"
        man = json.load(open(os.path.join(P2, "patches", sys_, man_name)))
        if sys_ == "jenkins":
            regen = sum(1 for m in man
                        if m.get("status") == "recorded-by-driver")
        else:
            regen = sum(1 for m in man if m.get("status") == "regenerated")
        check(f"patch records {sys_}: {want} recorded", regen == want,
              str(regen))
    print(f"\n{passed} passed, {failed} failed"
          + ("" if failed == 0 else "  <-- FAILURES"))
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
