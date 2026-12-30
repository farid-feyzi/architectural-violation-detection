#!/usr/bin/env python3
"""v4.0 -- verify the Tier-A corroboration split and the jenkins edge
accounting against the delivered records (no engine run; pure joins)."""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AN = os.path.join(HERE, "..", "extension", "analysis")
P2 = os.path.join(AN, "phase_d2_src")
passed = failed = 0


def check(name, ok, detail=""):
    global passed, failed
    if ok:
        passed += 1
        print(f"  [PASS] {name}{(' - ' + detail) if detail else ''}")
    else:
        failed += 1
        print(f"  [FAIL] {name}{(' - ' + detail) if detail else ''}")


ta = json.load(open(os.path.join(AN, "tier_a_corroboration.json")))
je = json.load(open(os.path.join(AN, "jenkins_edge_verification.json")))
audit = list(csv.DictReader(open(os.path.join(AN,
    "e3b_operationalization_audit.tsv")), delimiter="\t"))
det = [r for r in audit if r["d2_verdict"] == "detected-A:detected"]
res = json.load(open(os.path.join(P2,
    "jenkins_source_results_built.json")))

# Tier-A split
check("14 tier-A detections in audit", len(det) == 14, str(len(det)))
check("corroboration record has 14 rows", len(ta["per_detection"]) == 14)
s = ta["summary"]
check("split is 4 agreed / 10 contradicted",
      (s["under_independently_agreed_constraints"],
       s["under_contradicted_constraints"]) == (4, 10))
check("contradiction breakdown 7 permitted / 3 no-basis",
      (s["contradiction_breakdown"]["pair_permitted_deliberate_import"],
       s["contradiction_breakdown"]["no_defensible_basis"]) == (7, 3))
agreed_rows = [x for x in ta["per_detection"]
               if x["corroboration"] == "independently-agreed"]
check("all 4 agreed rows are keycloak representations pairs",
      all(x["system"] == "keycloak"
          and x["pair"].startswith("org.keycloak.representations|")
          for x in agreed_rows) and len(agreed_rows) == 4)
contra = [x for x in ta["per_detection"]
          if x["corroboration"] != "independently-agreed"]
check("every contradicted row carries a contradiction record",
      all("contradiction" in x and "class" in x["contradiction"]
          for x in contra))
check("contradiction classes are permission-level only",
      {x["contradiction"]["class"] for x in contra}
      <= {"pair-permitted-deliberate-import", "no-defensible-basis"})
check("record states the not-a-false-positive reading",
      "false positive" in ta["interpretation"])
check("record states the three-assessor distinction",
      "three-assessor" in ta["distinction"])
# consistency with the tier-B evaluation (delivered, unmodified)
tb = json.load(open(os.path.join(AN, "tier_b_evaluation.json")))
tb_det = {c["mutant"] for c in tb["candidates"]}
check("tier-B detected-b set equals the agreed set",
      tb_det == {x["mutant"] for x in agreed_rows}, str(sorted(tb_det)))

# Jenkins edge accounting
summ = je["summary"]
check("jenkins 45 candidates, 45 compiled, 31 verified",
      (summ["candidates"], summ["compiled"],
       summ["edge_verified_in_recorded_module_scope"]) == (45, 45, 31))
check("unverified split 12 out-of-scope + 2 invalid",
      (summ["unverified_endpoint_outside_recorded_module_scope"],
       summ["unverified_invalid_already_present"]) == (12, 2))
check("unverified verdicts are 10 no-diff + 4 masked",
      (summ["verdicts_of_unverified"]["no-differential-finding"],
       summ["verdicts_of_unverified"]["masked"]) == (10, 4))
built = {c["mutant"]: c for c in res["candidates"]}
mism = [x["mutant"] for x in je["per_candidate"]
        if built[x["mutant"]]["new_edge_verified"] != x["new_edge_verified"]
        or built[x["mutant"]]["verdict"] != x["verdict"]]
check("per-candidate rows match the built-module run", not mism, str(mism))
check("every unverified row carries a reason",
      all(x["unverified_reason"] for x in je["per_candidate"]
          if not x["new_edge_verified"]))
check("no verified row carries a reason",
      not any(x["unverified_reason"] for x in je["per_candidate"]
              if x["new_edge_verified"]))
check("all rows identical across the two jenkins runs",
      all(x["identical_in_released_artifact_run"]
          for x in je["per_candidate"]))

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
