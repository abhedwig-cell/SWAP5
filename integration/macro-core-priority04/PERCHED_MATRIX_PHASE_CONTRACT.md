# Consistent local matrix phase and perched infiltration

Original fixed candidate230stops at300.366. Full/half source admission passes;
Newton stagnates at cell33with O(1e-3)cm/day residual through30iterations and
the unchanged retry ladder. Original current rates242show perch bottom index
32/33switching while local h remains negative near-.265cm. Domain5Darcy
exchange switches between about.002296cm/day and zero. No mass loss or missing
temporal budget is established as the cause.

Frozen original owner244/246holds all other heads, accepted macro/history,
origin K and coefficients fixed. Constitutive-consistent probes ±1e-2to±1e-8
around h33=-h32=-.24407144811748824cm move the interpolated lower perched
surface through the cell boundary. The whole-cell mask gives a nonvanishing
.002246429cm/day gap. An independent manual6.32/6.33Darcy expression agrees
with the unmasked process to roundoff on BOTH sides. No hydraulic step or
committed state mutation occurs in these probes.

The mask alone is insufficient:248negative retains a second h=0gap. The
current saturated-source composer keeps only matrix-to-macro flow from its
perched SATFLOW result and drops its computed macro-to-matrix component.
Untouched original MACRORATE explicitly calls SATFLOW(2,id,NumNod,
ICpTpPerZon,...) for outgoing saturated exchange, covering perched cells too.
The manual6.35explicitly permits infiltration into a perched saturated matrix
when hmp>hmt. This second omission is a port composition defect; the first
whole-cell mask/negative-head mismatch also occurs in the source formulation.
Keep these diagnoses distinct. Do not repair only the observed negative head
and shift the same finite gap to zero.

Predeclare one explicit corrected physical option, consistent_matrix_phase,
default false. Select local negative-head cells for the existing unsaturated
operator, regardless of groundwater/perch integer masks. Nonnegative heads
use the existing saturated operators; add the disjoint perched macro-to-matrix
component exactly once to the saturated outflow potential. Do not change any
conductance, geometry, origin-K rule, source amount, limiter or balance budget.
The sorption history must consume the same selected absorption result, including
negative-head partial cells, with existing end-event resets for saturated cells.
Propagate the same local tangents and shared limiter derivatives without
doublecounting ordinary and perched contributions. No new persistent stock,
solver, timestep rule, reduction retry or tolerance change.

Name the physical candidate separately (local-matrix-phase-v4), original
application ID509701. Preserve509601and all its negative/full-prefix evidence.
An isolated changed-model trial uses an explicit typed physical state transfer
from the original accepted owner into a freshly certified509701owner at the
same clock; never forge/relable an old certificate or call it an own restart.
The original state and all active process histories must remain byte-exact.

Qualify frozen geometry and h=0limits against independent expressions, tangent
FD including applicable minimum-stock coupling, the original refused interval,
actual rejection/rollback/direct smaller retry and own509701cold. Then one
short original trajectory through this context and, if it passes, one fresh
original481day candidate. Same O0/O2,20seconds per native route,30Newton,
4backtracks/4retries/16transactions and all existing mass/temporal guards.

## Own-original-initial qualification after the transferred-context refusal

The300.460refusal is a valid own continuation of a typed transferred old-model
state; do not erase it. It is not the trajectory of509701from original day0.
The corrected phase selection can alter the preceding history. Establish the
required new-model own65/66context with one fixed original-initial prefix to
67.002, O0/O2and linked every-prefix original-initial inventory. No old-model
checkpoint, state transfer or inherited509601day65PASS may seed this prefix.
Stop on the first failure and retain20s per native route and all existing
budgets. Qualify selected own65/66/67cold boundaries only if actually reached.
This prefix is a separate necessary application gate, not permission to rerun
a481day campaign or to promote the transferred short failure to PASS.
