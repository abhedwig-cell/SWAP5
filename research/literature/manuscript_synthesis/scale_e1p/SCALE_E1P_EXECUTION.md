# SCALE-E1P production-interface follow-up

Research branch only. No canonical F-GC49 acceptance rule, model or workflow is modified. Read the preregistration and matrix in this directory before running. The E1P designation preserves the pre-existing broader E2 experiment in the PUB-SG scientific contract.

## Frozen implementation supplement (before numerical execution)

* The canonical F-GC49D application context, registry, typed head materializer, C ABI, Python application service and prepared MF6 session are the production route. The research fixture constructs one confined cell with 1:1 or N:1 SWAP topology using the exact E1 constitutive parameters. It does not claim to qualify the full production bootstrap; the registry optional history policy remains disabled by its existing default in this fixed-budget fixture. A separate bootstrap-policy observation is needed before extrapolating.
* Predictor initialisation: real prescribed-qbot mode-2 candidate probes at -0.0001, 0, +0.0001 cm/day from the immutable hydrostatic origin; materialize physical lower-face heads and use the centred slope in the existing predictor composer, with centred-FD lineage. This supersedes the preregistration's unspecified numerical seed with a measured, frozen method. No candidate publication. Production correctors request the canonical accepted-trajectory tangent as appropriate; the independent head oracle does not require the tangent.
* The independent groundwater relation is measured from three fresh native constant-WEL runs at -1e-9, 0, +1e-9 m/s. Its analytic confined-cell slope dq/dH is C/(0.5*86400) per second; the outer/inner head controls are 1e-14/1e-15 m, and the 4.32e-11 m3/day stopping criterion converts to 5e-16 m/s on this unit area. Actual residuals, native budgets and binary API identity are still separately required; analytic reasoning is not a pass. At the independent root another fresh WEL solve must confirm the head.
* The 4- and 32-node grids are generated from the same existing support stub. This is a fixed synthetic geometry, not an actual profile-input application. The two grids and their ordered module closure are hashed; the canonical support source is unchanged.
* The 8 D1 primary cases and 6 D1 controls execute in isolated processes, first at O0, then O2. All rows retain refusal receipts. Exact agreement (excluding timings) is an exploratory hold-for-review condition before refinement, not a new canonical acceptance threshold. The user-facing response reports any disagreement, no automatic tolerance relaxation. Full phase retains D0/D1/D2 and the same controls.
* Signed uptake, storage and head effects are compared in absolute units. The D0/D1 and D1/D2 differences are local refinement sensitivity, not proven error bounds. The legacy 0.37 to 0.70 percent is a comparison, never a gate.

## Codex execution task

1. Checkout only branch `work/pub-sg-scale-e1p-production-interface`. Inspect the pinned baseline and historical source hashes in the preregistration; verify the branch delta is exclusively research fixtures/workflow/docs. Do not edit canonical drivers, gates, thresholds or accepted work-unit statuses.
2. Run the existing owner tests only as selected by impact, without changes. Provide gfortran, Python, NumPy, FloPy/XMI versions pinned by the existing F-GC49D CI, and MF6 6.8.0 with the checked archive hash. Run the D1 pilot:

   ```bash
   SCALE_E1P_PHASE=pilot SCALE_E1P_OUTPUT=/absolute/new/evidence/pilot \
     bash tests/fgc/scale_e1p/run_scale_e1p.sh
   ```

3. Inspect compiler/link closure, requested/effective configuration (including no automatic temporal-budget overwrite), rejected candidates, the entire raw case JSON, independent endpoints, native MF6 and SWAP balances, API package agreement, topology, exactly-once publication, and O0/O2 comparison. Verify homogeneous N:1 vs 1:1 and zero-exchange controls; repeat the pilot in a new directory/process to test repeatability. If any case refuses, retain its evidence and diagnose it. A technical or numerical failure is not an aggregation error. No D0/D2 before review, no relaxed gates, and no fit adjustment. Perform a matched historical boundary replay if exact correspondence with E1 is claimed; otherwise state that the comparison is contextual only.
4. Only after pilot review and owner gate verification, run the full experiment into another new directory:

   ```bash
   SCALE_E1P_PHASE=full SCALE_E1P_OUTPUT=/absolute/new/evidence/full \
     bash tests/fgc/scale_e1p/run_scale_e1p.sh
   ```

5. Separate common-head aggregation and physical feedback, same-discretization production minus independent oracle, D0-D1 temporal and D1-D2 spatial sensitivity; report signed absolute values before percentages. Keep initial storage differences separate. Do not infer joint time-space error bounds or E2/field-scale validity. For uncertain or missing cases leave the decomposition incomplete. Compare with PR #2140; identify a difference from the historical 0.37 to 0.70 percent only after verifying comparable definitions, forcing and initial states.
6. Commit results and update the status on this branch with exact source revisions, commands, raw receipts, workflow run links, compiler/runtime provenance and scientific interpretation. Stop on any ownership or acceptance conflict. No merge or production admission is in scope.

The branch-only workflow attempts the pilot after publication. The local environment used to implement this fixture lacks gfortran, FloPy, XMI and MF6: static checks and arithmetic smoke checks are not a compiled or live numerical result. The runner is therefore a candidate implementation, subject to compiler and real endpoint verification.

## 2026-12-31 follow-up: selected diagnostic candidate, not an accepted default

The frozen baseline D1 replay passed 10/14 cases. The separate targeted solver diagnosis passed 4/4 cases O0/O2 only with the derived internal rclose plus explicit IMS UNDER_RELAXATION NONE. See `SCALE_E1P_STOPPING_DIAGNOSTIC.md` and `SCALE_E1P_STOPPING_DIAGNOSTIC_RESULT.json`. Both changes concern this linear synthetic groundwater cell, not a change to the canonical production default or acceptance criteria. The initial frozen baseline remains failed and fully traceable.

Repeat the whole D1 matrix and the six controls in the selected configuration (14 cases per compiler, plus independent fresh-process O0 replay). The WEL oracle retains the baseline IMS profile:

```bash
SCALE_E1P_PHASE=pilot SCALE_E1P_IMS_PROFILE=tight_rclose_no_relax \
  SCALE_E1P_REPEAT_O0=1 SCALE_E1P_OUTPUT=/absolute/new/evidence/selected_pilot \
  bash tests/fgc/scale_e1p/run_scale_e1p.sh
```

All existing physical, native budget, boundary, publication, O0/O2 and review conditions are unchanged. Require exact numerical O0 replay excluding elapsed time. Only after reviewing this result and existing owner gate evidence select the profile explicitly for any new D0/D2 runs; do not silently substitute it for the original frozen baseline experiment.
