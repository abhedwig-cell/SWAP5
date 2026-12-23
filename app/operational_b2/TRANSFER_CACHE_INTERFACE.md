# Caller-local exact native transfer-query cache

Numerical memoization only. The existing native transfer module/API, physics,
solver gates, Shared evaluator and probe generators are unchanged.

`construct_operational_transfer_cache(p,air_c,air_q,cache,status,geometry)`
copies the complete native parameters, reference air and OPTIONAL opaque geometry.
The unchanged native neutral trial validates that exact snapshot, including all
native stale-geometry/parameter gates. No pointer to caller state is retained.

`query_operational_transfer_cache(cache,node_c,node_q,result)` uses the exact
two IEEE64 bit patterns as its key in an eight-slot local ring. Signed zero is
distinct; nonfinite inputs and failed results never enter the cache. Every miss
calls the SAME native trial with the owned snapshot; the native result is returned
unchanged. A hit copies the entire successful result, including flags/iterations.
Storage requires statusOK, produced and all21 native real fields finite.

`observe_operational_transfer_cache(cache,counts)` reports requests, hits,
query-native calls and constructor-native calls separately. Reference-oracle
calls in the tests are additional work and are not included in cache counters.

Integration contract: ONE local workspace per immutable recursive Shared trial.
Construct lazily at the first ORIGINAL transfer-call site, after the original
preceding gates. Constructor status never replaces or short-circuits the actual
native query result. Its neutral validation call is separately counted.
Construct anew after any fixed request/branch change; never persist it as physical
state, a global cache or a cross-interval cache. Keep the IEEE arithmetic mode
unchanged during its lifetime. Different node T/q always query the native law;
no interpolation or conductance freezing is introduced. Native conductance still
changes with the actual current node T/q. Integration remains with the Shared
owner; this change does not wire any caller or select a production mode.

`transfer_cache_patch.py` materializes the unchanged hash-reviewed native owner
and additive cache module into a NEW directory under an explicitly owned external
build root. Unknown owner SHA, Git destination, outside-root target and overwrite
refuse. It works after freezing the generator/module beside each other.
The standalone proof materialization contains an owner copy. An integrated
build must compile exactly ONE native owner, plus the additive cache module;
never compile both the existing owner and the identical standalone owner copy.

Focused O0/O2 checks compare every21real64/2integer/7logical result field with
fresh native queries, including14 retained public real-request records. Complete
stdout/result words are exact across optimizations. Additional controls cover
prepared/unprepared geometry, invalid/stale geometry, copied context ownership,
NaN, both signed-zero key coordinates, subnormal input and ring eviction.
These are component proofs; no whole-model speed or population qualification
is claimed. Compact receipts point to the protected original component outputs.
