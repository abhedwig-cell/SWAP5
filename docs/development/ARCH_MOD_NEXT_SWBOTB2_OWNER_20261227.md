# Independent SWBOTB2 bottom-boundary owner (candidate)

**Recovery checkpoint, not admission or canonical merge.** Parent `c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce` (draft #2136), tree `ba27df278408b3adfa9938a75c9a95f8abbb6966`. Live canonical remained `a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5` at selection. This is a separate candidate branch, independent from literature-register work.

## Change and scope

The 8,878-line serialized Reference backend was a high fan-in/fan-out owner (101 distinct `mod_` imports, 85 source/application users from the pinned working-tree graph). Its legacy SWBOTB2 seasonal sine/table forcing owner has no physical solver dependency. Move the control type, six public constants, four type-bound methods and four private helpers to `mod_fmr_legacy_swbotb2_bottom_boundary_provider.f90`; the original declarations and procedure bodies are preserved, with only two unrelated private Reference numerical constants left in the original module. Backend re-exports the original public names to preserve existing source callers. No forcing formula, timing, dry-head guard, mass gate, restart word, policy or numerical tolerance is changed.

The new owner imports only `iso_fortran_env` and `ieee_arithmetic`. The native standalone driver checks exact start/end forcing semantics, calendar boundary, absent time coverage, current-state dry guard, post-dry normal route, table clamp/interpolation/knot, malformed time, control invalidation and independent copy. Executed locally with GNU Fortran 14.2.0 at O0/O2, byte-exact stdout and stderr. This is manufactured process coverage, not field validation.

## Pending native corroboration

Baseline and candidate existing ARCH-MOD01 real hydraulic, macro, macro-switch-supported and restart drivers must pass and compare exactly on the same compiler and flags. Compare the public compatibility import to the independent owner on the original baseline and candidate. Check the original file-driven seasonal route separately where historical source assets permit. Do not waive literal historical DATAQUAL12/15 seals or report formal admission. Existing older explicit `tests/fpm` compile lists predate the parent candidate's policy/contract split: they lack those required modules; this checkpoint does not rewrite historical scope or claim those scripts currently build. The active dynamic resolver discovers the new provider. No hosted workflow is requested.
