# SCIENCE65: actual Reference water packet for energy coupling

Prospective contract, baseline a77385e17a9a30e57cb3c63fff2516af19e13270 on
integration/f-ci-canonical. This is a prerequisite to a coupled energy owner,
not qualification of that future owner or of whole SWAP energy.

## Local residuals

Use the actual typed production HeadCalc through Reference Richards, explicit
default MvG, zero-root source/sink and fixed-flux top providers, prescribed-flux
bottom mode2, nonmacro, conductivity mode0 and no numerical warm guess. First
select only a manufactured two-cell warm-water experiment. Synthetic hydraulic
coefficients are verification input, not a historical field calibration.
No old standalone HeadCalc object may substitute for this different typed ABI.

Observe the actual worker-owned final Kmean and head gradient. Downward interior
flux is Kmean*gradient; top/bottom are minus the native upward-positive rates.
For this explicit mode0/no-Picard policy conductivity is evaluated at the base
head and held during the interval; the gradient uses the candidate head. This
is the actual semi-implicit discrete Darcy flux, not a fully implicit endpoint
K(H1) evaluation. Require mean method1 and refuse consistent-K/Picard/warm-guess
routes in this first observer. Independently recompute MvG K(H0), the arithmetic
mean and candidate gradient within1e-9 cm/day; report the K(H1) difference as a
time-level diagnostic, not as a fabricated native nonlinear defect.
The immutable packet contains these actual integrated fluxes in kg/m2, actual
head without a pressure clamp, raw start/end theta, geometry, and separate
source/sink packets. One cm of water is ten kg/m2. For every cell compute
10*dz*(theta1-theta0) - (face_in-face_out+source-sink).
Require abs residual <=1e-12 kg/m2, and the same fixed bound on its difference
from ten times the actual integrated native equation residual. Require the
column residual <=1e-12 kg/m2 too. Opposite cell errors must not cancel into PASS.
The initial exploratory1e-13 cm/day native convergence request reached a
floating-point floor (actual local4.48e-13/8.70e-13 cm/day after64iterations) and
was refused; retain this negative result. Select the existing focused Reference
test policy1e-10 cm/day for the next producer. At the fixed dt=1e-4day and N=2,
its worst summed native contribution is2e-13 kg/m2, strictly below the unchanged
1e-12 packet budget. Head tolerances stay1e-13. This is a declared numerical
policy, not a change to solver physics, endpoint values or packet acceptance.
The existing continuity reconstruction may be compared as a diagnostic; it must
never replace the independently observed Darcy flux or be fitted to heat closure.
Reject missing/nonfinite data, failed solve, wrong provider/route and unsupported
shape/configuration before publishing a ready packet.

## Full energy contract for the subsequent coupled owner

Reuse literal63 caloric laws and admitted proofs while their dependency bytes
remain unchanged. Bind the same actual water packet and endpoint inventories
at hydraulic and thermal boundaries. Do not silently overwrite an endpoint with
a continuity reconstruction or infer actual pressure from water content.
Use U=Csolid*T+Ml*cw*T+Mi*(ci*T-Lf)+Mg*cg*T and independent exterior
atmosphere/precipitation/vapor/bottom-water/heat/source/gas ports. Cancel shared
surface-water and conductive ports exactly once. Preserve existing1e-5 J/m2
energy and1e-12 kg/m2 water bounds, declared temperature/interface budgets and
origin/cumulative checks. No residual correction source or relaxed tolerance.
Unknown heat donors refuse. Warm soil only initially; active freezing and
pressure feedback require another explicit pressure/ice owner. Measured H and
a declared saturated matric reference are separate roles.

## Internal rollback

The packet observer has no physical state, I/O or global mutation. Refusal leaves
all caller inputs unchanged and yields no ready packet; valid immediate retry
must match a direct call. Test actual failed Reference solves and late packet
refusal separately. These tests do not establish whole coupled rollback.
The later parent must stage both hydraulic and thermal candidates privately,
publish only after every mass/energy/phase/interface gate, test genuine late heat
refusal and direct retry, and serialize all own physical state for exact cold
continuation. Numerical scratch/caches must not substitute for physical restart.

## Selection and claims

Local checked O0/O2 first, small provider closure, original compiler flags and
source hashes recorded. Bound each component process to30 seconds and a small
two-cell sequence; no broad old periods or unrelated RossFast campaign.
Independent reader must recompute from raw numeric observations rather than
trust a producer PASS caption. Later native selection/admission requires its own
persisted source/dependency owner and real current actors.

Default B1 repair is not selected: no original/default defect has been established.
Core/practical release retains its existing admitted authority. Historical
scientific equivalence, whole SWAP energy, universal private rollback and this
future joint energy coupling remain NOT_QUALIFIED. SWTILL=1 with SWBOTB=9 remains
excluded, including controls; actual selections must remain zero.
