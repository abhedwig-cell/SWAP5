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
