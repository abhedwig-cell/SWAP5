# Re-evaluate the actual ground supply constraint

Actual emerged Catalunya maize reached May14 08h from the original January
seed, then the current canopy allocation reduced throughfall below the amount
used to bound the preceding ground-vapour trial. At the final7.03125s trial,
available material was about0.000372775mm but the trial exported0.000390625mm.
The native phase heat bound correctly refused this real deficit. No accepted
water flux or scientific material gate may be clipped to repair it.

The existing bounds owner now optionally reports `supply_deficit`, and only
its native mass-negative refusal sets this flag. The compositor may discard
that entire outer iterate and choose conservative lagged numerical flux seeds:
zero ground evaporation/exfiltration and dry-dew guesses, and canopy wet demand
equal to prior storage plus caught precipitation plus capacity. The native
monotone canopy allocation therefore ends under capacity and has zero overflow.
The next native ground trial sees actual base/direct precipitation as a lower
source bound; all current canopy, atmosphere, water and heat receipts are then
recomputed from the same immutable accepted base. Secant histories reset.

The artificial wet-demand seed is never accepted as a flux. The original
outer/material/native caloric/water criteria still require CURRENT computed
surface demand, canopy throughfall, water candidate, soil heat and phase
ledgers to agree. No temperature, capacity, rain, water stock or accepted flux
floor is introduced. Retry count is exposed as `ground_supply_retries`.
`numerical%recover_ground_supply=.false.` retains the previous rejection for
same-executable controls; default true selects the rejected-iterate recovery.

`seasonal_probe 60 supply-recovery` calls actual Full Richards, native signed
canopy allocation, native shared atmosphere and E08/PW31. The old control
refuses status7. Recovery discards one iterate and closes in13 iterations;
independent water and enthalpy balances are checked from actual final stocks
and exterior receipts, followed by exact repeated discarded-trial invariance.
This focused counterexample tests the causal coupling seam. The genuine May14
chronological case remains a separate required gate, not inferred PASS.

Other native domain/enthalpy/geometry refusals still return their failure.
The160-outer-work limit and all old accepted budgets remain unchanged.
