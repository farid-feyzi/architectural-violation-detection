# Changelog - v3.9 (jenkins build closed; config family; operationalization audit)


## v3.9 - jenkins build closed, configuration family, operationalization audit

- `extension/builds/jenkins_build_success.log` + `jenkins_pom_build_only.xml` -
  **the jenkins core-module build now succeeds** (29 s, 11,887 class files).
  The earlier exit-137 failure is preserved in `builds/jenkins.log`; the
  success used a build-only pom adaptation (in-process javac instead of the
  upstream forked compiler) and repair of two corrupted zero-byte POM cache
  entries left by the OOM-killed attempt. No source file is modified.
- `extension/analysis/phase_d2_src/jenkins_source_results_built.json` +
  `jenkins_build_equivalence.json` - the full 45-candidate jenkins source-form
  execution repeated against the **built module classes**: identical
  per-candidate outcomes (45/45 compiled, 31 edges verified, 35
  no-differential, 10 masked; zero mismatches) - module-build equivalence
  verified. The delivered `jenkins_source_results.json` (released-artifact
  classpath) is retained unchanged alongside it.
- `extension/analysis/e3b_config_c0_c1.json` + `e3b_config_family.json` -
  the declared **E3b configuration family**: C0 (executed; 0 findings) and
  C1-generic (executed; 0 findings on keycloak/axon/jenkins - the convention
  patterns are vacuous there; hibernate's baseline carries 5 convention
  findings over 292 pattern classes) plus the derived single-family
  configurations (Layering-only 8/3/0/0 detected; DIP-only 4/3/0/0; Cycles-
  only: 4 keycloak candidates create or extend a module cycle, all others
  masked in the already-cyclic modules or n/a) and the structural N/A
  (Modularity-only). Derived quantities are labeled derived, never executed.
- `extension/analysis/e3b_operationalization_audit.tsv` +
  `tier_b_evaluation.json` - the **per-candidate rule-operationalization
  audit** of all 180 E3b candidates: the exact blocking reason for each of
  the 143 non-evaluable candidates (24 structural intra-module, 44 allowed by
  the documented architecture, 56 covered by no recorded constraint, 19 with
  no defensible constraint), joined with the independent two-agent constraint
  validation. Outcome: no additional candidate becomes evaluable; the 6
  agent-agreed forbidden pairs cover only the 4 already-detected
  representations->* candidates. Of the 14 Tier-A detections, 4 sit under
  independently-agreed constraints; the other 10 sit under constraints that
  the independent build-structure validation contradicts (deliberate imports
  / no defensible basis) - disclosed as a standing caveat on the Tier-A
  operationalizations.
- Verification entry points updated accordingly.
