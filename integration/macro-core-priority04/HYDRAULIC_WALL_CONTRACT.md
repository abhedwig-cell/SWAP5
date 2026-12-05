# One hydraulic potential on the common contact wall

Status: implemented and qualified for the selected component, interface and
water/calendar applications. The own original-initial inclusive481day O0/O2
application and selected exact native windows pass. Full receipt:
PRIORITY04_HYDRAULIC_WALL_FULL_RECEIPT.json at4358898220ef6753088e1e295bb422d5df518844.
Bounded portable owner run47470933361passes both hosts; actual artifacts are
independently read in portable-owner-ci-validation-323. Canonical admission
remains separate. See RELEASE_SCOPE.md for the precise candidate boundary.
Keep v1/v2/v3/v4and every original positive/negative result separately named.
Frozen282shows a candidate composition error: using a wetted-wall mean macro
pressure against the matrix centre pressure only in the negative-head branch
gives a finite.0162225164cm/day gap. Matching a Jacobian to either side does
not remove it. Merely moving this mean to the other branch does not establish
hydrostatic equilibrium or a physically common pressure-evaluation height.

Manual6.32/6.33define h_mp(z)=H_mp-z;6.35uses the pressure difference at the
same depth, with the opposite sign for exfiltration.6.36gives the dry seepage
face response. Reconstruct the matrix locally by H_mt=h_c+z_c and
h_mt(z)=H_mt-z. This is an explicit cell reconstruction, not new stored water:
Richards/MvG keeps its existing node/storage definition and all ledgers. Wet-wall
Darcy therefore uses the common potential difference Delta=H_mp-H_mt, not a
macro-wall-mean pressure minus a centre pressure. Equal potentials must give
zero exchange even in a partially wet cell, independently of cell size.

For cell B=z_c-dz/2,T=z_c+dz/2, let W=clip(H_mp-B,0,dz) be its wetted wall
length. Let U=clip(min(T,H_mp)-max(B,H_mt),0,W) be the portion of that wall
touching an unsaturated reconstructed matrix. Fractions f_w=W/dz,f_u=U/dz.
For Delta>0, the saturated wet part contributes C_w*(f_w-f_u)*Delta; the
unsaturated wet part contributes max(C_w*f_u*Delta*M,S_full*f_u), retaining
the existing empirical mobility M and Philip sorptivity S_full per full wall.
For Delta<=0, wet exfiltration is C_w*f_w*(-Delta). The dry seepage face is
the part of(B+W,T)below H_mt, of length L. It contributes
C_d*(L/dz)*(H_mt-(B+W)-L/2)from matrix to macro. No opposite-direction pair
exists in one cell/domain: dry seepage requires H_mt>H_mp. Apply the same
existing flow reduction once, then the existing shared stock limiters once.

C_wuses the same SWKIMPL0atomic-origin conductivity/coefficient on both sides
of local saturation. C_dis the existing dry-seepage resistance/conductance,
including the selected Ernst/SWSEP definition; do not fit new coefficients.
Whole unsaturated wet walls recover6.32/6.34with the selected mobility; whole
saturated wet walls recover signed6.35; whole dry saturated walls recover the
existing cell6.36response. Partial walls are a declared common quadrature.
At equal H values U=L=0, so even a supplied positive sorptivity cannot create
water transfer in equilibrium. Contact birth/death and h_c=0are continuous.

The component accepts the existing full-wall sorptivity and mobility plus their
head derivatives explicitly. Return out/in rates and their local derivatives,
including dU/dh and the dry-face integral. At max/contact kinks use a documented
one-sided generalized derivative; do not smooth, finite-difference a production
Jacobian, or add unbudgeted nonlinear evaluations. Independent quadrature and
FD gates must precede runtime wiring. Test empty/full/partial walls, both signs,
equal potential, h=0limits and actual282geometry, O0/O2with20s native caps.

Later runtime wiring must derive S_full from the existing source history,
weight the actual unsaturated wall once and retain the original clock formula.
The theoretical-reference history must use the corresponding accepted endpoint
unsaturated contact fraction; zero endpoint contact alone must not undo elapsed
contact during the accepted interval. No new persisted field is needed. Prove
that choice and all limiter tangents before application admission. Existing
native/mass/source/temporal/30Newton/4backtrack/4retry/16transaction contracts
stay active. No GWL smoothing or groundwater-metric change belongs here.

Reserve an explicit hydraulic-potential-wall-v5model identity509801for original
application trials only after component and interface gates. No parameter ID
or native certificate may be silently relabelled. Original-initial and own
restart qualification remain necessary; the portable v4proof is not inherited
as new-operator application PASS. All release and overall goal flags remain false.

## First integration scope

Use the existing unweighted full-wall Philip calculation and its exact active
theta tangent, including the existing cap. No clock/cap/age formula or native
field is changed. Weight the theoretical-reference update with the accepted
endpoint unsaturated wall fraction. Select a different original model identity;
do not call its changed history the same physical reference as v4.

Keep the existing limiter policy, including its legacy thresholds. The analytic
fraction projection also applies to fixed-geometry interior caps of that policy.
Use the constant inactive-side generalized derivative at clipped zero fractions.
Active cross-domain top-input redistribution has no qualified coupled tangent in
this first integration: refuse derivative availability there, rather than silently
omit that dependence. Component/native/inventory success cannot override this
interface limit. Full actual rate/stock tangent FD must precede application claims.
