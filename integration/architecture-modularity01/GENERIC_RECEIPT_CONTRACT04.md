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

Existing lower/groundwater receipt renderers own literal anchors in
hybrid_step_budget. Keep that template and all old public callers unchanged.
For the optional original adapter, mechanically derive its pure candidate kernel
from the exact owned nonmacro branch and selector predicate at build time, with
guarded substitutions for explicit arrays/immutable forcing. Preserve arithmetic
order; archive generated bytes, original template hash and recipe. There is one
maintained physical formula, not a second hand-maintained balance expression.
A concrete original adapter captures all origin, forcing, drainage and accepted
budget inputs before the solve, then uses that derived kernel with actual
candidate values. The callback reads only its captured inputs; it must not obtain
the candidate by writing global theta/pond. The application
adapter owns the original1e-10 elapsed-window/1e-12 absolute numerical target,
one-Newton padding and selected original linear pond sensitivity. Core code does
not import this adapter or know those application-specific budgets or selectors.

Actual source, aggregate sink and separately applied root-sink rates also travel
with the observation, exactly as used by the current candidate equation. The
existing qrosum is a root-uptake total (original integral.f90 books qrotts from it),
not surface runoff. The original adapter uses observed rates for subsurface,
drain/root terms rather than an unrelated or stale ambient total. A source owner
that already folds roots into its aggregate sink reports zero separate root rate;
never count it twice. This is a candidate-equation view, not a certificate for all
macro compartment stores or complete canopy/day accounting.


The actual O0/O2 required-receipt shortcut discriminator at ccc6ef2ff51 finds
SHORTCUT_REFUSAL=F, GLOBAL_RETRY=F, CALLBACKS=0: the fully saturated legacy
analytical shortcut returns without the selected observation. Preserve both
actual failures. That old path has no qualified complete same-candidate observation
and is outside the original candidate-kernel adapter domain. Refuse a selected
receipt there before any candidate publication; do not classify the historical
physical configuration itself as invalid. The absent-receipt analytical path
stays literal. Both abstract backend bindings additionally refuse to export a
converged selected solve without its actual available final physical receipt.
This changes the new opt-in acceptance contract, not any original physical law.
