# ARCH-MOD04 implementation contract

Base: evidence47ea5788eb6, production93da0adf16ab; branch
codex/architecture-candidate-receipt04, same owned checkout. PR2119 stays at its
stable head515884 and is blocked on actual runner allocation, not merged here.
No new release/tag. Invariants3,5,7,13,20,22,23,30 apply.

Implement the proven candidate-receipt seam inside soil_water_solver_t's existing
evaluation context. Add a read-only abstract physical receipt provider taking the
existing physical state and top-result types, signed bottom flux and step days.
Its result explicitly carries availability and integrated physical residual cm.
Keep numerical required selection, finite positive cm target and extra original
Newton padding in the numerical configuration. Defaults are absent/off and must
preserve the existing route exactly. Reject requested unavailable/nonfinite
receipts; never treat missing evidence as zero. Original canonical publication
and physical budgets remain independent and unchanged.

Only an actual final same-state physical observation may be passed. Dynamic-top
evaporation terms are cm/day (actual b110 solver adapter269-270), runoff is depth
cm. Legacy top observations use the actual process-owned epd/reva and bound
pond/runoff; fixed-flux-only typed routes do not invent evaporation availability.
The provider decides whether its required physical inputs are available. No core
import of an application or a second maintained water equation is allowed.

Store the successful diagnostic in existing trial workspace and return a distinct
named field in the common solve result. Do not overload the equation residual or
the top-boundary result. Reset it each solve/retry and export only on convergence.
Provider instances are borrowed for one solve, immutable and never serialized.
Numerical padding is call-local, not accepted physical state or legacy SAVE.

The prescribed-groundwater bottom reconstruction occurs after ordinary Newton
convergence in existing HeadCalc. Extract its literal body to one internal helper
so an opt-in receipt observes that actual final candidate before acceptance;
the absent-receipt route calls it at its original place. Do not advance macro
retry history, counters or publish state before the new gate passes. This is
mechanical ownership/finalization factoring, not a new lower-boundary equation.

First compile and execute focused real typed/reference and FMR contract probes
at O0/O2, including missing/nonfinite/false residual, real rejection/retry and
diagnostic reset. Then compose the original application adapter through the same
contract and existing actual top tangent; compare with the retained causal
control and original public process/native evidence. Small normalized public
v5 O0/O2 and the existing owner gates preserve default absence. Select further
full periods only for a concrete uncovered physical risk; a type dependency graph
alone is insufficient to inherit PASS. Full original private-state/public donor
closure and seasonal macro functionality remain open until actually qualified.

## Optional same-state physical top sensitivity

The initial implementation10cfad122f2 executes18 actual receipt observations at
each optimization, including real unavailable/nonfinite/false-balance refusal,
immediate exact retry and optional-absence reset. Default macro/runtime, native
cold/refusal and surface drivers also pass. This remains local core qualification.

The original application's strict target additionally needs its existing linear
pond tangent, as the retained20-second negative/five-day positive pair shows.
Let the same read-only physical observation optionally carry the derivative of
actual top flux with respect to the top-node head. It is an optional physical
sensitivity, not a second solver or numerical model. Its original owner uses the
actual candidate top-face conductivity plus immutable grid/runoff parameters and
the existing linear_pond_top_jacobian function. HeadCalc must expose that actual
conductivity/regime/runoff observation, rather than a stale ambient coefficient.

A separate explicit numerical require flag selects this derivative in the
legacy/no-dynamic-top Jacobian branch. Missing/nonfinite required sensitivity
refuses before a linear solve. The existing typed dynamic-top derivative remains
its own owner and is not overridden. When this flag is off, the old derivative
branch stays literal. Evaluate the physical observer before that Jacobian only
when this sensitivity is required; apply its mass/padding gate only at provisional
convergence, and export only a successful final receipt. No new physical formula.
