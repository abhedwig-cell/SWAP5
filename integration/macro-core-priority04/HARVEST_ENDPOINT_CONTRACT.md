# Prescribed-harvest canopy endpoint contract

Original swap.f90day end: cropdevelopment(4), integral(4), standard output,
then reset_crop. MOD_cropdevelopment read_interception task3 exports all
remaining SICACT to SICCAPLOSS and sets SICACT0. Integral4books SICCAPLOSS
once as interception export and clears pending loss. This is a zero-duration
physical stock export before output, not a later water-step source.

Reuse existing kernel sample_endpoint_event and backend run_canopy_capacity_event.
Keep cloned-state proposal, complete independent mass test, guarded commit,
same time, revision+1, no Newton/HeadCalc/Jacobian/linear solve and no new native
state field. Existing backend proof of the immediately preceding accepted
hydraulic endpoint and closed source window remains mandatory. Duplicate
publication consumes that proof and refuses until another water step.

Minimal extension: admit the already qualified water-only Rutter/Boesten/macro
carrier alongside existing nonmacro Rutter/Black; no snow/frost/heat or new
physics admitted. Add one application-owned method delegating this same backend
and committing only its certified candidate into its owned column. No caller
state setters, kernel duplication or custom harvest mass compensation.

Hydrological forcing knows the original read-only prescribed calendar. At an
integer harvest boundary, export to capacity0AFTER last crop hydraulic step
and BEFORE cumulative period output and native boundary checkpoint. Then
prepare the next bare/crop forcing window. A native application checkpoint is
canonical only AFTER all due endpoint events; cold import continues forward
without replaying an already applied endpoint. A pre-event scratch snapshot
is diagnostic, not an accepted application restart point.

The event has one separate physical endpoint receipt with allocated depth
budget1e-9/16, no enlargement of water-step16transaction/4retry/30Newton/
4backtracking or DTMIN/DTMAX. Add export once to cumulative external outflow
and compare against independent canopy stock decrease; matrix/macro/pond,
clock, lineage, source-window progress and Boesten history must be unchanged.

Predeclare controlled positive test at original first daily boundary1(native
canopy.001174224515606612cm). This explicit management perturbation is process
verification, never original historical forcing. Reject negative capacity and
duplicate endpoint without mutation. Exact own postevent cold continuation,
whole native delta limited to canopy/revision/CRC, O0/O2exact,20sper route.
Then qualify actual original first harvest232with the same component and
continue the fixed original application. Preserve old nonmacro behavior.

Inclusive original end date: untouched timecontrol terminates at TEND+1.
1998-01-01 through 1999-04-26 therefore requires481modeldays, including
the second harvest at481. Earlier480day references are incomplete prefixes.
Predeclare one fixed certified-original-period route chain from original0,
daily native boundaries1through481,20seconds per native process, same budgets.
Stop at first refusal, censor or cumulative1e-9inventory failure. No parameter
selection or continuation through a rejected context. Add each actual harvest
export exactly once. Native4retains physical identity, not output history;
the SHA-linked cumulative receipt must accompany application restart history.
Independent native inventory uses the explicit identity footer length and
the original matrix area/dz; no footer word may be counted as canopy stock.
Both crop files use identical drought/oxygen parameters. Daily binding still
copies the current calendar crop parameters with the original112active nodes.


Initial199positive test correctly refuses because standalone dispatch used a
local temporary backend and discarded its last accepted endpoint witness.
The application-owned backend had never executed that water step. Preserve
that negative; do not weaken/bypass the witness. Minimal lifetime binding:
optional retained backend on the SAME serialized dispatcher, only one column.
Macro application supplies its existing backend; all default/nonmacro calls
keep the local backend. Initialization and water execution remain identical;
the actual minted endpoint witness survives until the event. No caller-supplied
revision token, new physical state or second kernel. Per-call pointer aliases
are explicitly assigned, never implicitly SAVEd.
