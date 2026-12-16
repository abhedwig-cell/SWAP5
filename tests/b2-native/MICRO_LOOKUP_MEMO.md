# Invocation-local MICRO lookup memo contract

Pre-implementation contract, 2026-12-16. Scope is numerical reuse of exact
successful table outputs inside ONE De Willigen invocation. No physical law,
lookup arithmetic, demand cutoff, bracket/Newton tolerance, source stress,
independent soil/root certificate or full coupled gate changes.

General native API gains optional `cache_matric_lookups`, defaultfalse, and
optional honest lookup counters. Existing valid prepared B2 root-environment
calls opt in only after their unchanged environment-key validation. Other
callers keep the reference path. Existing physical result/diagnostic fields
remain unchanged.

Each active-node slot is local to this call. Full key: the immutable `tables`
binding for this invocation, actual node/table index and exact64-bit head bits.
Only original native statusOK `(MFP,K)` values can populate a slot. No SAVE,
global, pointer-identity or hash-only cache, and no reuse across calls/trials.
There are exactly two bounded keys per node: immutable setup H/phiav/K and
the last successful changing Newton head. The first is not evicted when X
changes, since every root-pressure residual restarts X=PAV. The earlier
one-last-key control is retained separately; its normal hit count was only3/110.
Nonfinite/failed lookups never populate a slot. Setup phiav/K may seed the exact
initial H lookup. Only numerical inner-Newton lookups can hit; independent
soil-balance and published-pressure certificate lookups stay native and fresh.

Tier2 prepared geometry and NEXT-only Newton hints are NOT implemented.

Before default/operational enablement, freeze the owned Git postimage and
prove O0/O2 reference/memo physical words and statuses, preimage/default parity,
normal uptake/zero stress, source small-demand metadata, cold/dry/invalid heads,
changed table/node/head-by-ULP, subnormal heads and call-reset isolation. Counters
must reconcile requests=nativeevaluations+exacthits and show final certificates
fresh. Keep actual application image/C1 guards unchanged. No model speed claim
follows from component counts; actual paired timing needs its own bounded test.

Implementation/proof pending at this contract commit. The live139 profile that
motivated it measured34 lookup PCs, not table builds, and26 De Willigen residual
PCs; no DLL caller attribution was measured.
