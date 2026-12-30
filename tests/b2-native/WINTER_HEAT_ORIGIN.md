# Caller-owned native heat origin cache

The seasonal outer iteration repeatedly used the same immutable heat origin
but rebuilt native PG62 context, prior and SF0/m0 for every thermal trial.
The additive opaque `b2_winter_heat_origin_t` owns these native objects for
exactly one caller interval. It is numerical workspace, never physical state
or a restart field. No phase/enthalpy formula or solver gate is changed.

`trial_b2_winter_heat` and `probe_b2_ground_heat` accept a final optional
`origin_cache=`. Its key contains exact IEEE64 representations of duration,
geometry ID/dz/count, the complete hydraulic coefficient table, caloric stock
parameters, theta0/T0, identity, and explicit phase-domain mode/bounds. A valid
but different origin is rejected without rebinding. Current forcing, theta1,
water/gas ports and contacts remain trial data and are validated natively.
Native SF1 and gas1 are rebuilt for each current candidate.

The cache is populated only after a successful thermal trial. Rejected forcing
leaves a fresh cache empty; stale requests leave a valid cache unchanged.
Warm E08 bypass does not construct an unused PG62 origin, and a supplied stale
origin cannot bypass validation through the warm route. Native private copies
own all data; there is no saved/global state. Local temporary pointers are
explicitly nullified and do not have declaration initializers/implicit SAVE.

`b2_seasonal_numerics_t%cache_heat_origin` defaults false for existing callers.
When enabled, the compositor creates/resets one local cache on entry and reuses
it only across this interval's discarded outer trials. A retry or following
interval starts afresh. Callers must never persist the numerical handle across
accepted intervals. `clear_b2_winter_heat_origin` and its read-only inspector
make this lifecycle explicit.

The Newton adapter forwards the cached native
`profile_gas62_prepared_prior_t` to PG62's optional `prior=` preparation API.
That owner checks its complete c/s/material/origin/generation signature and
still validates each current forcing. Default preparation and the original
public PG62 solver remain available.

`winter_origin_driver.f90` passes O0/O2 exact temperature, phase inventories,
iterations and real128 E13 parity for successive forcings and changed theta1
with actual gas replacement. It checks stale material/coefficient/geometry,
theta0/T0, owner, duration and domain-mode refusals, failed-first-trial
nonmutation, warm validation and valid recovery after all rejected trials.

`seasonal_probe 60 continuous-fog cached-origin` and the same executable without
the final flag have byte-identical complete Full Richards/shared-atmosphere/
PG62/PW31 output at both O0 and O2. This includes nonzero dry condensation and
airborne condensate, unchanged iteration counts and independent whole budgets.
These are numerical-equivalence checks; actual-case speed must be measured
separately with the same executable and original input packets.
