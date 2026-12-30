# Architectural Violation Detection (AMB Study)

This repository contains the replication package and experimental artifacts for the research project behind the manuscript:

**An Empirical Study of Architectural Violation Detection: The Effects of Rule Semantics, Finding Attribution, and Configuration Sensitivity**

**Author:** Farid Feyzi  
Department of Computer Engineering, University of Guilan, Rasht, Iran  
**Corresponding author:** [feizi@guilan.ac.ir](mailto:feizi@guilan.ac.ir)

## Overview

This study presents an oracle-validated mutation-based evaluation of two Java architecture-conformance tools: [ArchUnit](https://www.archunit.org/) and [jQAssistant](https://jqassistant.org/).

The evaluation uses controlled, contract-relative ground truth. Architectural violations are assessed against documented architecture contracts using a tool-independent source-level oracle. An independent bytecode-level extraction provides an additional cross-check for the frozen-core results.

The study investigates three central aspects of architecture-conformance evaluation:

- **Rule semantics:** how the operational meaning of architectural rules affects detection and cross-engine agreement.
- **Finding attribution:** whether reported findings can be linked to the specific architectural violations being evaluated.
- **Configuration sensitivity:** how detection results change when rule configurations and rule-family compositions vary.

The study covers eleven Java systems across distinct evidence levels. These include executed mutation experiments, model-evaluated expansion records, and record-based transfers to external systems. The E3b-X extension adds executed anchor verification, engine baselines, and bytecode- and source-form mutation checks for four record-based systems.

The evidence boundaries are explicit throughout the package. Executed results, model-evaluated records, record-based candidates, and derived analyses are distinguished rather than treated as equivalent forms of evidence.

## Repository structure

| Path | Contents |
|---|---|
| `replication-package/README.md` | Replication-package documentation, setup information, protocols, and verification instructions. |
| `replication-package/PROVENANCE.md` | Provenance matrix linking reported results to their underlying evidence sources and execution status. |
| `replication-package/CHANGELOG.md` | Package history and documented revisions. |
| `replication-package/analysis/` | Analysis scripts, package-level verification utilities, and corroboration checks. |
| `replication-package/extension/` | The E3b-X executed extension, including Java runners, execution records, mutation patches, and related analysis scripts. |

The extension includes per-candidate mutation patches and SHA-256 hashes to support traceability and integrity checks.

## Scope of redistribution

This repository provides the replication-package documentation, analysis and verification scripts, experimental records, and the delivered E3b-X extension.

It does **not** redistribute:

- The evaluated tools, ArchUnit and jQAssistant.
- The pinned JDK and Maven toolchains.
- The source trees of the analyzed subject systems.

The exact versions, source revisions, and relevant environment details are documented in `replication-package/README.md` and the supplementary artifact records. Users must obtain the subject systems and external tools from their respective upstream sources.

## Verification

The following verification scripts can be run from the repository root:

```bash
python3 replication-package/analysis/verify_corroboration.py
```

Runs 17 checks over the delivered corroboration records.

```bash
python3 replication-package/extension/analysis/verify_source_form.py
```

Runs 33 checks over the source-form mutation records and associated hashes.

Both scripts perform deterministic checks and joins over the delivered records. They do not execute ArchUnit, jQAssistant, or rebuild the subject systems.

The broader package-verification suite covers:

- Artifact integrity and SHA-256 manifest checks.
- Manuscript-value consistency.
- External-system records.
- Expansion-grid records.
- SCC and cycle-analysis records.

Instructions for the complete verification suite are provided in `replication-package/README.md`.

## Evidence and provenance

The study distinguishes between three broad evidence sources:

- **Frozen and executed records:** results obtained from the executed experimental protocol.
- **Model-evaluated records:** outcomes evaluated under the documented expansion protocol rather than executed as a complete tool grid at record time.
- **Executed extensions:** additional experiments and checks performed after the original record-based transfer phase, including E3b-X.

The `replication-package/PROVENANCE.md` file maps the manuscript's reported results to their evidence sources and execution status.

The supplementary artifact records document the freeze manifests, integrity-verification protocol, and execution records S0–S18. These records are intended to make the origin and status of each reported result traceable.

## Citation

When using this repository, its data, or its experimental results, please cite the associated study:

Farid Feyzi. *An Empirical Study of Architectural Violation Detection: The Effects of Rule Semantics, Finding Attribution, and Configuration Sensitivity.* 2026.

Repository: https://github.com/farid-feyzi/architectural-violation-detection

## License

The pipeline code, analysis scripts, and generated records are intended to be distributed under the Apache License 2.0, subject to the scope and conditions stated in the repository's `LICENSE` file.

The analyzed subject systems remain subject to their respective upstream licenses. The license of third-party tools and dependencies is not changed by this repository.

Before archival publication or formal citation, confirm that the license file and the stated scope cover all redistributed materials.
