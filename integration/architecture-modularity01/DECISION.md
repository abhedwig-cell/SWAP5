# ARCH-MOD01: explicit hydraulic request isolation

Status: implemented and persisted for qualification; not canonically admitted.

The existing typed solver interface is retained. No new physical equation,
solver algorithm, state framework, schema or acceptance tolerance is introduced.
The architecture owner for this narrow change is this chat (issue2105).
Affected invariants:3,5,7,13,20,22,23,27,30.

Actual compiled observations establish three causes:

- NaN duration/head enter arithmetic instead of failing at the common boundary.
- The same valid direct HeadCalc request fails when the ambient legacy FLDTMIN
  word is true. The flag is not an input of the typed request.
- The FMR wrapper calls a legacy-global binder even though it then supplies
  explicit state, geometry, providers and numerical configuration to HeadCalc.
  A different internally consistent grid is refused before a HeadCalc call.

The minimal correction validates finite physical request words in the existing
contract, restricts all four HeadCalc FLDTMIN uses to actual legacy-state calls,
and validates the FMR explicit request without invoking the global binder.
Actual legacy-state calls keep their original flag reads/writes; the legacy
binder remains available to other legacy callers. Explicit typed calls retain
the established false-minimum-step semantics that FMR previously imposed by
writing FLDTMIN=false globally. Accepted state remains with F-KT, candidate state
with the trial and Newton arrays with the worker.

Qualify direct/source-overlay and actual macro runtime, ambient poisoning,
nonlinear rejection/retry and geometry-independent same-worker off/on/off under
O0/O2. Preserve the actual initial failures. The old D7 scalar/node ledger test
fails both with the current change and a freshly rebuilt exact old contract;
it is a separate baseline limitation, never converted into PASS.

The plain evolving nonmacro default temporal route requires exact full/half
identity. Its observed refusal is preserved; no identity gate is relaxed here.
A separate closed hydrostatic matrix is selected for the supported switch case.
This does not qualify every private SAVE word of the separately compiled original
RC1 donor, general thermal/process combinations, or a second authentic macro field.
Further source/admission and broader architecture criteria remain open until
actual required gates have completed. No new release or tag is authorized.


The adapter had a second ambient FLDTMIN admission gate; explicit top modes now
ignore it while actual legacy-context mode preserves it. A real two-cell macro
cold driver then exposed a fourth cause: global NODGWL indexed the independently
sized explicit request. Typed calls now use their own active N; actual legacy
calls still use NODGWL. No physical equation or tolerance changed.

Windows GNU16.2 O0/O2 and fresh Ubuntu26.04 GNU15.2 O0/O2 execute the accepted
slice. Original raw failures, causal controls, exact compiled source views and
native bytes are retained. The corrected surface successor uses independently
prescribed stationary background flux and integrated supply to the source-defined
storage target; the old failing D7 oracle remains literal. This is a new
hydraulics/drainage/surface composition, not the requested tillage composition.

The first FCI58 run failed before any native execution: the SCIENCE68 source
registration requires the old HeadCalc blob. The new exact source owner registers
only the three changed members of the original 29-file FSI35 closure after the
whole bounded postimage guard. All original FSI35 compile flags, transitive
closure checks, immutable native bodies and model assertions remain unchanged.
The original failed run is retained in CI_AA_LOGS.zip, never relabelled.
