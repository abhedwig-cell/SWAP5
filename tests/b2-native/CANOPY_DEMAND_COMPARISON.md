# Native canopy demand observability comparison

This component is an experimental comparison, not a coupled-interval admission
or a qualification. `compare_b2_phase_canopy_demands` calls the actual
`trial_b2_phase_canopy` twice. Native analytic allocation, PW31 inversion and E13
calorics remain the sole physical owners. No saved state or physical floors are
introduced. Original callers and the runtime raw-EW reference test are unchanged.

Both operators receive the SAME original base stock/temperature/snow tracer,
capacity, caught precipitation and donor temperatures, CURRENT dry demand and
liquid/ice material inputs, node vapor donor temperature and supplied CURRENT Qc.
Only the unweighted wet potential differs. Qc must be the actual phase trial heat
receipt; this wrapper neither recalculates heat to achieve a target temperature
nor substitutes Rn-H for that receipt. The `current` result must reproduce the
caller's actual native component call. Inconsistent dry allocation or any native
refusal makes `comparison_valid=false`; no inputs are adjusted to force success.

The result reports raw differences, with no acceptance tolerance or full-physics
`produced` flag. `comparison_valid` means only that both native component trials
and their native enthalpy observers succeeded. The caller owns existing mass and
energy tolerances and the full CURRENT surface, hydraulic/root endpoint, thermal,
phase, node, transaction and independent whole-interval certificates. Raw potential
EW need not be identifiable when actual material effects are identifiable. A
small component difference alone cannot admit a coupled trial.

Water rows (mm), columns previous/current: signed wet vapor; dry condensation;
retained liquid/ice/snow-origin ice; throughfall liquid/ice/snow-origin ice;
native gross source-out liquid/vapor/ice. Mean wet fraction is reported separately;
its surface-radiation/sensible consequences require fresh actual surface evaluation.

Energy rows (J/m2, real128): final total stock; source-out liquid/vapor/ice;
source-in liquid/vapor/ice; applied heat; native true exterior including heat;
left then right face enthalpies liquid/vapor/ice with signed native orientation;
net conduction; retained liquid/vapor/ice stock enthalpies. Channelwise reporting
prevents opposing streams or phase energies from disappearing in a net difference.
Specific enthalpies and the exterior assembly use public native E13 observers.

The executable fixture uses the actual FIRST3600 microstore witness scalars:
S0=9.5105627908539419e-14 mm, C=.0035205771213248113 mm,
EWold=.12195300978782338 and EWcurrent=.12008632190118179 mm;
T0=15.647058833119763 C and vapor donor=22.433029340221683 C.
Qc is computed ONCE from the current allocation using the actual native heat-bound
helper, then passed unchanged to both comparisons. Both final stocks stay positive
(~1e-28 mm), overflow is zero, actual vapor differs 7.5731e-29 mm and maximum
material-energy channel difference is 6.4307e-11 J/m2. Native final T remains its
actual computed value; no mass or heat-capacity floor, temperature replacement or
subtraction-based retained-mass reconstruction is used.

Additional warm wet, rain/overflow and cold snow-origin-ice cases produce real
water/energy differences and therefore fail the witness's material-equivalence
criterion. Identity, NaN, zero-capacity, inconsistent current dry material, repeat
and unchanged-input tests are included. Direct current native receipts are checked
word-for-word. Run `python -B tests/b2-native/canopy_comparison_run.py OUTPUT
--opt O0` and likewise O2 in registered output directories. These are bounded
component proofs; they do not prove May17 coupled acceptance or annual performance.
