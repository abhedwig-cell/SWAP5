# Local operational canopy closure

`trial_operational_canopy_closure(p,base,r,y,canopy,available, &
captured_forcing,energy_tolerance_j_m2,information)` is a **trial component**.
It never calls Richards, a heat-column solve, integral or crop advancement.
The caller still owns native actual-water/root feedback and whole-interval
admission. It does not mutate base, request or committed physical stocks.

The new operational B2 call selects the existing equilibrium-saturation model2,
continuous dry condensation model1 and explicit atmospheric condensate export.
It uses the original shared-surface implementation, exact signed interception
allocation and native PW31/E13 phase/material owners. No phase formula is copied.

The local coordinate is native specific condensed enthalpy/4180 (a numerical
unit, not a fictitious water inventory). PW31 decodes pure liquid, ice and the
zero-degree mixed plateau. Each shared solve supplies CURRENT wet demand,
dry material phases and donor temperatures. Native materialization observes
the required Q. The scalar residual is `seconds*(Rn_wet-H_wet)-Q_required`.
Existing phase-coordinate updates and a true sign bracket select numerical
trials. The default local residual accuracy is the existing shared1e-5 W/m2;
the caller may require a stricter energy tolerance.

`captured_forcing` is optional IN and contains ALREADY caught rain/snow amounts
and actual donor temperatures. No other material/vapor/heat fields may be set;
those come from the CURRENT shared receipt. Without it only captured liquid
rain is representable; nonzero unrepresented snow refuses. The request's
canopy precipitation must equal caught rain+snow exactly. Its storage is the
canonical base liquid+ice, not a second cm-to-mm projection.

A converged result also requires the full shared graph at native PW31's actual
returned canopy temperature. Existing demand comparison checks actual phase
water and19 separate native E13 channels at the SAME Q; the original PW31
receipt is retained. The native1e-12-mm allocation limit and requested energy
limit remain. No mass, wet-fraction, temperature or heat-capacity floor exists.
Within this ONE solve, the last produced shared result may seed its next
numerical solve through the existing guarded packing/fallback interface.
There is no cross-interval solver history.

`information` reports local shared evaluations (maximum64), iterations, final
energy residual, seed attempts/accepts and native refusal stage/status. Its
`available` is not a full physical-interval qualification.

Focused O0/O2 controls cover warm storage, filling/overflow, condensation, pure
cold ice and an actual mixed0C pool. Repeat outputs match within each executable;
the final O0/O2 native stdout and all source hashes match exactly. A missing
snow donor refuses. These are native component controls, not regional field runs.
