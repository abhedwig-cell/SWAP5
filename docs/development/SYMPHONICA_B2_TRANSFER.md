# Experimental native B2 atmospheric and phase surface contract

Status: implemented research composition, **EXPERIMENTAL_NOT_QUALIFIED**. This
does not change production dispatch or admit a regional/seasonal capability.
It extends `mod_b2_shared_surface_energy` behind `dynamic_transfer`; its default
continues to consume prescribed `ra/rb/rf` as the neutral control.

The new pure trial owner is `mod_b2_atmospheric_transfer`. Its parameters include
the actual reference height, canopy height, explicit scalar source-node height,
wind, LAI/SAI, leaf width/drag and ground roughness lengths. Reference height is
never replaced by canopy height or BLH. BLH and whether the reference lies below
it are diagnostics. Positive finite wind is required: no imposed wind floor or
unresolved free-convection flux is hidden in this forced-turbulence closure.

The canopy equations follow [Bonan et al. (2018), Eqs.19–26 and Appendix A](https://doi.org/10.5194/gmd-11-1467-2018),
which implements Harman–Finnigan canopy/RSL exchange. Momentum and scalar
gradients are integrated over the actual finite above-canopy interval, using
Gauss integration in logarithmic height. The canopy mixing length is
`lm=2*beta**3*Lc`, `Lc=h/(cd*PAI)`. Stability-dependent beta and Schmidt number
follow that source; sparse displacement uses its finite-PAI correction. The RSL
matching coefficient is calculated from the actual sparse displacement and mixing
length so the scalar/momentum gradient is continuous at canopy top. This explicit
matching generalization is not a claim that the original dense equation applies
unchanged to sparse vegetation.

The request supplies the bulk node height. For the retained Lhomme source-plane
choice it is `(2/3+.123)*h`. `ra` includes **both** source-node→canopy-top and
canopy-top→reference resistance. Reference `rf` integrates ground scalar
roughness→node; the separate opt-in ground-layer variant is specified below.
Thus `ra` stays positive when the reference is exactly at canopy top. This is a
declared single-source reduction, not a resolved within-canopy air-temperature
profile or a litter/leaf/wood heat-storage model. Leaf boundary resistance uses
the actual canopy-top wind and HF attenuation, with the corrected Lhomme
`1-exp(-alpha/2)` factor.

Unstable gradients use the standard Businger–Dyer forms. Stable gradients are
derivatives of [Beljaars and Holtslag (1991)](https://doi.org/10.1175/1520-0450(1991)030%3C0327:FPOLSF%3E2.0.CO;2),
rather than extending the linear `1+5*zeta` formula to an artificial critical
bulk Richardson number. This combination is a scientific extension of the
moderate-stability HF evaluation, not an observational validation of every
stable forest state. Results expose reference zeta, beta, stability residual,
and `outside_hf_range` for zeta outside [-2,1] or beta outside [.2,.5]. These
ranges are diagnostics in the reference mode, not tuned success thresholds. Extreme nonfinite
exponential profiles fail explicitly rather than being clipped to a finite flux.

Each shared-surface Newton evaluation solves inverse Obukhov length consistently
with the current node virtual potential temperature and vapor. Both reference
and node temperatures use the **same pressure datum**. The current native case
adapter uses reference temperature reduced to surface pressure; this upgrade
does not convert it a second time or change the common caloric donor convention.
Atmospheric and surface mass/energy equations and the conditional-demand
calculations use the same newly computed resistances. No counterfactual demand
is counted as an extra physical flux.

The dimensional conversion is explicit: the kinematic virtual-temperature flux
is `Fv=(Tv_node-Tv_ref)/ra`, and `theta_v_star=-Fv/u_star`. Consequently
`inverse_L=-k*g*Fv/(Tv_ref*u_star**3)`, consistent with the paper's A29–A30.
The earlier `u_star**2*ra` implementation was dimensionally incorrect and its
outputs are historical negative controls, not evidence for the corrected law.
Both numerical providers now require the original inverse-L residual tolerance;
a successful constitutive evaluation after an unconverged iteration is refused.

## Explicit opt-in ground-layer and bounded-beta model

**Current experimental implementation; no regional admission.**
`bonan_ground_and_beta=.false.` retains the corrected-u3 reference. Setting it
true selects the following separate physical model, with the old model still
available for comparison. No ET or meteorological parameter was fitted.

The caller supplies `ground_air_layer_reference_m`, `beta_lower=.2` and
`beta_upper=.5`. The source contract fixes those beta bounds; other values are
refused under this model flag. The declared model air-layer reference is 0.25 m
for forest (the center of the paper's 0.5 m grid) and 0.05 m for grass, annual
crops, shrub and wetland (the 0.1 m grid). These are model geometry choices,
not extra observed/reanalysis levels. The actual matching height is
`z1=min(ground_air_layer_reference_m,source_height_m)`; an active canopy with
`z1<=ground_z0m_m` is refused without raising the canopy or source height.

Ground resistance is the **series sum** of the neutral near-ground log layer
in [Bonan et al. (2018), Eq.27](https://gmd.copernicus.org/articles/11/1467/2018/gmd-11-1467-2018.pdf#page=7),
`log(z1/z0m)*log(z1/z0h)/(k**2*u(z1))`, and the within-canopy Eq.26 integral
from `z1` to the actual source node. The latter no longer starts at `z0h` in
this mode, avoiding double counting. Native Eq.21 supplies `u(z1)`.
Ground roughness remains explicit (0.01/0.001 m in the current cases).

The model applies the published Sect.5/A24 beta range. For very sparse canopies,
the actual lower bound is `min(beta_lower,beta_neutral)` to preserve neutral
continuity. **That sparse lower extension is experimental**, not literal
published field validation. The existing finite-height sparse matching
generalization and Beljaars–Holtslag stable gradients remain as described above.
The paper's 0.1 m/s wind floor and 500 s/m resistance limit are **not adopted**;
the unmodified native wind and finite resistances are used. Thus this variant is
not asserted to reproduce every pragmatic limit of the published CLM-ml model.
BLH/reference height, phase calorics and vapor donor conventions are unchanged.

Native results expose `ground_layer_height_m`, `ground_layer_wind_m_s`,
`ground_log_resistance`, `ground_canopy_resistance`, `beta_unbounded`,
`beta_was_bounded` and `sparse_beta_extension`. Bare surfaces retain their
separate original MOS geometry and accept unused layer-reference zero.
Application Phase-V2 inputs carry the three explicit parameters and bind the
model flag and values into the physical state configuration; Phase-V1 remains
the corrected-u3 reference. Snow/pond enthalpy continues to be owned by PW31;
this option does not invent a snow-height or observed-canopy profile correction.

`python tests/b2-native/bonan_ground_run.py <registered-output> --opt O0|O2`
freezes a content-addressed native compile closure. The contract checks Eq.27,
an independent Simpson integral of Eq.25, the series sum and source-height
endpoint, both beta limits, sparse neutral continuity, unchanged bare MOS,
short-geometry refusal and the deliberate absence of wind/resistance floors.
These are executable model/interface checks, not observation agreement.

Exactly bare requests use zero LAI/cover/height/capacity/storage. Leaf energy
equations become inactive-node constraints; no fake minimum vegetation is added.
Bare momentum runs from ground `z0m` to the actual reference. Scalar resistance
is split at `z0m`, with `rf` from `z0h` to `z0m`; their sum is the full MOST
scalar resistance. The original source soil roughness defaults .01/.001 m are
explicit parameters.

## Explicit phase-owner seam

`ground_phase_active` prescribes the trial pool temperature in row 3. It supplies
actual albedo/emissivity and a finite positive-vapor supply; Boesten memory and
the soil hydraulic evaporation cap are bypassed only in this explicit mode.
`ground_nonadvective_w_m2=Rn_soil-H_soil` is the heat input **before** subtracting
soil conduction. The outer native PW31/E13 pool receives this heat minus actual
soil conduction, plus rain/snow and signed vapor separately. Subtracting vapor
enthalpy from this heat and also passing vapor export would double count it.
The 0 C latent plateau is solved in pool enthalpy, never regularized as a finite
heat capacity or an affine `G(T)` relation.

`canopy_phase_active` similarly prescribes wet-canopy temperature in row 1.
`canopy_phase_precip_mm` is the actual caught rain+snow water equivalent. The
existing exact interception helper still owns mean wetness, capacity, overflow
and vapor allocation, using total intercepted water equivalent. It exposes the
unweighted `canopy_potential_vapor_mm`, overflow and candidate water equivalent.
`canopy_nonadvective_w_m2=f*(Rn_wet-H_wet)` drives the external PW31 canopy
store. That owner alone accounts for rain/snow, phase-specific throughfall and
stock enthalpy. The old warm-liquid stock ledger is disabled in this mode.
Full-surface deposition remains an explicit approximation inherited from the
signed analytical helper. A cold intercepted store is refused without a bound
phase owner.

Over subzero ice, saturation pressure uses [Murphy and Koop (2005), Eq.7](https://doi.org/10.1256/qj.04.94).
Phase calorics match native PW31/E13: ice `-333580+2100*T`, liquid `4180*T`,
vapor `2501000+1819*T`, in J/kg at the common 0 C reference. Actual vapor
enthalpy is donor-aware; latent sublimation is a diagnostic difference.
`ground_unclosed_w_m2`, `canopy_unclosed_w_m2` and the surface-only energy residual
are **not** complete phase-system energy budgets. Only the outer composition's
independent stock/exterior assembly can establish that closure.

## Focused executable verification

`python tests/b2-native/transfer_run.py <registered-output> --opt O0|O2` compiles
actual native owners with checks and floating-point traps, preserving the source
closure and timings in `transfer_receipt.json`. Tests cover virtual-buoyancy
closure, stable/unstable response, shallow-BLH independence, sparse canopy,
source-to-top resistance, exact bare scalar path, nonlinear transfer feedback,
native root composition, retries, old neutral controls, and independent actual
PW31 ice/atmosphere caloric balances. These contracts do not establish forest
observation agreement, full-season success, or regional qualification.
