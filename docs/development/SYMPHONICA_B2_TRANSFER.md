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
canopy-top→reference resistance; `rf` integrates ground scalar roughness→node.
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
ranges are diagnostics, not tuned success thresholds. Extreme nonfinite
exponential profiles fail explicitly rather than being clipped to a finite flux.

Each shared-surface Newton evaluation solves inverse Obukhov length consistently
with the current node virtual potential temperature and vapor. Both reference
and node temperatures use the **same pressure datum**. The current native case
adapter uses reference temperature reduced to surface pressure; this upgrade
does not convert it a second time or change the common caloric donor convention.
Atmospheric and surface mass/energy equations and the conditional-demand
calculations use the same newly computed resistances. No counterfactual demand
is counted as an extra physical flux.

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
