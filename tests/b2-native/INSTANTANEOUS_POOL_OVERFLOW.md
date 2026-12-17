# Additive native instantaneous pool-overflow contract

The actual Jan12 grass callback rejected a saturated trial head of
52.06839678185cm with `active-runoff-outside-profile`: finite0.2cm capacity,
zero resistance,900s duration and positive native face conductivity. This
additive contract implements the already declared PW31 instantaneous overflow;
existing default provider routes and unsupported-profile refusals remain the
reference.

The B2 PW31 surface owner declares a finite free-liquid pond capacity and
instantaneous excess runoff. A zero resistance does not select an arbitrary
short linear-runoff timescale. The explicit `instantaneous_overflow` request
flag defaults to false. The Point81 binding exposes a final optional flag;
only the seasonal PW31 composition opts in. Existing callers retain the current
native linear/power runoff laws and every original refusal.

The bounded opt-in uses Point81's native fixed matrix conductivity, mean method1,
positive finite face conductivity/distance/duration, no macropore partition, no
implicit pond evaporation, and the explicit zero-resistance/exponent1 profile.
No external constitutive formula is copied. The native owner already computes
its unconstrained surface solution and final Darcy flux.

Let `dt` be days, `K` the existing face conductivity in cm/day, `d` the existing
top-node distance in cm, `h1` the actual trial soil head in cm, `P0` previous
ponding in cm, `q0` net surface input in cm/day (positive into the surface), and
`Pmax` the declared free-liquid capacity in cm. Then `p1=K*dt/d` is dimensionless
and nonnegative. Native `hstar=(P0+q0*dt-K*dt+p1*h1)/(1+p1)` is unchanged.

When `hstar <= Pmax`, preserve the existing no-runoff solution. When
`hstar > Pmax`, impose `surface_head=candidate_ponding_depth=Pmax`, integrated
`runoff_depth=(1+p1)*(hstar-Pmax)` in **cm per interval**, and
`d(surface_head)/d(h1)=0`. Runoff rate, if needed, is depth divided by `dt`.
The final upward-positive soil flux remains the existing native Darcy result
`qsoil=-K*((surface_head-h1)/d+1)` in cm/day. Thus
`P1=P0+q0*dt+qsoil*dt-runoff_depth` closes exactly to floating representation.
With fixed K the capped flux Jacobian is `dqsoil/dh1=K/d`; below the cap its
native head derivative is `p1/(1+p1)`. The kink is an explicit active constraint,
not a smoothed capacity or a mass/pressure floor.

PW31 remains the sole land-surface runoff mass and material-enthalpy owner.
The boundary's integrated runoff certificate must equal native PW31 runoff
(convert cm to mm by10), and is not subtracted a second time. PW31 exports the
actual liquid specific enthalpy at the native candidate temperature. Snow
retention remains excluded from free pond water. No unbounded internal pond is
allowed to increase infiltration before an external clipping operation.

Required checks: unchanged default rejection and rate-law controls; below/at/
above-cap cases; native water identity, nonnegative runoff, one-sided kink and
finite-difference Jacobian; malformed/unsupported bindings; repeated/discarded
trial invariance; actual PW31 mass/enthalpy equality; and a Full Richards capped
pond interval with independent whole water and caloric budgets before real-case
continuation. No native heat, phase, or solver tolerance is relaxed.

The focused `winter_overflow_driver.f90` passes O0/O2 with exact printed words.
It retains the original resistance0 refusal, legacy linear law, cap crossing,
head derivative0, finite-difference flux Jacobian, malformed modes/duration and
discard/retry checks. At the real failed trial head, integrated native boundary
runoff0.7798750113765cm equals PW31 runoff7.7987501137651mm; native E13 residual
is3.64e-11J/m2. The existing default implicit-conductivity derivative driver also
has byte-identical native output before/after this extension at both opts.

`seasonal_probe 60 pond-overflow` exercises actual Full Richards, native heat,
shared atmosphere and PW31 at saturated soil with10mm rain and a finite2mm
pond. O0/O2 outputs match exactly. Independent water residual is-4.51e-16mm;
independent caloric residual3.25e-9J/m2; actual boundary versus PW31 runoff
mismatch-4.25e-12mm at8.96834318mm runoff. The helper also repeats the discarded
trial from the same committed base. These bounded tests do not claim a complete
regional period; the fresh original grass chronology must be rerun next.

`winter_overflow_default_driver.f90` additionally checks the untouched default
linear/power laws at exponents0.5,1,1.7,2 and three below/above-cap heads.
For each opt, its full native output is byte-identical with the pre-extension
provider source; the native surface water identity is checked for every case.
