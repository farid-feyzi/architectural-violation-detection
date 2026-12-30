# AMB Replication Package

Replication package for the manuscript *"An Empirical Investigation of the
Detection Reliability, Finding Attribution, and Configuration Sensitivity of
Software Architecture Conformance Tools through Oracle-Validated Mutation
Testing"* (the AMB study). This package contains the complete frozen pipeline,
the corpus, the architecture contracts, every raw execution record, and the
analysis scripts that regenerate each value reported in the paper from those
records.

> **v3.7 audit-round revision.** Two standing gaps are closed. (1) The
> v3.6 delivery delta is repaired: all 2,246 files lost in the storage
> transition were restored byte-identically from the surviving frozen working
> tree, and the full integrity sweep passes again. (2) The second engine's
> cycle rules now implement the full SCC closure and have been executed on
> both engines over the frozen core and the expansion corpus
> (`extension/jqa-scc/`; cycle agreement 37/37 and 11/11, class-level
> attribution identical). `PROVENANCE.md` classifies every manuscript result
> by its evidence source. Verification entry points:
>
> ```bash
> python3 analysis/verify_integrity.py        # all 3,852 pins (PASS after restoration)
> python3 analysis/verify_paper_values.py     # 60 frozen-core checks (PASS)
> python3 analysis/verify_delivery_v3.6.py   # delivery-aware check (0 missing)
> python3 analysis/verify_external_values.py # external + extension checks (27/27)
> python3 analysis/verify_expansion.py        # record-level expansion checks (32/32)
> python3 analysis/verify_scc_values.py       # v3.7 SCC stratum checks (29/29)
python3 extension/analysis/verify_source_form.py  # v3.8 E3b source-form stratum (33/33)
> ```

## 1. Package structure

```
AMB-Replication-Package/
├── README.md                  this file
├── LICENSE                    Apache-2.0 (code and data; see §7)
├── environment/
│   ├── ENVIRONMENT.md         pinned toolchains and runtime environment
│   ├── freeze_manifest.json   SHA-256 pins for all 6,455 frozen files
│   └── package_metadata.json  sweep protocol, negative control, system/tool pins
├── artifact/                  THE RUNNABLE PIPELINE ROOT (hash-pinned; do not edit)
│   ├── gen_*.py, run_*.py     pipeline scripts (generation, execution, records)
│   ├── harness/               the ArchUnit/ASM Java harness (sources)
│   ├── oracle_pkg/            the source-level oracle (independent of the tools)
│   ├── env/                    pinned JDK 21.0.13.1+2, Maven 3.9.9, jQAssistant CLI 2.9.1
│   ├── extension/            v3.6: executed four-system E3b extension (scripts,
│   │                         Java runners, Phase A--D outputs, traceability dataset)
│   ├── systems/               synthetic baselines (layered-bank, hexagonal-orders)
│   ├── manifests/             architecture contracts + frozen selection spec
│   ├── runs/
│   │   ├── corpus/            mutant source trees, per system (52 frozen + 11 external)
│   │   ├── amiq/              the frozen AMIQ suite (impact stratum)
│   │   ├── jqa/               ported rule sets for the second engine (see §4 caveat)
│   │   ├── jqa_rerun/        S18 audit re-execution run reports (40 XML)
│   │   ├── findings.tsv       finding-level dump, all configurations (4,745 rows)
│   │   └── executions.json    per-execution log of the grid runner (885 rows)
│   └── records/               S0-S18: the frozen primary records (see §4)
├── analysis/                  analysis layer (this is where you start)
│   ├── verify_integrity.py    re-hash all pinned files (run this first)
│   ├── generate_results.py    regenerate every principal value from the records
│   ├── verify_paper_values.py assert the manuscript's headline numbers (40 checks)
│   └── explanatory_analyses.py  the four explanatory decompositions
└── results/                   generated outputs (regenerate with the scripts above)
```

The runnable pipeline keeps its flat layout under `artifact/` because the
pipeline scripts are hash-pinned in the freeze manifest and must not be
edited; the conceptual mapping to a classic replication layout is:
corpus = `artifact/systems` + `artifact/runs/corpus`;
contracts = `artifact/manifests`;
raw runs = `artifact/records` + `artifact/runs/{findings.tsv,executions.json}`;
source = `artifact/*.py` + `artifact/harness` + `artifact/oracle_pkg`.

## 2. Requirements

Everything needed to run the pipeline is included under `artifact/env/`
(pinned JDK 21.0.13.1+2, Maven 3.9.9, jQAssistant CLI 2.9.1 with embedded
Neo4j 5.26.20). Python 3 (stdlib only) is required for the analysis layer.
Tool versions and pins are listed in `environment/ENVIRONMENT.md`.

One step needs network access on a from-scratch rebuild: restoring the
spring-petclinic baseline from its pinned upstream head `3be767b4`
(Maven dependencies are cached repository-locally during the original runs;
each of the 12 petclinic mutant trees under `artifact/runs/corpus/spring-petclinic/`
also contains the full baseline plus exactly one edit, so the frozen corpus
itself is self-contained).

## 3. First steps (verification before reproduction)

```bash
python3 analysis/verify_integrity.py
python3 analysis/verify_paper_values.py
```

`verify_integrity.py` re-hashes all 6,455 pinned files. One structural
property is expected and reported explicitly: `records/S0_freeze.json` embeds
the freeze manifest and the final sweep results, so its recorded pin is the
pre-embedding snapshot; the script verifies the embedded manifest instead
(all other 6,454 files are strictly hash-verified). Expected output: PASS.

`verify_paper_values.py` independently recomputes the manuscript's 40 headline
numbers from the records. Expected output: 40/40 checks passed.

## 4. The records (S0-S10)

Each record is a JSON file under `artifact/records/`:

| Record | Contents |
|---|---|
| S0 | freeze manifest, integrity sweep, negative control |
| S1 | per-mutant oracle validation (52 rows: violated rule, offending dependency, proof, BC class) |
| S2 | operator-by-system applicability matrix (incl. MOD-02 not-applicable justifications) |
| S3 | the full configuration grid with per-mutant rows; C1/C2/C3 definitions |
| S4 | ablation: unique contributions, removal residuals, finding inventory (680) and taxonomy, C3-M greedy log |
| S5 | controls (executed reduced negative control; designed-not-executed batteries) |
| S6 | ASM cross-check (52/52 per-mutant verdict comparisons) |
| S7 | second engine: per-slot records, four-cell 151/0/0/78, finding inventory 435 |
| S9 | external systems: contracts, dispositions (38 / 520), mutants, ArchUnit C2 outcomes, ASM |
| S10 | AMIQ: nine gate records, per-side indicators |
| S12 | regenerated corpus and execution accounting (v3.1; supersedes the v2 records) |
| S13 | expansion: 277-candidate corpus, E2 grid, cross-engine 399 slots, E3 transfers, sweeps-adjacent grids |
| S14 | negative-control battery (150 controls; per-family port behavior) |
| S15 | cycle threshold sweep (48/4/1) and per-rule ablation |
| S16 | statistics: exact tests, Holm correction, kappa, Wilson intervals, bootstrap |
| S17 | revision analyses: three detection estimands, contract cross-validation (17/10/2; 1,594/953/175) |
| S18 | audit and re-execution: corrected cycle census (3,808/476), admission sensitivity, genuine second-engine re-execution (40 states, 27/4/0/0) |
| (S8, S11) | designed-not-executed studies (extraction quality, legacy replication) and the pilot record are documented inside S5/S8/S11 notes and the paper's Appendix A |

**Caveat on the delivered jQAssistant rule files (v3.4).** The regenerated
contract-faithful rule files under `runs/jqa/rules/` implement the
modular-cycle check as a *direct two-module* edge test (forward and backward
edges between a pair of module prefixes). They do **not** implement the
transitive SCC closure that the contract semantics require. The S18 audit
re-execution demonstrates the gap empirically: over the 40 compilable
frozen-core states, the delivered rules detect 27 of the 31 cycle-bearing
states, and the four misses are exactly the states closing three-module
cycles (application -> domain -> shared -> application). The comment blocks
inside those rule files still assert, from the flawed v3.1 census, that all
frozen-core cycle findings are two-module; the correct census is 3,808
two-module and 476 three-module SCCs (S18). The rule files are kept
byte-identical to what the re-execution ran, so the stale comment is
documented here rather than edited in place. The SCC closure HAS NOW BEEN
implemented and executed (v3.7): see `extension/jqa-scc/` and its README ---
with SCC-faithful rules on both engines, cycle agreement is complete
(37/37 frozen-core cycle states, 11/11 expansion cycle states) and the
class-level attribution is identical (Jaccard 1.000).

## 5. Reproducing the pipeline (from scratch)

Run from `artifact/`, in this order (each script is idempotent and prints its
own record output):

```bash
cd artifact
python3 gen_systems.py          # synthesize the two synthetic baselines
python3 gen_manifests.py        # architecture contracts (from the designs)
python3 gen_corpus.py            # mutation corpus + oracle validation (S1)
python3 gen_archunit_rules.py    # C1/C2/C3 rule sets
python3 run_grid.py              # the 663-execution ArchUnit grid (S3)
python3 gen_s4.py                # ablation decomposition (S4)
python3 run_asm_crosscheck.py    # bytecode-level cross-check (S6)
python3 gen_amiq.py              # AMIQ gates (S10)
python3 gen_jqa_rules.py         # ported rules for the second engine
python3 run_jqa.py               # jQAssistant evaluation (S7)
python3 gen_external.py          # external corpora: Syncope + OpenMRS (S9)
python3 run_external_tools.py    # external ArchUnit C2 + ASM outcomes (S9)
python3 gen_matching_report.py   # cross-record consistency report
```

Full grid re-execution is compute-intensive (Java compilation + 940 tool
executions + 297 recorded second-engine protocol cells). The analysis layer reproduces
every reported value without re-running the pipeline.

## 6. Regenerating the paper's values

```bash
python3 analysis/generate_results.py      # -> results/principal_values.md + CSVs
python3 analysis/explanatory_analyses.py  # -> results/explanatory_analyses.txt
```

These scripts encode, among others: the configuration grid (0/52 to 52/52),
the ablation decomposition (unique 6/2/7/2 + 35 multi-family; primary loss
18/21/9/4; secondary rescue 12/19/2/2; residuals 46/50/45/50; lost findings
41/612/23/4), the cross-engine four-cell decomposition (151 = 52+41+37+17+4;
78 = 11+15+16+36), the finding inventories (680 and 435 = 113+116+206), the
adjudication sensitivity (53/680 vs 105/680), the external outcomes
(Syncope 6/6; OpenMRS 3+2+0; dispositions 38 and 520 = M1 14 + M2 23 + M3 483),
and the AMIQ gates (9/9, ripple +8 to +12).

## 7. License

Apache-2.0 for the pipeline code, the analysis scripts, and the generated
records (see `LICENSE`). The corpus systems keep their upstream licenses
(spring-petclinic Apache-2.0; OpenMRS MPL-1.1; Apache Syncope Apache-2.0);
license texts are recorded with each system pin in the freeze manifests.
**Note for authors:** the license choice is a proposed default and should be
confirmed before public deposit.

## 8. Archival deposit (pending author action)

The package is deposition-ready. Before submission: upload to Zenodo (or an
equivalent archival repository), obtain the DOI, and insert it in the
manuscript's Appendix A.2. `artifact/env/` (about 500 MB) can be excluded
from the deposit if size matters - every component is version-pinned in
`environment/ENVIRONMENT.md` with its origin.
