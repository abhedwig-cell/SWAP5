# Zero-work numerical-hint continuity

`previous_jacobian_carry_patch.patch_shared(owned_copy)` follows immutable phase2 `previous_jacobian_patch`, before transfer-cache/profile. Existing flags/defaults/public types are unchanged.

The original phase2 loses hint availability if a SAME-request warmstart converges on its first base without reaching BEFORE_FD. The additive patch retains finite prior rawJ/key only after evaluating the CURRENT base and matching its complete final numerical key. Publication still occurs only after the original fresh FULL comparison and all original sign/admission gates. No physical result or lagged flux is carried.

Stable profiler marker `! OPERATIONAL_PREVIOUS_J_ZERO_WORK_CARRY` occurs inside the successful finite/key-match branch, immediately before retaining the local numerical metadata. It does not itself claim produced publication.

Frozen phase2 O0/O2 tests reproduce the old result: iterations1, FD builds0, fresh FULL1, hint unavailable. The postimage has the same counts, hint available, and exact original rawJ/key words. Complete physical payloads are byteexact before/after for defaultOFF and enabled controls per optimisation; all prior missing/NaN/key/pivot/merit/negative controls pass. No current image, NativeDispatch or field trajectory was modified.

Run `python -B app/operational_b2/tests/previous_jacobian_carry_run.py FROZEN_PHASE2_O0 FROZEN_PHASE2_O2 ALLOCATED_O0 ALLOCATED_O2 NEW_PROTECTED_PROOF`. Owner objects are compiled once per opt; old Shared object and executable are preserved before compiling/relinking only its additive body change. Source/executable hashes and raw locator are in PREVIOUS_JACOBIAN_CARRY_PROOF.json.
