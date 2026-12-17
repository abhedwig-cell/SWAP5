# Bounded additional native coupling work

This changes only an ON numerical work budget. The original root/water1e-8 mm
success predicate and every native water, phase, energy, sign, root and owner
gate remain unchanged. No flux/state is extrapolated, blended or repaired.

Base work remains eight actual water-feedback checks. The usual extension
requires consecutive valid CURRENT checks7 and8, admitted observed actual ports
and exact seconds, native Pond match and all four original input/vapor/source/view
feedback errors within the unchanged native PE mass bound, finite nonnegative
errors and strictly decreasing `max(error_root,error_water)`.

One narrowly bounded bootstrap exception applies at failed check8: if check8
is valid CURRENT with all these port/feedback/error facts but check7 was not
valid CURRENT, check8 may fund exactly one check9. Check7/NEXT is never promoted
to physical CURRENT. Check9 must establish the second consecutive valid CURRENT
and strictly reduce the combined error versus check8. Otherwise it refuses.
When check7 was already valid, equal/increasing check8 still refuses exactly as
before. Every later failed check needs the original two-CURRENT strict-decrease
rule; equality, rebound, invalidity or lineage loss refuses immediately.
Failed check32 always refuses. An actual admitted pass on check32 can finish
because the original success predicate still executes first.

This is finite work allocation, not a contraction theorem or physical
root-existence claim. The actual source1b989 Brat172/Kalm177 sequences satisfy
the check8 eligibility test. Their later physical convergence remains untested
by this component. Those failed checks are productive FULL CURRENT solutions
that the former cap stopped before publishing as the next pending numerical
boundary. The existing native rollback/repeat path rebuilds water from the same
accepted S0. Canonical material/Boesten/clock commits still occur only on
ordinary admission. The first-six cheap policy is unchanged; every later
CURRENT search uses the existing full path.

## Frozen-copy API

Compile NEW `mod_operational_b2_corrector_budget.f90` before original
TimeControl and NativeDispatch. It has only intrinsic dependencies and stores
private numeric transaction metadata (stamp, count, previous error and validity).
It stores no physical result, stock, flux, request, context, pointer or accepted
carry. This avoids a TimeControl/Boundary dependency cycle.

Apply `corrector_budget_patch.patch_dispatch(path, enabled=True)` and
`patch_timecontrol(path, enabled=True)` to independent external frozen copies.
The default `enabled=False` leaves both source files byte-for-byte unchanged.
Git ancestors and links are refused; source anchors must be unique.

The Dispatch hook resets history at the exact existing clock/dt-change and
correctors0 seam. Native TC5 invalidates it before any native retry branches,
including a retry that recreates the same dt. Any count gap or exact clock/dt
mismatch invalidates extension eligibility until an explicit new-interval reset.
The old pending-publication block remains after the work decision. The helper
cannot admit a failed result or advance any native state/time.

Mode metadata declares `BASE8_ONE_CURRENT_BOOTSTRAP9_THEN_CONSECUTIVE_CONTRACTING_MAX32`; the search
label becomes first-six point/NEXT, then FULL. No threshold in the existing
partitioned-current generator is changed. Runtime OFF returns before budget
work; inactive TC5 bookkeeping changes no native fields.

## Component evidence and limits

The O0/O2 component compiles and links the actual generated NativeDispatch and
TimeControl objects against retained native interfaces. It runs native OFF
check_water/TC5 and compares their state payload exactly against original
objects. Generated production acceptance/budget/pending statements are also
executed in a clearly labelled provenance-only control fixture, containing no
physical stocks, fluxes or ledgers. Test-only refusal recording replaces ERROR
STOP so negative controls can be checked; successful acceptance remains first.

Captured Brat/Kalm error and NEXT/feedback sequences are bound to their actual
stdout hashes. Tests cover eligibility at8, original/default8, strict decrease,
invalid/unproduced/NEXT/ports/Pond feedback, equal/increasing errors, count gaps,
changed/stale interval, nonfinite/negative errors, actual native TC5 coincident
stamp invalidation, hard32 and an already-admitted check32 pass. These are work
policy and binding checks, not synthetic scientific admissions or field runs.

The first harness compilation rejected a test variable named `k`, conflicting
with the native hydraulic array, and a missing intrinsic import. The fixture
was corrected; no production policy/native source arithmetic changed.
One coherent full native build and actual chronology remain the next gate.

## Source553 bootstrap counterexample

At Brat clock15091199.999999791/dt3456s, failed check7 was an unadmitted NEXT
with unmatched sentinel feedback. Check8 was the first matched CURRENT, all four
feedback errors zero, root error3.7046182043585715e-6mm and water error0. The
previous two-CURRENT policy correctly identified missing history but stopped
before a second CURRENT could be established. This revision funds one ninth
attempt only, without predicting its physical outcome. The captured eight-check
trace is source/hash bound; ninth-check tests are explicitly control-only
hypothetical declines/refusals, not field evidence. No live553 files are edited.
