# Exact prepared-transfer memo

Experimental numerical optimization only. This does not change the sampled
constitutive segment, its anchor-dependent grid, transfer law, root selection,
or any physical admission gate. It is not a monotonicity or stability theorem.

Apply `transfer_geometry_memo_patch.patch_transfer` to the owned atmospheric
transfer copy **after** `transfer_root_continuation_patch`. Apply `patch_shared`
after existing Shared generators (including the profiler), and `patch_boundary`
to the matching owned operational Boundary copy. Generation anchors are strict.
No live canonical source is edited by this generator.

The new opaque `b2_transfer_geometry_memo_t` has one entry and caller-local
hit/miss counters. Its key is the exact bits of all fifteen constructor real
parameters, canopy/Bonan flags, continuation flag, anchor bits even when the flag
is disabled, and effective paired-quadrature flag. A miss calls the unchanged
native constructor. Only successful complete geometry/status results are
retained; failures are never cached. No node temperature, humidity, root,
physical state, flux, or last-query solution is cached.

Boundary owns an automatic TARGET workspace for each active invocation. Its
CURRENT request borrows a pointer to that workspace only during the invocation;
recursive Shared/FD/line/FULL calls use the same explicit workspace. Shared's
produced result retains a **value copy**, never that pointer. A later Boundary
invocation may copy the value from a distinct produced predictor/accepted hint,
then performs the complete exact-key lookup on its own CURRENT parameters.
There is no SAVE/global memo, and current-water results never select the anchor.
All lookup/copy/preparation work stays inside the existing LOCAL timer.

`operational_geometry_memo` changes both public request and result layouts.
Recompile every dependent object; old module/object ABI combinations are invalid.
There is no new runtime flag: normal callers retain a NULL request pointer and
the literal original constructor path. The operational Boundary installs its
explicit workspace. Public results and physical admission remain native/full.

`transfer_geometry_memo_test.py` proves native descriptor/transfer word identity,
complete-key misses, failure non-caching, and full coupled physical-stream
identity in O0/O2, rebuilding every component dependency. The separate
`transfer_geometry_memo_compile.py` compiles the actual common Boundary and all
subsequent native dependents using copied original-kernel prerequisite modules.
These are component/binding checks, not a chronological field qualification or
a measured population speedup.
