# Independent matrix saturated/perched zone view (candidate)

**Recovery checkpoint, not admission.** Parent `d1662146c30913a5d80854abdca4a162e45a5677`, tree `6a0762f692f121e79aa3f2359552acaf2916c8aa`; separate branch from qualified candidate, no change to canonical or #2136.

## Boundary and invariants

Move the two saturated/perched view types and the two public calculation procedures (including their internal helpers) from `mod_macropore_standard_rate_adapter.f90` into `mod_macropore_matrix_zone_view.f90`. The 21 declaration lines and 247 procedure-body lines are exactly preserved. The view owner imports only the existing `soil_water_physical_state_t` contract and `iso_fortran_env`; the water-state contract itself imports only intrinsic modules. It no longer needs the macropore rate bundle, geometry, storage, rapid drainage or sorptivity modules for independent use. The old rate adapter retains its public re-exports and uses the actual view owner. Its two native consumers (inner macropore provider and single-column runtime) import the view type directly. No calculation, threshold, physical state, solver implementation, trial or restart contract is changed.

GNU Fortran 14.2.0 standalone O0/O2 witnessed 51 assertions, 9 exact saturated view rows and 6 exact perched view rows (67 lines incl marker). Expected independent geometry covers empty/unallocated state, zero thickness, sentinel999, profile bottom and exact cell face, whole-profile and below-profile ordinary saturation, no separate perched level, inconsistent bottom saturation, isolated perched table, ordinary groundwater below perch, surface partial/pond and thin unsaturated gap with/without surface connection. Analytical gradients and independent centered finite differences agree within the fixed test oracle; raw printed bit patterns exact O0/O2, stdout SHA256 `9cde13c71c965e7f6914ba63dce90554b9371b62efa994db4e39c7b00e5a55c8`. No new threshold policy or field claim.

## Pending native corroboration

The existing source-bound A7 actual real Richards macro/salt lifecycle and A8 macro route/same-worker macro off/on/off/warm-cold restart evidence are the selected controls. Reuse verified exact unaffected objects, rebuild actual dependent modules, rerun these original native controls at both optimizer levels. Compare compatibility import against independent owner. Previous source-identical A7/A8 baseline evidence is retained; no broad old weather/seasonal/solute repetition, historical DATAQUAL12/15 admission remains separate and unchanged. No hosted CI or release.

## Terminal evidence: bounded native matrix-zone relocation exact

Tested source checkpoint `b892c8252f7c869ddb07b5d47fcea2c424ea2fa8`, exact tree `909d5a3fbee26d8d74b6eac3d14122070457fcaf`. The previous qualified baseline native source is `f4b9526aa7ae19f4ca127ea43ae388df70763e73`; its subsequent parent/evidence commit `d1662146c30913a5d80854abdca4a162e45a5677` changed only the two documentation files and a verifier, not model source. Preserve actual prior source-identical A7/A8 baseline receipts instead of repeating them solely to make new green output. Current candidate was compiled and run afresh under the original GNU14.2 O0/O2 flags.

| Actual gate | Prior source-identical baseline O0/O2 | Candidate O0/O2 | Result |
|---|---|---|---|
| Independent typed matrix-zone owner at O0/O2 and existing rate-adapter compatibility API in both source trees | PASS / PASS (compatibility) | PASS / PASS (direct + compat) | 51 explicit assertions, 9 saturated and 6 perched bit-pattern rows, raw stdout/stderr exact in four compatibility arms and direct two-module build. |
| Existing A8 macro and same-worker macro off/on/off with actual cold restart | PASS / PASS (retained) | PASS / PASS (fresh) | All four native arms exact output; no change in observed physical behavior. |
| Original A7 full real Richards/macro/salt lifecycle (active init, rejected envelope, kernel rollback, Jarvis, adaptive3/forced1 temporal rejections, accepted ledger, Restart v4 changed forcing) | PASS / PASS (retained) | PASS / PASS (fresh linked) | Raw stdout 8415 bytes and stderr exact all four, stdout SHA256 `fa256259a129b4d1ea524f7390ed331bc01e065bf50a0b0aa059f26b09afd779`. |

Candidate focused native closure 181→182 compiled providers: 178 exactly verified reused objects, four actual fresh compiles per optimizer (new independent zone view, old rate adapter, inner macropore provider, and single-column runtime). The serialized Reference backend and its restart owners did not require a recompile in this focused dependency closure because the previous explicit executor contract isolates the concrete macro module. Source hash delta exactly one new provider and the three declared changed providers; no other compiled bytes change. This is measured component-level isolation, not a blanket claim that all compiler dependencies shrink.

No existing scientific fixture or numeric policy was altered. The centered finite-difference and analytic gradient checks are manufactured independent verification of existing view semantics; not new perched flow science, field qualification or a revised physical rule. The original source includes its incumbent thresholds and internal helper arithmetic unchanged. Scope is the selected A7/A8 controls only; no broad weather, full season, owner seal, or new solver admission.

Reproduced aggregate JSON SHA256 `adeb21cdc92b7fc98e158c714a09053290e9d80e4cae46b4b3f58d9a67532978` via `tests/arch_mod_next/verify_matrix_zone_relocation.py`. Raw verified custody `SWAP5_MATRIX_ZONE_VIEW_NATIVE_EVIDENCE_20261227.zip` (30 manifest-listed files, 351171 bytes, SHA256 `33c6ab9f0c8cd4a0f6bd5eefae398f9aebc4eacf4ed7c22f004898c09283b892`).

**Disposition:** independently buildable hydraulic view, existing macro runtime behavior preserved in A7/A8. No merge, release or CI, historical owner scope remains HOLD. No mandatory additional native run is implied by these bounded results. The next reviewed dependency-owner candidate should be based on a current native closure rather than splitting solely for line count.
