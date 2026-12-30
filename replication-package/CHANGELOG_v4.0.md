# Changelog - v4.0 (tier-a corroboration record; jenkins edge accounting)

## v4.0 - per-detection corroboration record, jenkins edge accounting

- `extension/analysis/tier_a_corroboration.json` - the per-detection
  constraint-corroboration record for all 14 Tier-A E3b-X detections,
  joined from the delivered audit and the independent two-agent constraint
  validation: 4 detections sit under independently-agreed constraints (the
  keycloak representations->services / representations->models pairs), 10
  under constraints the conservative build-structure validation contradicts
  - 7 because the module pair is deliberately imported in the real tree
  (keycloak models->services; axon modelling->commandhandling), 3 because no
  defensible basis for the recorded constraint exists (axon
  commandhandling<->eventhandling). The record states explicitly that the
  contradiction attaches to the permission of the module pair under the
  recorded operationalization - never to the existence of the
  engine-verified edge or the detection mechanics - so none of the ten is
  labeled a tool false positive, and that the two-agent validation is a
  computational corroboration layer, not the pre-registered three-assessor
  human contract validation (which remains designed, not executed).
- `extension/analysis/jenkins_edge_verification.json` - the per-candidate
  edge-verification accounting for all 45 jenkins source-form candidates:
  31 expected edges verified within the recorded module scope; each of the
  14 unverified carries its exact reason - 12 with an endpoint class outside
  the five recorded module packages (the root-package classes
  hudson.Launcher, hudson.FilePath, hudson.ExtensionPoint, hudson.Shell;
  unobservable in the module-scoped dependency model by construction) and
  the 2 invalid-already-present candidates (jenkins.model.Jenkins ->
  jenkins.model.JenkinsLocationConfiguration), for which the expected edge
  is not new by definition and the targeted single-file recompile's
  class-replacement step additionally removes the same-package target class
  (name-prefix collision). All 14 unverified are among the 35
  no-differential-finding or 10 masked verdicts, so no detection and no
  module-build-equivalence conclusion rests on an unverified edge; the
  per-candidate outcomes are identical in the released-artifact and
  built-module runs.
- `analysis/verify_corroboration.py` - 17 checks over the two new records
  (split 4/10 with the 7/3 contradiction breakdown; tier-B detected-b set
  equals the agreed set; jenkins 31/12/2 accounting with per-candidate
  cross-checks against the delivered runs). All pass.
- No existing record is modified or re-labeled; the new records are pure
  joins over delivered data. Manuscript v15 carries the corroboration split
  in the E3b-X results table itself and labels the E3b configuration family
  by execution status.
