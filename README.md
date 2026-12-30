# Architectural Violation Detection (AMB Study)

This repository hosts the research project behind the manuscript
**"An Empirical Study of Architectural Violation Detection: The Effects of
Rule Semantics, Finding Attribution, and Configuration Sensitivity"** by
Farid Feyzi (Department of Computer Engineering, University of Guilan, Rasht,
Iran; corresponding author: <feizi@guilan.ac.ir>).

The study is an oracle-validated mutation evaluation of two architecture
conformance tools (ArchUnit and jQAssistant) under controlled ground truth:
violations are injected into documented architecture contracts, proven by a
tool-independent source-level oracle, and every reported quantity is
regenerated from hash-pinned records. Its central findings concern the role
of rule semantics (recorded, contract-side, and SCC-closure cycle semantics),
finding attribution, and configuration sensitivity in measured tool behavior.

## Repository layout

| Path | Contents |
|------|----------|
| `paper/` | Editable LaTeX sources of the manuscript (`paper.tex`) and the supplementary material (`supplement.tex`), the shared preamble, section sources, figure sources, the bibliography, build instructions (`BUILD.md`), and the compiled PDFs. |
| `replication-package/` | The replication-package layer: the package `README.md`, the provenance matrix (`PROVENANCE.md`), changelogs, the analysis and verification scripts, and the E3b-X extension stratum (Java runners, executed records, and the per-candidate mutation patches with SHA-256 hashes). |

## What is and is not redistributed

The repository contains the manuscript sources, the compiled PDFs, and the
replication-package analysis and extension layers. It deliberately does
**not** redistribute the evaluated tools (ArchUnit, jQAssistant, the pinned
JDK/Maven toolchain) or the source trees of the analyzed subject systems;
their exact versions and pins are recorded in the package documentation
(`replication-package/README.md`) and in Appendix A of the supplementary
material.

## Building the paper

See `paper/BUILD.md`. In short, with [tectonic](https://tectonic-typesetting.github.io/):

```bash
cd paper
tectonic -X compile paper.tex
tectonic -X compile supplement.tex
```

## Verification entry points (run from the repository root)

```bash
python3 replication-package/analysis/verify_corroboration.py          # 17 checks
python3 replication-package/extension/analysis/verify_source_form.py  # 33 checks
```

Both scripts are pure joins and hash checks over the delivered records; no
engine run is required. The full package-level check suite (integrity,
paper values, external, expansion, and SCC checks) is documented in
`replication-package/README.md`.

## Records and provenance

`replication-package/PROVENANCE.md` classifies every manuscript result by its
evidence source (frozen record, model-evaluated record, or executed
extension). Appendix A of the supplementary material documents the freeze
manifests, the integrity-sweep protocol, and the executed records S0-S18.

## Citation

Farid Feyzi. *An Empirical Study of Architectural Violation Detection: The
Effects of Rule Semantics, Finding Attribution, and Configuration
Sensitivity.* 2026.
https://github.com/farid-feyzi/architectural-violation-detection

## License

Apache-2.0 for the pipeline code, the analysis scripts, and the generated
records (see `LICENSE` and Section 7 of `replication-package/README.md`;
the license default is the one proposed in the package documentation and
should be confirmed before formal archival deposit). Subject systems keep
their upstream licenses; the manuscript text is (c) the author.
