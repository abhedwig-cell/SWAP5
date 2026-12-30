# Single-Newton ground material callback

`mod_operational_b2_ground_callback` has no shared-atmosphere import, water
solver, heat-profile solver or accepted-state mutation. A constructor freezes
the native PW31 parameters/old pack, whole precipitation and donor temperatures,
rain catch, seconds, true hydraulic capacity, soil donor and Boesten carry.
The optional last `pond_cm` argument freezes the current native pond depth.
The validity observer compares every declared port exactly, including caught
rain plus caught snow in the same arithmetic order used by the wet owner.

`trial_operational_ground_callback(context,coordinate,current_canopy,
potential_vapor_mm,node_c,receipt)` is one local material map. It consumes the
**current** native canopy liquid/ice/snow-origin throughfall, even if rain
catch is zero. It returns actual signed vapor and its soil/pack owner, required
native material heat, explicit soil sensible source, native PW31/E13 result,
internal drainage, actual forcing and Boesten candidate. An available map is
not an accepted atmospheric solution: the caller must close the shared rows.

The mode is physical temperature or native specific enthalpy/4180 at the
zero-degree mixed plateau; automatic mode selection belongs to the single
shared Newton dispatcher. Decode/seed/select/mode/preferred/phase-class helpers
are additive analogues of the wet callback. No new phase or enthalpy formula
is copied: native coordinate materialization, PW31 inversion and E13 own them.

The early callback determines actual vapor BEFORE atmospheric air balances.
For soil, use `(Rn-H-G-vapor_surface)*seconds + soil_sensible - required_heat`.
For a finite pack, use `(Rn-H-G)*seconds-required_heat`. Boesten uses actual
internal drainage for soil rewetting, even when a pack suppresses soil vapor.
Soil sensible supply uses the actual declared native top donor. Warm native
pond uses the existing native ponding reset and a declared massless liquid
surface-film temperature; it does not acquire a fictional tracked heat stock.
Exposed cold native pond is refused (status5) because this seam has no explicit
native pond ice/enthalpy owner. Whole soil/pond caloric qualification is absent.

At a completely liquid endpoint, all old pack water/ice is exported to the
native top AFTER its full melt/material heat is paid. Soil vapor then has its
own native hydraulic supply, not the vanishing old snow mass as an artificial
cap. This additive from-stock handoff uses actual native materialization plus
phase-pool infiltration and an exact zero endpoint. The canonical empty-only
`mod_b2_zero_end_phase_throughflow` contract is unchanged. No small-mass floor,
invented supply or ignored latent heat is introduced.

The final point certificate must reconstruct the ground target ice fraction
BEFORE liquid drainage: `I/(I+L+infiltration+runoff)`. The retained-only ratio
is wrong because ground drainage removes liquid selectively. A bare empty
phase stock has no thermodynamic surface temperature: its surface temperature
comes from the actual atmospheric/native-G boundary point. Material-carrying
zero endpoints retain their actual native outflow temperature.

O0/O2 component tests use the actual retained PW31/E13/shared objects. They
match four closed scalar-reference regimes, verify a newly supplied snow
handoff, preserve old ice/material/heat channels at 1e-16, 1e-28 and 1e-310 mm,
preserve actual zero-catch canopy throughfall, and check warm pond/reset and
cold-pond refusal. Existing shared and native phase gates are unchanged.
These are component map tests; the combined single-Newton and full 1035-day
operational gates remain separate. Affected invariants: 3, 5, 7, 13–15, 21–23, 26.

`compare_operational_ground_receipts(previous,current,mass_error_mm,
energy_error_j_m2,available)` supplies native-only gross-channel differences.
It re-evaluates both actual E13 ledgers and observes each phase enthalpy from
E13, then compares every phase stock/source/face/transfer energy separately,
plus actual vapor, drainage, origin and empirical carry. `available` means
the comparison is valid; the caller must apply its existing mass/energy limits.
Neither receipt is altered. Positive equal-receipt controls and natively
admissible cancelling gross mass/heat replacements verify that equal NET
residuals cannot hide different physical operators. Mixed frost born at zero
from deposition, without old stock or rain, is also covered at O0/O2.

At a warm empty endpoint the native pool can emit a represented liquid
remainder through its `runoff` port when the requested infiltration and the
native grouped source sum differ by rounding. In this APP composition both
native ports feed the same INTERNAL native top boundary. The adapter retains
`drain_mm=infiltration+runoff`, exactly zero final phase/Pond stocks, and full
native E13 admission. It must not reject, erase or relabel that internal amount
as exterior runoff. This repaired the actual pure-T refusal at native
clock1604592.000022321s, whose native receipt was already admissible with
runoff5.5511151231257827e-17mm and zero end stocks. The old and corrected
providers' native infiltration/runoff and E13 values remain word-exact in the
focused O0/O2 64-stream control; two previously refused valid cases now pass.
This is a provider correction, not a phase tolerance change or full-run claim.
