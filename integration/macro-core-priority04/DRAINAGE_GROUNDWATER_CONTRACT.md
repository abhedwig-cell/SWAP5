# Ordinary drainage and groundwater publication

Affected invariants:1,2,3,4,5,7,9,13,22,23,25,26. Existing pure profile and
process-view interfaces own these computations; no HeadCalc-private array,
second kernel, persistent solver scratch, new store or calendar assumption is
introduced. Required qualification concerns physical composition, publication,
independent inventories, rollback/native continuity and diagnostic source roles.

Selected scope: original112cell5domain soil, first dry source window and actual
next rain onset to0.8684999999964493day, before the next crop/weather day event.
Use the existing Rutter source-window transition, version3native container,
DRAMET3 response and trial-local DIVDRA partition. No new flow law or solver.

Original swap.dra selects DRAMET3, SWDIVD1, one tube level, drainage-only,
500day drainage resistance,220day infiltration resistance,10m spacing,
bottom-85cm, constant channel head-75cm and unit anisotropy for all8layers.
The source drainage.f90 multiplies spacing by100. A bounded selected-input test
fixture preserves raw file identity and emits typed fields; it refuses other
switch families. This fixture is not a general production case reader.

The original initial ordinary drainage is exactly zero. Component queries use
consistent hydrostatic profiles at-80.9,-75,-74,-70cm and produce0,0,.002,.01cm/day;
the existing DIVDRA partition conserves each scalar. In the actual selected
trajectory drainage remains zero, but its source table/response/partition owner
executes at each full/half/retry origin and its receipt reaches the mass ledger.
This does not qualify an active-drainage field trajectory.

Two independent admission guards incorrectly required heat for this existing
water-only composition. Reuse joint_drainage_trace_valid in both, retaining its
single-level DRAMET3 drainage-only/tube/Cauchy/profile/trace restrictions. Keep
the previously supported thermal composition. Unsupported stores/families and
all nonlinear, residual, mass and retry guards remain unchanged.

Comparison with the zero-drain control exposed a necessary shared-state defect:
HeadCalc's old CALCGWL calls are commented out; its returned GWL therefore stays
at the origin unless the FMR drainage branch explicitly refreshes it. Without
drainage, the original first accepted request already leaves the stored level
with interpolated pressure-1.1758223219393571e-4cm instead of zero. O0/O2 reproduce
the failure. The original source calcgwl.f90 and the existing B111 option-1
projection both require publication of the zero-pressure crossing after solving.

Always apply that existing candidate projection for active macro columns,
independent of drainage. This changes neither the declared trial-origin frozen
GWL used inside an atomic macro solve nor its Jacobian; it makes the next
accepted origin current. At an interior crossing require the stored GWL to lie
on the interpolated zero-pressure surface, before and after each accepted outer
interval. The source's below-profile diagnostic999 is absence: the macro matrix
saturated-zone adapter must return inactive, not interpret999as full saturation.
An isolated old-adapter module control reproduces the latter defect with exact
public-module bytes and no dynamic soil solve.

After correction, zero-drain and ordinary-drain trajectories have identical
physical/memory words; only the declared external parameter identity differs
(509001versus509101). Direct continuation and own accepted cold continuation
agree byte for byte in O0/O2. Groundwater publication matches accepted heads.

The2cell process/rollback/native suite passes19routes per optimization, including
the new absence contract. Existing rain/drainage/wetdry native files change only
the GWL word and its CRC; heads, matrix/macro inventories and memories are exact.
Macro-off native bytes remain exact. Time1/2/4step and grid2/4/8cell inventory
results remain exact to their earlier results, including the previously reported
low temporal order; no new accuracy order is claimed.

Earlier no-drain Andelst receipts retain their original bytes and balance/native
roles. Their profile-consistent trajectory interpretation is superseded by the
stored-GWL finding; do not inherit them as historical application qualification.
All readiness/admission/equivalence flags remain open. Next integrate the original
fixed crop/daily weather event and its canopy capacity/source intersection before
the first day boundary and full historical period.

Additional state-publication control: at the actual rain onset, a diagnostic
larger0.002day attempt retains the derived nonlinear criteria but temporarily
tightens only the post-solve mass threshold to1e-30cm with zero retries. Require
an actual converged hydraulic solve and mass refusal, not admission/nonlinear
refusal. Exact native owner bytes before and after the discarded attempt include
GWL, canopy/source clock, Boesten and all macro stores. Restore the ordinary
allocated budget/retries and a fresh backend, then accept0.001day. Its native
state must equal the direct0.001day route and own accepted cold continuation in
both O0/O2. This deliberately forced rejection is a diagnostic control, not a
claim of natural rejection under the production mass budget.
