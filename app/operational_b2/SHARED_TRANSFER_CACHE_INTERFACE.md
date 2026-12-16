# Exact local transfer query integration

`shared_transfer_cache_patch.patch_shared(path)` applies to an owned frozen
Shared source after `shared_probe_patch` and `quasi_newton_patch`, before the
profiler. Compile the unchanged native atmospheric transfer module, then
`mod_operational_b2_transfer_cache`, then Shared. Do not duplicate the native
transfer owner. The cache provider and its fourteen actual-request controls
are committed at `265f900b175`.

Each recursive Shared trial owns a private optional query workspace. It is
forwarded through private full/numerical evaluators; it never becomes a
physical output. Only the existing constitutive-probe flag plus a ground
context activates memoization. Default/full-reference callers retain the
direct native path. There is no cross-interval or cross-branch history.

Construction is lazy at the original native callsite, after all preceding
gates. It snapshots every fixed parameter, reference-air value and optional
geometry. Its neutral validation result never replaces the actual query.
Exact IEEE node temperature/humidity keys reuse successful complete native
results; all misses and failed constructions still call the original law.
No interpolation, frozen conductance, equation, threshold or phase result is
cached. Final full native phase/root/energy certificates remain unchanged.

The profiler measures the entire query including construction/hits/misses.
Test-only counters are inserted into owned provider copies, not production.
The corrected coupled O0 and O2 controls each exercise 1,244 eligible queries,
584 exact hits, 660 misses and 28 neutral constructor queries. Both FD calls
on a semicolon line forward the workspace. The initial partial-coverage proof
(836 requests) remains recorded separately. The full physical receipt stream
is byte-identical to its uncached control within the compiler optimization.
`SHARED_TRANSFER_CACHE_CHECKS.json` records the receipts and all nine generator
stages, including the separately owned chord hook. Component and field performance
must be reported separately.
