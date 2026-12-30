# Operational FULL one-sided finite differences

`operational_one_sided_fd_patch.patch_shared(path)` applies to owned frozen Shared
copies after existing constitutive/probe/phase/retry hooks and before geometry memo.
It adds request logical `operational_one_sided_fd=.false.`. `patch_boundary(path)`
sets it on the existing local CURRENT request clone; no canonical main edit belongs
to this generator. All type-dependent objects require a coherent rebuild.

Default OFF is the original code. Both valid sides retain the literal centered
formula. Only CLEAR/dry1/dew1, topology0 and non-reference solves may recover the
original reason2 when exactly one side has statusOK and the other actually refuses.
No side is reevaluated or synthesized. The base and surviving side must be existing
FULL constitutive views, not numerical-only packets, with available native wet and
ground phase receipts, produced PW31 and admissible E13. Selected current material
charts, wet/ground/dry/air phase classes, dew presence, empty/bare/canonical-heat flags,
wet-area class and uptake-presence flags must match. Otherwise the original refusal
continues. The existing forward/backward formula is used unchanged; the failed side
is not read for derivatives or physical material. Final FULL surface/sign/root/water/
heat admission gates remain the original authority.

## Actual cause and targeted component

Frozen source05 Wet failed at8143487.9999994300 s, dt575.99999886006117 s.
An output-only replay changed only Callback and Shared IO objects; all270otherobjects,
all8input files, both accepted boundary/daily CSVs were byteexact. Original exe:
70fe889c9683c26f126b4140c64fc10e3599f6ea0589480b0fc6900c1d5f134d.
Raw receipt and source pins are retained under WORK/wet05-clear-fd-trace-native.
The original receipt's null base_exe field is preserved; SOURCE_PIN separately hashes
and verifies the actual BUILD executable. General failure tracing was OFF.

The final CURRENT warm CLEAR retry fails at iteration3, humidity column5. Plus is
FULL/status0 with native PW31/E13 admissible; minus is native SUPPLY3/Shared2.
The stored rule for dew_model1 requires both statuses0, so it discards the valid plus
side. Both points have observed_vapor_mismatch FALSE and negative vapor potential;
this captured failure is not caused by the new positive-vapor PE-binding guard.
Earlier private numerical failures also exist and are explicitly outside this
FULL-only fix. No Brat/SAT-dry2 coverage or global-root claim follows.

The component uses the exact captured current ground inputs and potentials for
base/plus/minus. The genuine native wet callback recovers the captured throughfall
words from the water-conservation inverse within8neighboring wet-demand words.
No produced flag is fabricated; native PW31/E13 produces the wet/ground receipts.
The observed minus SUPPLY refusal must remain. The helper is tested for defaultOFF,
numerical-only packets, changed charts/air phase and failed E13. Captured physical
residual vectors check the existing forward formula. This is the exact public-port
FD fixture, not a reconstruction of the complete atmosphere/RSL request.
