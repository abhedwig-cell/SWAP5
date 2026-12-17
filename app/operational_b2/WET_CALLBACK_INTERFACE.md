# One shared Newton for the wet canopy boundary

`phase_callback_patch.py` applies **after** the operational root-query patch,
only to the build's two frozen copies: shared surface and scalar canopy helper.
Modern `src/`, original SWAP archives and the scalar reference remain unchanged.
The provider imports native allocation/PW31/E13 only; it never imports Shared,
so there is no cycle and no mutable callback context or cross-interval history.

The immutable private context owns the actual base, capacity and caught rain /
snow with original donor temperatures. Every residual uses CURRENT shared wet
demand, dry material phases and node/dry donor temperatures to materialize the
native required Q. It retains the full actual PW31/E13 receipt.

The new wet row is the true `Rn_wet-H_wet-Q_required/seconds`. Pure liquid/ice
use physical temperature; mixed0C uses native specific condensed enthalpy/4180.
These are numerical coordinates of the SAME phase model. Native property
decoding supplies physical temperature everywhere. Phase-conforming one-sided
FD and complete native residual/sign/phase gates remain. Old reduced searches
that assumed prescribed wet temperature cannot certify a now-free wet row;
the full dry/air graph Newton enumeration remains available.

If the represented wet area is EXACTLY0 or there is exactly no material, the
original counterfactual massless-wet equation fixes the unrepresented coordinate.
No epsilon wet area, water inventory or Cp is introduced. Actual subnormal
native stock/vapor/heat quantities remain untouched and the FINAL actual wet
energy residual is still tested. For positive wet area, dividing its Gaussian
row by that area is only an invertible linear-system operation: physical
residual, merit, convergence tolerance and all gates stay unchanged.

`trial_operational_canopy_one_newton` has the scalar helper's signature. It
calls the full shared solve once, then reuses the SAME extracted receipt
certificate at actual returned PW31 temperature. The existing19-channel native
comparison and current water/root/energy agreement checks remain; no temperature
floor or fabricated phase is substituted. Its returned wet residual is the
actual final phase-energy defect, not the prescribed-temperature identity row.
The caller still owns native actual-water feedback and whole-interval budgets.

The 2^-1074-mm check compares against the actual native signed-ODE channels:
that owner can round an exponentially depleted endpoint below real64 and reports
a one-subnormal-ULP mass defect. This patch neither repairs nor hides that owner
rounding; initial native m0 and nonzero native Q remain recorded. It does not
claim universal exact-IEEE conservation at underflow.

Focused tests include ordinary warm, overflow, dew, cold ice, mixed0C, exact
empty, positive microstore and subnormal input. No full regional or seasonal
admission follows from those component checks. Full1035-day native runtime and
the original669-day reporting comparison remain the primary integration gates.
