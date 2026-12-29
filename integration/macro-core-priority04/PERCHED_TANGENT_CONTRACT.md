# Perched exchange tangent, numerical contract

Status: designed after actual O0/O2 observations110–116; implemented and locally qualified in the original context; canonical admission and full application remain open.

The existing explicit perched_jacobian_enabled policy remains default false.
Its full-cell diagonal matches the complete macro flux column at two finite
difference scales, maximum error3.873e-13 in the original day2state. Enabling
it changes only the nonlinear iteration, from34calls/754iterations to3/9.
Actual own continuation naturally refuses at2.206, not a20s censor.
At that accepted origin cell26is still a full interior cell; inside the Newton
trial the interpolated perched water level moves into cell26. The original
option deliberately omits this partial top cell. Observed full-column error
then reaches0.178949232; all inflow/outflow limiter factors equal1.

Preserve the actual original CALCGWL/MACROSTATE level and SATFLOW flux.
For the active interpolation between negative h_u and positive h_l, spacingD,
G=z_l+h_l*D/(h_l-h_u), dG/dh_u=h_l*D/(h_l-h_u)^2 and
dG/dh_l=-h_u*D/(h_l-h_u)^2. The selected piecewise clamp branches
carry their corresponding one-sided local derivative; discrete topology and
critical-volume selection are held on the current active branch.

For partial top cellt, f=(G-z_t+dz_t/2)/dz_t and q_t=-A*f*(h_t-hmp),
with origin-heldKand fixed macro reference. Add the direct local derivative
and the rank-one term (q_t/(f*dz_t))*grad(G), summed over uncapped domains.
Use the existing provider low-rank channel; its Jacobian convention is
Dq=diag(local+restore)-left*right^T. Do not count the new rank diagonal
a second time. No persistent state, materialID, physical rate, budget,
conductivity origin, tolerance or compiler/native wall limit changes.

Partial-top additions are limited to domains with both stock factors exactly1.
Active capped partial-top coupling retains the previous approximate Jacobian
until its complete projector chain is independently qualified. This is not a
claim of a complete global Jacobian across topology switches. Default-false
source/GEM and manual physical laws remain intact. Qualify actual columns
including the negative neighbouring pressure (recomputing theta consistently),
returned-head residual, inventory, rejection/rollback/direct retry and own
cold continuation. Existing component and default/native controls remain required.

Qualification: O0/O2actual2.206to2.208 converges with3HeadCalc/10Newton
iterations; the former policy exhausted16accepted transactions and106calls.
Four full-DTMAX tangent observations,24FDrows per variant, columns25/26/27:
maximum errors7.689e-8at1e-3and7.683e-10at1e-4. Negative-head water
perturbations follow the constitutive tangent; positive-head theta stays fixed.
Full macro columns include the off-diagonal25to26water-level contribution.
Instrumented/uninstrumented native endpoints are bitexact. Existing1iteration
negative control restores the entire owner; retained-backend retry equals fresh
direct. Two hotsteps equal own cold continuation.181unit default coherent
closure and19existing routes per O0/O2preserve all prior native bytes.

One unchanged original day2to3.002request now reaches2.652then naturally
refuses at surface node1. Independent original initial-to-that-origin inventory
residual9.344e-11cm; the entire outer refusal restores its origin exactly.
The full day did not complete. Evidence:
PRIORITY04_PARTIAL_PERCHED_RECEIPT.json in the central macro evidence worktree.
