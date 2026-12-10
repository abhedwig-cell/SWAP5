# Original nonmacro refusal ownership: source audit

Status: prospective source interpretation, with unchanged Science07 raw readback.
Baseline: ff7b049927e3fd0c542d8b4db1aa960f65a0c7af. This document does not
promote source analysis into a new full-state runtime qualification.

The original source is SWAP.ZIP with SHA256
1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151.
The audit hashes complete selected units and checks their original byte identity,
or the exact removal of disabled optional DEC blocks and CR normalization.
Generated application code has additional admitted budget/output hooks; original
source identity alone does not establish their complete rollback coverage.

The selected existing observation is Hupsel, Windows, original provider O2,
observer O0/O2, SWMACRO=0, SWBOTB=6, SWDRA=1, SWSOPHY=0, SWKIMPL=0,
SWFROST=0, SWHYST=0, SWCROP=1. SWTILL is absent in those original inputs and
inactive. No input is changed and no period is rerun for this audit.

| State or result | Original owner and retry handling | Evidence limit |
|---|---|---|
| h, theta, gwl, pond | HeadCalc exhaustion restores hm1/thetm1/gwlm1/pondm1; caller SoilWaterStateVar(2) repeats restoration before TimeControl(5) | Existing actual dirty one-Newton refusal restores these four exactly |
| hm1, thetm1, gwlm1, pondm1 | SoilWaterStateVar(1) captures at attempt start; it is called again only after the previous refusal has restored physical state | Source interpretation; not a new whole-private-state observation |
| k, kmean(2:n+1) | Normal HeadCalc entry recomputes from restored physical state before vector_F; SoilWater(3) refreshes after acceptance | Existing selected SWKIMPL=0 observation has exactly zero k change; kmean is not completely observed |
| kmean(1), reva, epd, runon, top boundary flags/coefficients | boundtop(2) recomputes at vector_F entry. Atmospheric/head branches assign operative kmean(1); flux branch assigns qtop. Head branches reconstruct qtop before convergence decisions | Private top variables are not all serialized or directly observed; no universal bitwise claim |
| qtop, runots, pondmx | Trial/boundary outputs, not accepted cumulative integrals. Boundary/runoff code supplies operative values; accepted integrals run only after retry loop | Full branch/alias observation remains open; stale inactive outputs cannot simply be declared zero |
| qbot, hbot, gwlinp | Selected bottom6 uses prescribed qbot. BoundBottom runs before retry loop. Other bottom options have different ownership | No extrapolation to bottom1/3/7/8/9 |
| dimoca and Newton matrices | Each active node capacity and active Jacobian are written before use on each Newton iteration; local work arrays are not accepted state | Not a general proof for every node-count/boundary combination |
| saved dkdh | Initialized zero; selected SWKIMPL=0/bottom6 does not consume derivative branch. SWKIMPL=1 overwrites active derivatives | Saved data cannot be excluded globally, especially across different configurations in one process |
| qdra, qdrain, qdrtot and basic drain work | drain(2) runs before each attempt. Basic drainage consumes restored gwl, actual dt and configured saturated conductivity. divdra clears active qdra before distribution | This applies to basic drainage, not a proof of all extended surface-water management state |
| qrot and root stress/private state | Selected SWKIMPL=0 calls RootExtraction before retry loop and does not call it from HeadCalc. SWKIMPL=1 calls RootExtraction after trial h/theta updates | Root outputs/private state are outside four-primary restoration. SWKIMPL=1 therefore needs an explicit ownership/observation decision before qualification |
| fldecdt, dt, fldtmin, numbit | Intentional numerical refusal/control state. Caller reduces dt and clears fldecdt, then retries. These are not required to equal pre-attempt control bits | Physical rollback must not erase the actual failure or its selected smaller timestep |
| flwarn, iwarn, iteration/output diagnostics | Diagnostics, not physical primaries. Some change only at successful convergence or dtmin warning | Original dtmin continuation policy remains recorded, not silently converted to convergence |
| native macro image | Existing Science07 records exact 1,466,352-byte before/after images | That codec omits some original water/cache/private state; byte equality alone is insufficient |

Source landmarks are checked on complete pinned units by audit.py. They are
reviewable source assertions, not a general Fortran control-flow or alias proof.
In particular, the saturated bottom1 early branch precedes normal conductivity
reset and reads previously available kmean. No selected bottom6 proof covers it.
The prohibited SWTILL=1/SWBOTB=9 combination is never selected, including negative
tests.

The original HeadCalc SWKIMPL=1 path calls RootExtraction on trial h/theta.
The caller retry loop does not call RootExtraction before its next initial
residual, and four-primary restoration does not restore qrot or root private
state. This is a concrete source-level dependency requiring qualification; it
does not yet prove an actual erroneous accepted trajectory. A useful next test
must use a retained active-uptake state and observe that full root dependency
surface through a real refusal and direct retry. A January zero-uptake window
cannot discharge this obligation. No coefficients or historical input values
may be invented to manufacture a historical-equivalence PASS.

No B1 temperature or hydraulic equation is changed by this audit. Energy52's
bounded opt-in full-energy qualification and earlier accepted energy contracts
remain unchanged. Whole-SWAP energy, universal private water/crop rollback and
historical scientific equivalence remain unqualified.

## Actual local discriminators

The subsequent manufactured two-node direct component runs use actual original
O2 RootExtraction/SoilWaterStateVar objects and new O0/O2 callers. Both observe
0.05 -> 0.025 cm/day per node when changing the declared pressure heads.
Original four-primary restoration preserves the changed root outputs. Explicit
root revalidation reproduces the complete 25-value observed origin image.
This direct probe has no Newton solve or accepted model interval.

A separate first-request observation then enters the actual original HeadCalc
with an explicitly manufactured 34-node dry profile and active Feddes uptake.
SWKIMPL=1, MAXIT=1 and dt=0.01 day are declared in advance. The original source
contains only an inverse-exact I/O hook immediately before its original reset;
its numerical body remains literal. Actual O0/O2 Newton exhaustion returns
fldecdt=true after a dirty trial. Original head/water/gwl/pond restoration is
exact, but the observed root vector differs from the accepted origin by up to
0.0005199582175586942. This maximum includes reduction sums and has cm/day units;
it is not a measured water-balance error. The caller's second original reset
does not repair it. Explicit RootExtraction revalidation restores the complete
observed image exactly in each context.

The first standalone initialization stopped before HeadCalc because the
original enabled CSV list names unknown S_CONC. That failure and original logs
remain retained. Only SWCSV=1 -> 0 is changed afterwards, with a complete input
byte inverse. The already compiled O0 executable is reused exactly, without
compilation. The O2 observation uses the same declared output-only input edit.
No original case period, accepted interval, heat calculation or crop day runs.

This establishes a reachable original internal refusal residue under the
manufactured active Feddes context. It does not establish an erroneous accepted
trajectory, a B1 heat defect, full microscopic/oxygen private-state coverage,
cross-host qualification or a repair of production rollback. A future repair
must provide an explicit accepted-origin root-state owner or a justified
revalidation boundary, then test real failure/direct retry before admission.
Earlier qualified SWKIMPL=0 applications and all original failure roles remain
unchanged.
