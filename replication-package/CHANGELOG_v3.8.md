# Changelog - v3.8 (E3b source-form stratum completed)


## v3.8 - E3b source-form stratum completed

- `extension/analysis/phase_d2_src/jenkins_source_results.json` - the jenkins
  source-form execution, completing the four-system source-form layer. The
  jenkins core-module build failed in the study environment (exit 137, see the
  build-attempt record); the source-form execution therefore compiles each
  mutated file against the **pinned released jenkins-core 2.440.3 artifact**
  (the same bytecode artifact the executed baseline used) and its
  Maven-resolved dependency classpath. Executed results: 45/45 candidates
  compiled, 31/45 new edges verified in the recorded module scope, 10 masked,
  35 no-differential-finding, 0 detected (no jenkins candidate is evaluable
  under the single operationalized constraint J-D1) - consistent with the
  delivered D2 classification. Module-build equivalence is NOT verified for
  jenkins (declared limitation).
- `extension/analysis/phase_d2_src/patches/` - per-candidate mutation patch
  records (directive-style provenance): for each of the 178 candidates whose
  source file exists at its pinned tag, the original file, the mutated file
  (the exact form-M1 edit used by the executed runs), a unified diff, and
  SHA-256 hashes, plus a per-system manifest. The keycloak/axon/hibernate
  patches are deterministic regenerations from the pinned sources by the
  same algorithm as the executed runs (the original executions compiled from
  temporary copies that were not retained); the jenkins patches were recorded
  by the executing driver itself.
- `extension/analysis/e3b_d2_summary.json` / `e3b_d2_final.tsv` - regenerated
  with the jenkins column: source-form totals are now **171 of the 176
  reproducible anchors compiled** (keycloak 46, axon 40, hibernate 40,
  jenkins 45; 5 compile-failed, 4 not-reproducible), with the **same 14
  detections confirmed in source form** as under the bytecode form.
- `extension/tools/AmbSourceRunnerJenkins.java` - the jenkins driver
  (protocol-identical to AmbSourceRunner; released-artifact classpath).
- `extension/scripts/jenkins_stage.py`, `regen_mutation_patches.py` - the
  staging and patch-regeneration scripts (raw fetch at pinned tags; the four
  tag->commit pins re-verified via `git ls-remote`).
- `extension/analysis/verify_source_form.py` - stratum verification
  (jenkins results, consolidated totals, patch-manifest hash re-checks).
- Upstream event recorded: the Axon Framework repository moved from the
  `AxonFramework` organization to **`AxonIQ/AxonFramework`** (December 2025).
  The recorded pin `a5ef2c040fea2c29b7a175a8f8f6da413ddccb8d` resolves
  identically at the new location (re-verified via
  `git ls-remote refs/tags/axon-4.10.3^{}`); source provenance is unaffected.
- Unchanged: all historical records, the D2 classification, the bytecode-form
  results, and the build-attempt records are byte-identical to v3.7; the
  jenkins build remains a documented FAILED attempt (no re-labeling).
