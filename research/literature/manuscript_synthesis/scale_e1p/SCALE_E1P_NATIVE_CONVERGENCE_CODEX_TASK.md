# Codex task: diagnose the native convergence boundary before SCALE refinement

## Decision and evidence

Stay on `work/pub-sg-scale-e1p-production-interface`. Canonical base `cd00a529353ceeb01e0e265d79c9fd1a33f41920`; historical E1 `c309f2ae8c70f1e5a72d1c005d677b0d0cfaeab4`, PR #2140. The whole canonical owner closeout succeeded on the exact pinned base (run 52487647633), with source and owner-test authority unchanged on this research branch. Do not edit canonical acceptance or defaults.

Read the preregistration, `SCALE_E1P_HISTORICAL_MATCH.json`, `SCALE_E1P_PILOT1_REVIEW.md`, `SCALE_E1P_PILOT3_RESULT.json`, `SCALE_E1P_STOPPING_DIAGNOSTIC_RESULT.json`, `SCALE_E1P_SELECTED_PILOT_RESULT.json` and `SCALE_E1P_CG_RESULT.json` before any execution.

| Configuration | Passed D1 cases per compiler | Disposition |
|---|---:|---|
| Original corrected baseline | 10/14 | Two head guard, two native convergence refusals |
| Tight rclose only | 0/4 of targeted refusals | Diagnostic only |
| Tight rclose, no relaxation | 13/14 (also fresh O0) | Best tested common profile; one native convergence refusal |
| Additionally CG | 5/14 (also fresh O0) | Rejected as common profile |

The last discriminator falsifies a common-profile CG remedy. The one remaining wet C=.005 effective case of the best profile passes CG but nine other cases refuse. Never assemble a 14/14 PASS by mixing them. No additional blind parameter tuning; D0/D2 remain blocked.

Independent D1 contrast: common-head aggregation approx -0.81 to -0.85%, coupled -0.37 to -0.70%. All eight independent roots lie inside the legacy brackets; 324 matched tile observations including 303 unique regime/material/head combinations agree in uptake to 2.22e-16 cm and in accepted substep count. This is not exhaustive full-trajectory equivalence or production admission. The best common profile gives three accepted primary pairs: dry C=.005 (-0.457034719%), dry C=.020 (-0.698768354%), wet C=.020 (-0.619301384%). Wet C=.005 is not an accepted pair on that same profile. No discretization-error bound follows from D1.

## Minimal owner-level discriminator

1. Reproduce only the wet C=.005 effective and explicit cases on the 13/14 profile plus CG as a contrasting diagnostic, at O0/O2. Preserve all original physics, solver/head/flux gates, and 40 coupling iteration cap. Use unchanged production service and registry and separate observation-only research wrappers.
2. Collect actual native MODFLOW 6.8.0 IMS outer and inner convergence diagnostics (listing/CSV output as supported by the exact build, with effective solver settings captured). Do not assume that `solve()` is converged merely from the small SWAP/API affine residual. Record native maximum head-change measure, actual linear equation residual/location and convergence flags, API HCOF/RHS, head/XOLD, candidate SWAP flux/tangent and independent physical residual for each iteration; preserve native listing and package budget for accepted solves. Verify actual effective IMS settings before interpreting them.
3. At the plateau, distinguish: (i) native inner linear solver residual/acceleration or preconditioner stopping, (ii) native outer head-change condition, (iii) changes driven by every service relinearization or stale/native iteration state in prepared solve. Use an independently specified fixed-coefficient native API reference at the same candidate head ONLY as a diagnostic alongside the actual service, not as substitute production evidence. Derive and register any justified new numerical policy before testing it; do not make case-dependent choices just to pass.
4. Keep rejected candidate and failure evidence, with zero committed state/mass and unchanged XOLD; preserve exactly-once publication and owner authority. Do not override MF6 convergence or increase 40, relax head/flux/mass/flow criteria, change physical parameters, or edit the existing F-GC49/service acceptance contract. If a change to production behavior is genuinely required, record the owner-level design/qualification proposal separately before implementing it.
5. A single uniform common profile must pass all 14 D1 cases O0/O2 plus identical fresh O0 replay, including the homogeneous N:1/1:1 and zero-transfer controls. Only then execute D0/D2 with the same profile and the retained independent oracle. The owner gate on the exact canonical base is verified; requalify only if relevant source/owner dependencies actually change. No canonical admission or field-scale claim in SCALE-E1P.

Return a compact signed D1 endpoint/uptake budget and native convergence cause report with raw evidence, exact commit/run, remaining uncertainty and next decision. If the owner discriminator cannot isolate a cause without altering established requirements, keep the experiment on HOLD rather than weakening them.
