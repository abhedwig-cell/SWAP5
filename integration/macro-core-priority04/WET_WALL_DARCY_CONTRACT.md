# Wet-wall Darcy quadrature contract

Status: physically justified candidate after predeclared grid criterion FAILED;
no implementation or qualification claim. Existing509401/v1 reference retained.

The controlled2/4/8cell10cm column stores.2cm in.05macro porosity: exactly4cm
wet depth from bottom-10 to water level-6. Uniform matrix head-100cm, same
constitutive K and mobility. Frozen source operator Darcy totals are0,
11.943975766069594,17.806985768027115cm/day. An independent exact integral
of the manual per-depth law6.32/6.33 over the same wet wall is
18.970869537932437cm/day for ALL three grids. Full-cell values match this
integral; the entire top wet cell is omitted in each source discretization.

Original macrorate.f90 ABSORPTION has outer ic>ICpTpWaSrDm followed by an
inner ic==ICpTpWaSrDm wet-wall resistance multiplier. That multiplier is
unreachable. The SWAP5 port preserves this original exclusion. The manual
Eq6.32 gives positive Darcy exchange per wet depth and6.33 hydrostatic
macro pressure; no finite partially wet cell exclusion is stated. Hence the
omission is an identifiable discretization defect in the selected manual
operator, not an intentional physical zero-contact law.

Minimal corrected discrete operator: retain every coefficient, stock limiter,
sorption law/history, max(sorption,Darcy) selector, clock, budget and native
owner. Enable Darcy in the top water cell over its wet fraction. Evaluate
hydrostatic head at the centroid of the WET segment, not the full-cell centre:
Lwet=wet_fraction*dz; hmp=water_level-bottom-Lwet/2. Multiply its resistance
by wet_fraction. Other cells remain unchanged. For the unsaturated h<0 scope
this exactly integrates the linear hydrostatic pressure gradient with piecewise
constant matrix head,K,mobility. No smoothing or fitted parameter.

Expose an explicit optional physical selection, default false, so archived
v1 owners/default source do not change identity. Bind corrected application
owners to a fresh material identity; never import/relabel v1 checkpoints as v2.
The local Darcy head/moisture tangent must use the SAME weighted head and
resistance. Macro water level/wet fraction remain the current atomic-origin
standard storage view, as before; no invented implicit macro storage solve.

Predeclared qualification: frozen2/4/8 wet-wall totals agree with independent
integral within1e-12cm/day; dry contact zero; full non-top cells unchanged;
local head/constitutive moisture directional derivative FD; four primary
process cases, genuine rejection/rollback/direct retry and native hot/cold
with O0/O2 within20seconds/route, original fixed budgets; unchanged prior
strict1e-12 primary residual guard. Repeat same time/grid sensitivity with
original.001cm stock-difference bound; retain failures. If that still fails,
record the remaining resolution error without tuning coefficients or budgets.
Original509401Andelst0to67 evidence remains a separate physical reference.


Qualification criterion reconciliation after168: O0/O2 all one-step rain,
exchange, rapid drainage, genuine rejection/direct retry, rain/drainage cold
pass. Wet checkpoint actual residual1.2008172234345693e-12cm/day exceeds
the test extra strict1e-12 rate guard, but is below UNCHANGED native effective
2.24e-12cm/day from its2.8e-16cm depth roundoff floor and.000125day half
step. This is the same contract mismatch already independently identified
in time refinement164. Preserve168 as strict-criterion NEGATIVE.

For subsequent candidate qualification use the production kernel criterion
max(requested1e-12cm/day,reported native depth-floor/atomic duration) for
ALL actual full-residual checks, plus unchanged strict independent per-leaf
1e-12cm inventories and outer1e-9cm/global budgets. This changes neither
solver stopping/acceptance nor process/budget parameters. Do not claim
strict fixed-rate1e-12 qualification of wet-wall wet/dry route. No timestep,
forcing or coefficient selection to evade the floating-point depth floor.
