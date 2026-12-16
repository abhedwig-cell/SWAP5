# Accepted operational native daily observations

`native_daily_dispatch.f90` supplies `mod_operational_b2_native_daily` and four
no-argument external hooks. It observes native state and accepted physical
receipts; it never changes physical state, forcing, rates or solver tolerances.
This is experimental I/O, not whole-SWAP caloric qualification.

Call `operational_b2_daily_begin()` after native state save/restore and B2
initialization, before a trial. Repeating this on retries/correctors overwrites
tentative S0 only. Call `operational_b2_daily_accept()` at the very end of
material acceptance, after native integral(3), heat, canonical ground and CW
commit. It buffers one accepted interval. Call `operational_b2_daily_clock()`
immediately after native TimeControl(3); this uses the actual advanced/snapped
native clock to accumulate that interval. Physical amounts keep actual `dt`:
the I/O endpoint arithmetic does not scale or renormalize them. Call
`operational_b2_daily_emit()` after crop/capacity events, before native daily
output. Only exactly complete86400-second days write.

The capacity owner calls module routine
`capacity_native_daily(oldCW,oldGround,oldPond_cm,event)` **after** committing
the material event and **before** emitting the day. It verifies exact stock
continuity against the last accepted endpoint, accounts for internal phase/
Pond transfer, and invents no normal time step, precipitation or ET. No-op
events return without changing I/O state.

File: `operational_b2_daily.csv`, new-file-only. The first header contains
day_index,clock_start_s,clock_end_s,accepted_steps; then the73 named interval
amounts; then35 pairs of named state_begin/state_end; then25 named
residual_max_abs. The following `#units` comment lists their units. Day indices
are1..1035; days367..1035 represent2025-01-01..2026-10-31. Initial reference
CSV2023-12-31 is not a simulated day. The source arrays `fn/sn/rn` define the
literal ABI; input/source/executable attestation is the dispatcher's separate
responsibility. Every state and amount must be finite; duplicate, missing,
stale or discontinuous accepts refuse. A partial final day is not emitted.

Current mode is `OPERATIONAL_B2_DAILY_GROUND_POND_V4`, with
`surface_vapor_ownership=REVA_SOIL_EPD_SURFACE_LIQUID_ISUBL_ICE`.
F72/F73 append signed `declared_soil_vapor_mm` and
`declared_surface_liquid_vapor_mm`. Actual native REVA/EPD remain F16/F17;
F11 is the signed native ice-vapor port. R24/R25 append independent absolute
`soil_vapor_source_feedback_mm` and `surface_liquid_vapor_source_feedback_mm`,
each with the existing owner source limit 1e-12 mm. Matching only their sum
cannot admit a source substitution. Frozen V1--V3 products retain their own
source/schema identity and are not rewritten as V4.

Water amounts are mm water equivalent per ground area. Positive vapor is
outward; evaporation/sublimation gross and condensation/deposition gross are
separate. `surface_ET_net_mm` is canopy vapor + soil/pond vapor + pack vapor
+ actual transpiration. `reference_vapor_net_mm` and exported air condensate
are separate control-volume channels and cannot be substituted for ET.
`canopy_wet_dew_mm` excludes dry-surface condensation already represented by
the two dry-dew phase channels. Snow origin is a tracer within ice, not an
extra water stock. Ground drainage and capacity transfers are internal, not
exterior rainfall/runoff. Legacy CMELT is not used as B2 fusion.

Native water ledger deltas read the same integral owners as original CSV
BALDEV: precipitation, gross irrigation, runon, subsurface irrigation, upward/
downward bottom flux, lateral drainage, runoff, macropore drainage, signed
canopy/pack vapor, actual root uptake, pond and soil evaporation. The whole
water residual independently subtracts this native ledger from the change in
CW + ground + Pond + sum(theta*dz) + two macropore stocks. It reports a
residual; it does not manufacture closure by differencing an unknown flux.
Native bottom/top fluxes are positive upward. Root and soil/pond feedback
residuals compare the actual native integrated amounts to the coupled result.

Phase water energy uses native PW31's0-C reference, liquid Cp4180, actual
declared ice Cp and fusion333580 J/kg. Only these finite water/ice pools have
an energy stock here. Soil water content and temperatures do not establish
whole soil enthalpy: retained native soil heat omits advection and fusion.
`latent_diagnostic_J_m2` is the shared solver's diagnostic LE; it is not the
complete vapor enthalpy export. All enthalpy and heat channels are separate.

`bare_ground_vapor_enthalpy_out_J_m2` integrates only the bare-soil intervals,
so this budget remains reconstructible when phase cover changes within a day.
Canopy/ground composed residuals also have maxima normalized by actual physical
seconds, matching their existing1e-5 W/m2 gate rather than a guessed daily J bound.
The independently assembled supported **surface** energy residual is

```
Rn - sum(H_surface) - G - (Q_canopy + Q_ground)/dt
 + root_liquid_enthalpy - dry_vapor_enthalpy
 - dry_condensate_material_enthalpy/dt
 + [soil/pond_liquid_enthalpy/dt - ground_vapor_enthalpy] if bare soil
```

Dry condensate is a material export from the dry leaf and input to CW; its
signed enthalpy is subtracted at the dry donor. Q values come from the actual
accepted PW31/E13 heat requests. Finite ground
pool vapor/material transport is already within that pool ledger. The air-node
energy residual is the current Shared row4, with signed air vapor enthalpy and
condensate export. Row5 is converted back to mm with its declared2.45e6
coefficient. The old Shared `energy_residual` field contains prescribed-phase
placeholder terms and is deliberately not claimed as a zero whole-system
residual. E13 pool residuals and current composed canopy/ground certificates
are emitted separately. No field-skill conclusion follows from closure.

Profile outputs are native nodes whose centers are exactly10.5,22.5,42.5,82.5
and162.5cm, verified from actual `dz`; unsupported geometry refuses. They are
native total theta, native temperature and pressure head, not interpolated5cm
observations. State fields provide both endpoints; use END for matching the
original daily reference. Boesten memory retains native cm units.

Current admission: module compiles against the actual original native globals
and current patched B2 module interfaces. Complete native integration tests,
six-PFT1035-day controls and validator binding are required before population GO.
