# Request-local native transfer geometry experiment

Contract checkpoint: optional caller-owned `b2_transfer_geometry_t`, prepared by
`prepare_b2_transfer_geometry(p,g,status)`, may be supplied as the trailing
argument to native transfer trials. Absence preserves the existing route. The
opaque context owns only immutable parameter-dependent calculations, with an
exact key of all15 real parameter words and both physical branch booleans.
Unprepared/stale/nonfinite contexts refuse; trials never mutate the context.
No global state, donor temperatures/humidity, inverseL, beta solution, returned
resistances or physical acceptance history is cached.

Canopy quadrature limits and RSL decay depend on the CURRENT beta/inverseL.
They cannot be reused across stability evaluations. At one stability evaluation
the momentum/scalar integrals have the same limits and Gauss nodes: pairing may
reuse the exact node/decay values while retaining each original accumulation
order and arithmetic. Bare quadrature geometry depends only on roughness and
reference height, making precomputation potentially possible. Neither precision,
physical equations, stability tolerances, phase rules nor guards may change.

Before a caller opt-in is considered, compare ALL native result words against
the original committed implementation and the absent-context path, including
reference bisection. Use actual accepted Helsinki/Kalm native atmospheric
profiles, explicit stale-key/branch/refusal/retry tests, O0/O2 and separately
timed constructor/native repeats. Report call counts and actual measured scope;
primary-PC samples in quadmath are not evidence that transfer accounts for all
quadmath time. No full application or population speedup is implied by a bounded
transfer microbenchmark. Runtime/shared surface/app wiring is outside this step.

## Implemented and bounded measured result

Preparation also accepts optional `paired_quadrature` (default true). False is
an ablation that reuses only immutable constants, keeping separate integrals.
Both public optimized and reference-bisection trial APIs accept the optional
opaque geometry; it is never modified. The exact key includes even diagnostic
parameters such as BLH and wind, so any changed parameter bit refuses rather
than silently relying on a narrower dependency assumption.

The retained 14 public requests come from actual accepted Helsinki grass Feb1,
Kalmthout wetland January and bare-ground August intervals. Selected source CSV
SHA/row, original case width and phase geometry and accepted ra/rb/rf words are
retained in `transfer_geometry_actual.json` and the input file. ALL31 result
words match the original committed fb8ea source for optimized and reference
bisection, and cheap-only/paired preparation matches absent-context results.
All14 original accepted ra/rb/rf are reproduced word-exact. The17 stale parameter
and branch keys, empty context, nonfinite trial and failed-then-repeat controls
pass at O0/O2. These public atmospheric requests do not reconstruct private soil,
root or restart state.

The final ablation times four routes on each request, each10000 times:560000
native transfer calls per optimization, plus14000 TIMED constructor calls
(each constructor includes an actual native neutral validation trial). Windows
CPU_TIME granularity is .015625s; individual short timings must not be interpreted
as exact constructor costs. No wall-time/RSS/whole-model scaling inference is made.
O2 aggregate CPU seconds: old source8.921875, current absent-context9.140625,
cheap-only9.046875, paired7.25 (18.74% less than old;1.231x). O0:13.78125,
14.4375,14.703125,11.421875 (17.12% less than old;1.207x). Constructor aggregate
is .046875s O2/.109375s O0 for14000calls. Fixed route order, machine contention
and timer granularity remain benchmark limitations. The earlier3-route exploratory
measurement gave18.6–19.4% transfer CPU savings; the final retained4-route ablation
confirms that pairing, rather than cheap constants alone, supplies the benefit.
The absent-context implementation has a small observed CPU overhead versus old
source despite exact words (about2.5%O2/4.8%O0 in this run); no claim of an unchanged
performance baseline is made.

No integral values, beta, inverseL, Sc or donor fluxes are cached. For bare soil,
this implementation only pairs same-node momentum/scalar quadrature; it does NOT
precompute persistent quadrature grids. For canopy, current stability-dependent
limits/decay remain freshly computed at every stability evaluation. Current
Gauss summation order/arithmetic and all native root/finite-domain gates remain.

Suggested NEXT scope, not implemented here: one caller-local context per shared
surface Newton branch and one per reduced-curve solve, passed through evaluate,
FD and line search. A numerical request opt-in false by default preserves the
reference route; no interval history or new CLI is needed for this bounded next
comparison. Conditional wet balances already consume evaluate's actual rb/rf.
All shared/runtime/app files are untouched by this provider experiment. Coupled
word parity, actual call counts and full application benefit require their own
future same-source proof before any production recommendation.

Preparation validates through an actual native neutral trial. If this numerical preparation refuses, a future acceleration caller must retain the original unprepared trial as fallback; preparation must not introduce a new physical exclusion. Passing a known stale/unprepared handle itself remains fail-closed. Persisted-source match and unchanged-binary1000repeat reruns pass at O0/O2; native result lines match the full benchmark exactly (CPU timing lines are deliberately not compared).
