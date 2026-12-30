# Previous-produced Jacobian hint (component candidate)

Apply `previous_jacobian_patch.patch_shared(owned_copy)` after immutable `quasi_newton_patch`, before transfer-cache/profile. Existing source owners and generators are unchanged.

Request flag `operational_previous_jacobian` defaults false and also requires phase1 `operational_chord_newton`. Request/result numerical fields are `operational_jacobian_available`, `operational_jacobian(5,5)` and `operational_jacobian_key(35)`. They never represent material state or a physical certificate.

`from_previous` clones the CURRENT request, copies only finite numerical J/key from a produced statusOK prior result, and retains original coordinate-hint/branch fallback behavior. Trial evaluates the CURRENT native base/key first. A matching prior J receives at most one alpha1 true-merit attempt; invalid/singular/nondecreasing attempts use fresh original FD at the same x. The original FULL end certificate/sign/admission gates are mandatory. Missing/nonfinite/key-incompatible hints are discarded. Changed dt/forcing need no equivalence claim: current residual and physical owners remain authoritative.

Latest raw J/key are stored separately from consumed/reused J and from physical base. Publish availability only after original produced admission and matching final numerical regime. No previous flux, provider context, stock, physical result or cold checkpoint is imported.

Paired O0/O2 component proof passes changed dt900 to450s/shortwave400 to420, missing/NaN/key-mismatch hints, zero-J pivot refresh and negative-J alpha1 merit refresh. Changed-request probes13 versus24 without a hint; fresh FD builds1 versus2. Every extra control has one fresh FULL check/match, native phase ledgers and unchanged immutable origins. DefaultOFF physical words are byteexact to phase1 per optimisation. O0/O2 full payload differences are signed zero only, counted explicitly; no whole-model speed claim.

Reproduce: `python -B app/operational_b2/tests/previous_jacobian_run.py ALLOCATED_O0 ALLOCATED_O2 NEW_PROTECTED_PROOF`. Exact frozen-source hashes, all native counters and protected raw locator are in PREVIOUS_JACOBIAN_PROOF.json. No full-field run was performed.
