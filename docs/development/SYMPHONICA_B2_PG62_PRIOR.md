# Caller-owned PG62 prepared prior

The optional `profile_gas62_prepared_prior_t` stores native SF57 contexts for the original theta0 and native partition m0 at original T0. `prepare_profile_gas62_prior(c,s,prior,status)` validates the native state and constructs these once. `prepare_profile_gas62_temperature_trial(c,s,f,prepared,status,prior=prior)` reuses this private immutable material evaluation. Without the optional argument the existing interface remains valid and uses the same native factory. No phase, enthalpy or retention equation is copied.

Reuse requires exact equality of every original context/material/phase-domain/initial/prior inventory, generation, time, external ledger and ownership dependency. The signature is an explicit value image, not a probabilistic hash. A new forcing still runs native forcing validation, including exact water0/theta0 against the prior, and constructs native SF57 references for theta1 afresh. Different theta1, flows, heat, contacts or surface boundary data never reuse SF1. Invalid or stale preparation returns an empty unavailable handle. There is no global cache or accepted-state mutation.

The intended caller lifetime is one seasonal interval, sharing immutable c/prior across that interval's outer iterations. Caller integration and actual measured timing are separate responsibilities. This change does not assert a seasonal performance gain or cross-interval cache validity.

`tests/b2-native/pg62_prepared_driver.f90` tests warm, frozen and phase-front candidates against native reference E13 requests, caloric and mass ledgers, binding and real128 residuals by exact equality. It also checks unprepared prior, changed context/material/initial T/theta/water/identity/phase-domain and changed forcing theta0/water0 refusal. A changed theta1/source forcing rebuilds SF1 and preserves the reference fixture's native closed-pore-gas caloric refusal. Both O0 and O2 pass with runtime checks and invalid/zero/overflow traps; receipts and source/binary hashes are in [pg62-prepared-prior.json](b2-native-evidence/pg62-prepared-prior.json).

## Optional previous-outer temperature iterate

`trial_b2_winter_heat(...,initial_temperature_c=Tguess)` and
`probe_b2_ground_heat(...,initial_temperature_c=Tguess)` accept an optional final
numerical temperature vector. The existing native Newton already owns guess0;
its API and equations are unchanged. Physical r%temperature0, original material
inventory, context/prior/SF0 and immutable origin key remain untouched.

The hint is eligible only with the correct shape, finite values and current PG62
domain. An ineligible hint uses the original T0 path. An eligible hint attempts
the same native Newton; any failure retries from original T0 with every original
residual, E13 and E56 certificate. Origin cache writes still occur only after a
successful final physical trial; stale physical keys remain refusals. The warm
analytic E08 path and literal reference-iteration path ignore numerical hints.
Output-only initial_temperature_attempted/accepted are on the winter result
(probe exposes them through frozen). Existing default calls remain unchanged.

The caller keeps the last successful OUTER T1 vector local to one interval,
resets it at entry/retry, and leaves the first outer trial unseeded. It never
replaces physical T0 or copies a candidate into committed state. This hint is
separate from caching immutable native material/prior evaluation.

Focused O0/O2 tests retain exact m0/U0/T0/cp/href, exercise changed forcing,
shape/nonfinite/domain hints, poor valid guesses, failed/stale requests and
warm/cold probe forwarding. Five changed-forcing calls use37 final Newton
iterations from T0 versus15 from previous T1; maximum temperature difference is
1.39e-17C. The existing default origin-cache reference contract stays word-exact.
Four poor valid guesses converged without needing fallback in these fixtures.
See [native receipts](b2-native-evidence/previous-heat-temperature.json).
Actual same-source seasonal timing/branch/trajectory comparisons are a separate
requirement before selecting this numerical option by default.
