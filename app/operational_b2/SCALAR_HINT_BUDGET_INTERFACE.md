# Detached scalar numerical-hint work budget

This bounds only `SCALAR_COORDINATE_HINT_ONLY` recovery after the CURRENT
operator has failed. It changes the numerical search recipe, not any physical
equation, tolerance, native RWU loop, timestep, root selection or admission gate.
Exhaustion means **numerical hint unavailable**, not absence of a physical root.

The recorded Kalm source752 failure spent 938.4150766 seconds inside this
unadmitted recovery. Twenty outer scalar samples expanded into approximately
6.94 million Shared evaluations. This motivates an explicit finite work policy.
The proposed production cap is 20,000 aggregate work units: one per Shared trial
entry, native residual evaluation, or reduced-search entry. It is an operational
numerical budget, not an ET fit or a predicted field speedup.

## Frozen-copy API and order

Apply the NEW generator only to independent external owned copies:

1. `patch_shared(shared_path)` after the existing Shared generators/profile and
   warm double-sign hook; before any later geometry-memo transform if rebuilding
   from upstream source. The independent budget module is emitted before Shared
   in the same source/object. No new object or NativeState dependency is needed.
2. `patch_ground(generated_ground_closure_path)` after its existing generation
   and scalar-search flag resets.
3. `patch_canopy(generated_canopy_closure_path)` after existing generation.
4. `patch_boundary(boundary_path, work_cap=20000)` for explicit production opt-in;
   the default `work_cap=0` is disabled. The public Boundary signature is unchanged.

All request-dependent objects must be recompiled: the request has a new borrowed
pointer, numerical-only tag and cap. Existing results have no budget pointer.
Git ancestors, links, duplicate/missing source anchors are refused.

## Lifetime and failure contract

Boundary explicitly clears the pointer/tag on its physical CURRENT request.
The wrapper initializes one automatic TARGET only on its private, context-free
scalar clone. Recursive and reduced-search clones borrow that same target and
cannot reset its counters. Material contexts are absent on the active route.
No result, material context, geometry cache or accepted hint retains the pointer.
Fresh CURRENT recertification uses the original untagged CURRENT request.

Nested checks precede pointer dereferences. The opaque default handle is already
unavailable; an explicit initializer is required. NULL, untagged or zero-cap
requests do not consume work or modify old counters. A successful last allowed
unit remains legal until a further work request actually exhausts the budget.

Exhaustion yields status/reason131 (`NUM_HINT_UNAVAILABLE`) and unwinds the scalar
scans/fallbacks. All numerical physical receipts are cleared. The wrapper forces
the scalar seed unavailable even if a previous scalar sample had produced, and
retains the original failed CURRENT surface and immutable stocks/carries. It
does not manufacture a produced hint or invoke a bounded physical CURRENT solve.

`OPERATIONAL_SCALAR_HINT_WORK_BUDGET` reports used, limit, entry/evaluation/reduced
counts and status for each active scalar recovery. Existing physical output and
native final certificates remain authoritative.

## Qualification

The paired O0/O2 component checks default full physical-word parity, aggregate
small budgets, an uninitialized handle, detached-NULL parity, immutable origins
and original CURRENT-refusal retention. The component uses native scalar and
composed closure bodies; it is not an actual Kalm chronology replay or full-field
qualification. Final field correctness, runtime and population capacity remain
separate gates. The companion checks JSON binds actual raw receipts and sources.
