# Exact native paired phi common subexpression

This opt-in frozen-copy optimization changes no physical equation, parameter,
domain check, quadrature node/weight/panel, accumulation order, sampled stability
grid, root selection, neutral route, cache identity or admission gate. It adds
one private pure helper and no public type/API. No canonical source is edited.

The paired native Gauss loop formerly called `phi(z*inv_l,scalar)` and
`phi(z*inv_l,.true.)` separately. Actual GNU O2 source553 assembly retains two
calls (log_integrals offsets0x8f6 and0x946), and the native phi body calls exp
or pow on each visit. The new helper evaluates that same deterministic common
term once. The stable momentum/scalar formulas retain their literal operations;
the unstable scalar remains the square of the same native momentum value.
Signed zero and the zeta2000 cutoff retain the original branch tests. A paired
call with scalarTRUE still receives scalar phi in its first sum. Unpaired calls
retain the original phi invocation and formula literally. Both Gauss sums keep
their original multiplication/addition association, order and corrections.

API: `paired_phi_patch.patch_transfer(independent_frozen_transfer,enabled=True)`.
The default enabledFALSE leaves source bytes untouched. Apply after the existing
sampled-transfer and constructor-memo source transformations, before compilation.
Unique anchors, duplicate refusal and independent nonlinked/nonGit ownership
guards fail closed. No build.py hook is installed by this component.

The paired O0/O2 tests first compile the real production module and compare its
public .mod bytes old/new. They then expose private phi/log_integrals/at_stability
in BOTH test copies only, without modifying their bodies. These test-only export
bytes are not the module linked into a native model. Full native result records,
all scalar/both logical combinations, stable/unstable/neutral/signed-zero/tiny
inputs, cutoff neighbors, multiple panels and canopy/bare geometries are compared
as binary words. The existing actual three-anchor sampled-root regression is
also required to have identical output. Primitive CPU timing is clock-quantized
and does not establish a model or population speedup.

The optional field-only phase uses the exact frozen553/exe5a6f047f image and
274-object response file. Exactly one transfer object is recompiled with the
original production command; its .mod must match the original before relinking
with the other273 unchanged objects. Old and new each run the original Bare
inputs until one complete flushed native day, then receive a controlled stop.
Full accepted day1 Daily and boundary bytes, strict daily component gates,
original input/MASTER packet hashes and retained object hashes must match.
Reported day1 native cumulative timings are separated from launch/poll/stop wall
time. This proves one healthy-day preservation and reports only that timing;
it is neither a complete-cell admission nor a population throughput forecast.

The first unit fixture correctly hit the original bare-geometry guard because
its height/LAI were nonzero. The fixture was corrected to the required exact-zero
bare topology; no native validation was changed.
