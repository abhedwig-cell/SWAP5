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
