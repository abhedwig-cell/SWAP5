# Surface saturated connection, physical contract restoration

Status: original component independently checked O0/O2; core implementation
and own runtime qualification pending. This change alters active physical zone
selection and therefore requires a distinct material identity509401; it is not
a numerical tolerance or a hidden relabelling of a509301prefix.

The originalCALCGWL purpose states that an embedded unsaturated zone must
contain at least CritUndSatVol to be recognised as unsaturated. Report2780,
printed102, defines the separating under-saturated volume integral and default
0.1cm. At actual own time2.652the deficit of cells2through21is only
0.000111863425cm and cell1is saturated. Source watertable finds cell1
(flsat2=true), decrements i to0, then gives the i==0termination priority.
It thereby discards the saturated cell it just found. A positive cell2does
not suffer that precedence, producing a jump fromtop22to1without a
critical-volume crossing. This is a demonstrated boundary-index defect.

Minimal restoration: termination on exhausted scan is i==0ANDNOTfound,
or the unchanged critical-volume condition. A found saturated cell1with
subcritical gap follows the already existing found-saturated continuation.
No critical value, head switch, conductivity, Darcy/sorption/contact formula,
stock limiter, flux ledger, clock, budget or rollback rule changes.

Original compiledCALCGWL and a separately named one-condition candidate
were called at21component points per O0/O2, after original task1input
initialization and before any dynamic model call. Seven nearby cell2heads
(including the actual original context) produce top22or1in source but
uniform top1in the corrected condition. Fourteen negative controls (dry
cell1or a genuinely supercritical gap) retain exact source results. All
point bytes agree O0/O2. Other original donor objects remain verifiedO2;
this is selected-component O0/O2qualification, not an original full model run.
Operational wrapper127failed before reaching these component checks;
128corrects the CLI ownership and carries the successful actual component.

Preserve source behaviour by default with a named explicit
perched_surface_connection flag on the immutable rate configuration. Enable
it in the selected509401profile (originK+manual Darcy+this correction),
using the same single production kernel. Native transfer first imports the
actual509301owner under its old identity, then declares509401with only
parameterword3andCRCchanged. Subsequent cold states must carry509401.
No old509301prefix becomes a509401original-initial prefix. Qualify the
same actual refusal origin, negative/rollback/directretry, own cold, and
then one changed selected trajectory under the same20sroute cap.

Same-state completion required by the actual129/130qualification: all15
HeadCalc solves converge, but each of5transactions correctly rejects mass.
AtDTMAX full/half residuals are1.506185e-6and7.417672e-7cm, all missing
masks zero, versus unchanged6.25e-11allocated budget. Error scales asdt^2.
The inner operator constructs its perched view with accepted_ponding_depth,
whereas the final macro candidate reconstructs it with the returned candidate
pond. The corrected surface-connected zone exposes that input mismatch.

Complete the same-state contract through an optional worker-local candidate
pond/depth derivative callback on the existing macro provider. HeadCalc
publishes the actual dynamic-top result before the second macro-rate
evaluation. Only the explicit corrected profile consumes it; historical
profiles retain their declared frozen-pond semantics. Configure resets this
trial scratch at every atomic origin. No accepted/native state is added.
For the original fixed-K head boundary q=-K*((pond-h1)/distance+1),
dpond/dh1=1-(distance/K)*dq/dh1when an explicit top-flux derivative is
available; otherwise use the existing surface-head derivative. The perched
surface level consumes this chain in its existing low-rank Jacobian.
Final committed macro rates and in-solve rates must use the same returned
heads ANDcandidate pond. Never compensate the mass residual in a ledger.
