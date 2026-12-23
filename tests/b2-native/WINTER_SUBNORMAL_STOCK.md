# Preserve actual IEEE inventories near underflow

The genuine emerged-maize run crossed the May14 changing-supply failure after
18586, then refused May15 16h. The preceding accepted canopy liquid inventory
was 3.9300764423420019e-314 mm at24.162731809304095 C. This is native analytic
exponential depletion, not an uninitialized scalar. The old bound returned
heat=-3.9693858121744208e-309 J/m2 with zero precipitation/vapour exchange.

The cause was the purported eight-ULP exhaust normalization. Fortran SPACING
clamps its return at TINY (2.2250738585072014e-308), even when actual adjacent
IEEE values are much closer. Both the bound and surface-pool bridge erased
the nonzero stock. The bound then cancelled its incoming enthalpy; the empty
pool correctly refused the remaining energy as out of range.

One shared `remaining_b2_pool_mass` helper now owns the accounting subtraction.
Only an actual normal-range evaporation exhaust may receive the existing
eight-ULP cancellation normalization, using the distance to NEAREST's adjacent
IEEE value. Subnormal stocks are never normalized to zero: every represented
positive quantum survives, and a real subnormal oversupply stays negative.
There is no water, heat-capacity or heat floor. Ordinary-range exhaust words
remain unchanged. The native PW31 inverse and E13 gates are untouched.

`winter_subnormal_driver` reproduces the exact old May15 bound/phase refusal,
then verifies unchanged inventory and zero required heat on the corrected
owner. Native liquid and ice tests span powers2^-950 through2^-1074, including
the smallest positive IEEE64 quantum. Genuine retained/over-exported tiny
amounts and the ordinary exhaust contract are distinguished explicitly.
Normal-range coupled dry-dew/fog physical words must match the preceding
O0/O2 controls. Fresh chronological May15 continuation remains a separate gate.
