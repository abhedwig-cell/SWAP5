# Energy16 actual daily meteorology and original water surface coupling

Baseline actual canonical998d4593656ab21aa3c01c763932edd6bb30c40d.
Proposed implementation/qualification, not an admission or a global equality
claim. Continue the requested full energy work; E15 alone is not that end state.
Invariants1/2/3/5/7/9/13/21/23/25 apply. Original B1 remains immutable.

Existing traditional and PMdirect daily Penman implementations already calculate
net bare-soil radiation and rho*cp/ras. Expose those actual intermediates through
new explicit query entries while retaining the existing public entry signatures
and every original ET equation/output. Default callers delegate to the same
private calculation without requesting the new outputs. The new query reports
Rn in J/m2/day, sensible air conductance in W/m2/K, mean air temperature in C,
and explicit availability. It produces no bare-surface forcing for active canopy,
invalid daily input or unavailable meteorology. No second Penman implementation.

Connect the real original thermal adapter to E15 behind explicit Energy16 model
selection. Require original daily Penman meteorology SWETR0/SWMETDETAIL0,
atmospheric top heat boundary1, no emerged crop/cover/LAI, no snow/frost,
pond or phase/mechanical domain already excluded by E08. Require the actual
original mean air temperature to agree with its min/max daily convention.
Read actual original meteorological/site fields; never synthesize missing data.

Original interior/lower inventory faces use -q*dt. At the surface, headcalc's
actual boundary qtop owns the external exchange, so use -qtop*dt. Original
fluxes reconstructs q(1) backwards from cell storage/lower flow; it can differ
by accumulated floating-point error and is not another atmospheric exchange.
Neither original q nor qtop is changed. The unchanged E08 local water-inventory
check must still accept the actual state and boundary; no residual adjustment
or acceptance-limit change is permitted. Preserve the initial q(1)-based native
refusal (surface discrepancy6.18489905557934e-16cm) with its source and bytes.
Gross liquid surface supply is
(nraidt+nird+runon)*dt, actual evaporation reva*dt, runoff runots. Original
runots is already a per-step amount and MUST NOT be multiplied by dt again.
Do not substitute potential peva/es0 for actual reva. E15 must independently
reject a nonclosing massless surface. A supplied explicit bulk temperature of
gross liquid surface input owns its incoming enthalpy; no temperature is inferred
from an energy residual or silently reinterpreted from the old net-soil donor.

New ENERGY16_BARE_SURFACE_V1 forcing header distinguishes this physical model
from the old ENERGY08_LOCAL_DISPLACEMENT_V1. Keep the existing body layout,
require boundary mode0, and document donor1 as the explicit common bulk inlet
temperature of all gross rain/irrigation/runon. Donors2..6 retain their meanings.
The E15 skin replaces the old Tav Dirichlet reservoir, not water or ET equations.
Use the original step conductivity/contact, the same single E08 thermal solve
and E14 managed state restoration on refusal. TeTop must commit the actual skin
temperature. Old default and disabled calls must remain exact.

Retain an explicit Energy16 surface trace beside the existing E08 soil packet.
The E08 trace records the actually solved physical contact and inlet donor Ts;
the new trace owns Rn, air contact, actual water amounts, supplied bulk inlet T,
surface temperature and independent skin/combined balances. Publish neither
trace on managed refusal. Do not invent a balancing heat term. The existing
1e-9J/cm2 local/column/skin/combined limits remain unchanged.

Public opt-in original-project runtime/build closure and native binding must
identify Energy16 separately; cold restarts must not cross physical model
identities. Keep existing application defaults and native schema unchanged.

Qualification: local O0/O2 first, real original module objects and new production
adapter, zero old full model periods. Compare new/default ET outputs against
exact admitted source. An explicitly test-instrumented original penmon may expose
its formerly private intermediate radiation/contact, with a complete reversible
source transformation; do not copy the equations into the physical reference.
Exercise both Penman branches, non-midnight fractional dt, actual evaporation
below potential, gross rain/evaporation, runoff, refusal/exact internal restore
and same-process valid retry. Independently recompute the full matrix and all
energy/mass inventories from actual packets. Measure the actual compile/link
closure and preserve all failures/censors with original identity.

Re-use unaffected original raw evidence by identity. No broad solver campaign.
After local proof, perform necessary portable, actual C/genuineS/M, evidence
custody and canonical gates. Never project a closed owner to this changed HEAD.
Keep technical/practical release, historical completeness and scientific
equivalence distinct. Whole crop/snow/pond/phase storage remains an explicit
unfinished requirement, not a PASS inferred from this warm bare-soil batch.
SWTILL1/SWBOTB9 has zero actual model or negative selections.

Capacity at resumption:94GiB, below the100GiB normal threshold; cleanup preview
has no eligible resources. This batch selects only small source/driver closures
(target well below100MiB locally), no large model job or new bulk archive copies.
