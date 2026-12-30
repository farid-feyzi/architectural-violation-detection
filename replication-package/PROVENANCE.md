# AMB replication package — result provenance matrix (v3.7)

This document states, for every result class in the manuscript, exactly which
evidence produces it: **original** files (frozen at v3.5, hash-pinned, every
pin verified byte-identical), **model-evaluated** records (quantities computed
from designs and recorded semantics rather than engine executions), or
**executed** runs (an engine actually ran on compiled code, at the recorded
versions, under the delivered or regenerated rules). Nothing in the package
is silently re-derived: every class below is checkable from the named files.

The v3.6 change log documented a delivery delta (2,246 of 3,852 pinned files
absent after a storage transition). **As of v3.7 every one of those files has
been restored byte-identically from the surviving frozen working tree of the
original pipeline, and `analysis/verify_integrity.py` again passes on all
pins (3,851 byte-identical + the self-referential S0 record, internally
consistent).** The delivery delta is closed; the frozen-core verification
(`analysis/verify_paper_values.py`, 60 checks) runs again in full.

## 1. Evidence classes

| Class | Meaning | Where to verify |
|---|---|---|
| **O** — original, executed | Produced by the frozen pipeline's engine executions; pinned at freeze; hash-verified | `environment/freeze_manifest.json` vs. files on disk (`analysis/verify_integrity.py`) |
| **O‑rec** — original record | Frozen record files (S0–S18, matching report), pinned, hash-verified | same |
| **M** — model-evaluated | Quantities computed from designs/recorded semantics without a tool execution | named records below |
| **X** — executed extension | Executed after the freeze, delivered in a declared extension stratum with its own runs and outputs | `artifact/extension/*` |

## 2. Manuscript results by source

| Manuscript quantity | Source | Class | Exact file(s) |
|---|---|---|---|
| E1 grid: 885 ArchUnit executions, C0–C3 configs, 52/52 mutants, 0/86 under C1, detection table `tab:grid` (E1 rows) | frozen grid run | **O** | `runs/findings.tsv`, `runs/executions.json`, `records/S3_grid.json` |
| E1 oracle validation 52/52; BC taxonomy; applicability | frozen oracle | **O‑rec** | `records/S1_validation.json`, `S2`, `S4` |
| E1 negative controls (S5) | frozen control run | **O‑rec** | `records/S5_controls.json` |
| E1 ASM cross-check 52/52 | frozen ASM run | **O‑rec** | `records/S6_asm_crosscheck.json` |
| E1 ablation decomposition (unique 6/2/7/2, residuals, `S4` inventory 680) | frozen | **O‑rec** | `records/S4_ablation.json` |
| AMIQ gates 9/9, ripple +8..+12 | frozen | **O‑rec** | `records/S10_amiq.json` |
| E1 second engine: native 229/229; 435 findings; 151/0/0/78; 66 valid under final semantics | recorded port output + semantics re-derivation | **O‑rec** (record) + **M** (the v3.1 correction is a re-derivation from the recorded output) | `records/S7_second_engine.json` |
| E1 second-engine re-execution under the delivered (direct-pair) rules: 40 states, 27/4/0/0 | executed, post-freeze | **X** | `runs/jqa_rerun/reports/*.xml`, `records/S18_audit_reexecution.json` |
| E1 second-engine SCC-closure re-execution: 54 states, cycles 37/37, C2 54/54, class Jaccard 1.000, 4/4 three-module states recovered | executed, this revision | **X** | `extension/jqa-scc/` (record: `analysis/scc_reexecution.json`) |
| Fresh E1 first-engine revalidation: fresh C2 = recorded on 52/52 states; cycles 37/37 | executed, this revision | **X** | `extension/jqa-scc/analysis/e1/` |
| E1 cycle census 3,808 two-module / 476 three-module SCCs | recomputed over the frozen dump | **M** (recomputation over O data) | `records/S18_audit_reexecution.json` |
| E2 corpus (34 mutants, sources) + oracle validation 34/34 | generated + validated under the frozen expansion protocol | **O** (sources pinned) / **O‑rec** (validation) | `runs/corpus/{event-driven-warehouse,modular-crm}`, `records/S13_expansion.json` |
| E2 grid outcomes (all 11 configurations × 34 mutants; e.g. C2 34/34, C1 0/34, single-family 17/11/12/5) | **model-evaluated** (computed from the design's rule semantics over the generated sources, Tarjan for cycles; no engine execution at record time) — **now executed-confirmed** at C2 34/34, C1 0/34, Cycles 11/11; the executed family-firing sets differ (20/34, co-firing undercount in the model) | **M** + **X** | `records/S13_expansion.json` (record) + `extension/jqa-scc/analysis/e2/` (executed) |
| E2 cross-engine 170 slots (jq side = family membership minus Cycles) | **model-evaluated** (family-level port model; the E2 rule files in `runs/jqa/rules/{event-driven-warehouse,modular-crm}` are non-functional stubs) — **now executed** with operationalized SCC rules: agreement on every executed configuration | **M** + **X** | `records/S13_expansion.json` + `extension/jqa-scc/analysis/e2/e2_two_engine.json` |
| E2 ASM agreement "34/34" | **by construction** (the value is recorded in S13; no ASM execution exists for E2 — no compiled E2 bytecode was produced at record time) | **M** | `records/S13_expansion.json` |
| Negative-control battery (150 controls; port FP 32/40; engine FP 0) | **model-evaluated** (the per-control engine outcomes are derived from the recorded port semantics and the recorded rule semantics; not executed per control) | **M** | `records/S14_negative_controls.json` |
| Cycle threshold sweep 48→4→1; per-rule ablation sweep | recomputed over O dumps + design | **M** over **O** | `records/S15_sweeps.json` |
| Statistics layer (exact tests, Holm, κ, Wilson, bootstrap, sign-flip) | computed over the frozen records | **M** over **O** | `records/S16_statistics.json` |
| Contract cross-validation 17/10/2; disposition robustness | second-pass record | **M** over **O** | `records/S17_revision_analyses.json` |
| E3a (OpenMRS, Syncope): 11 executed transfers, dispositions 38/520, detection 9/9, masked 2 | frozen external phase (source-injected, built, executed) | **O** / **O‑rec** | `records/S9_external.json` |
| E3b (Keycloak, Axon, Jenkins, Hibernate): 180 candidates, registers 612/348/773/431, detection 44/41/40/37 | **record-based** (designed violations at real class pairs; differential attribution against recorded baselines; registers are pattern-derived — established by executed analysis) | **O‑rec** (as records; the transfers themselves were never executed mutations) | `records/S13_expansion.json` |
| E3b-X executed extension: 176/180 anchors; executed baselines (1 SCC per system; layer findings 2/76/155/64); bytecode-form mutations; 14/14 evaluable detected; 19 invalid; 143 not evaluable | executed, v3.6 | **X** | `extension/` (Phases A–D) |
| Jenkins upstream build attempt | executed attempt, this revision; see outcome note in `extension/jqa-scc/build_attempt/` | **X** | `extension/jqa-scc/build_attempt/` |
| E3b-X source-form layer: 171/176 compiled; jenkins module-build equivalence (45/45, 31 edges verified, 35 no-differential, 10 masked, zero mismatches) | executed, v3.8/v3.9 | **X** | `extension/analysis/phase_d2_src/` (incl. `jenkins_source_results_built.json`, `jenkins_build_equivalence.json`) |
| E3b config family: C0/C1-generic executed (0 findings; per-system applicability census); single-family configurations derived and labeled (Layering 8/3/0/0, DIP 4/3/0/0, Cycles 4 keycloak — module-graph algebra, no independent engine run; Modularity structural N/A) | C0/C1 executed; single-family derived | **X** + **M** | `extension/analysis/e3b_config_c0_c1.json`, `e3b_config_family.json` |
| Tier-A corroboration split 4/10 (7 pair-permitted deliberate import, 3 no-defensible-basis; permission-level only, no tool false positive claimed) and Tier-B derived evaluation (4 detected-b, model-evaluated) | join of the delivered audit with the two-agent build-structure validation | **M** over **X** | `extension/analysis/tier_a_corroboration.json`, `tier_b_evaluation.json`, `e3b_operationalization_audit.tsv` |
| Jenkins 31/45 edge accounting (12 endpoint outside recorded module scope; 2 invalid-already-present with the name-prefix replacement artifact); no detection rests on an unverified edge | join over the executed jenkins runs | **M** over **X** | `extension/analysis/jenkins_edge_verification.json` |

## 3. What changed in v3.7

1. **The v3.6 delivery delta is closed** — all 2,246 absent pinned files
   restored byte-identically; full integrity PASS; the 60-check frozen-core
   verification runs again.
2. **The second-engine cycle rules now implement the full SCC closure** and
   have been executed on both engines over E1 and E2 (Section 2 above).
3. The README's standing caveat about the delivered (v3.1) rules remains
   accurate for those historical files; the SCC-closure rules are delivered
   as the new stratum.
4. The E2 execution-status wording everywhere follows this matrix: E2 grid
   quantities are model-evaluated records with an executed re-validation at
   C2/C1/Cycles; no E2 engine-execution claim predates the v3.7 stratum.

## 4. Verification entry points (clean environment)

```bash
python3 analysis/verify_integrity.py          # all 3,852 pins (PASS after the v3.7 restoration)
python3 analysis/verify_paper_values.py      # 60 frozen-core checks
python3 analysis/verify_delivery_v3.6.py     # delivery-aware check (now: 0 missing)
python3 analysis/verify_external_values.py   # 27 external/extension checks
python3 analysis/verify_expansion.py         # 32 record-level expansion checks
python3 analysis/verify_scc_values.py        # v3.7: SCC stratum checks
python3 analysis/verify_corroboration.py    # v4.0: tier-A split + jenkins edge accounting
```
