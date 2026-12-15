# Experimental native winter composition

These are component contracts, not regional qualification. Production dispatch is unchanged.

`mod_b2_winter_heat::probe_b2_ground_heat(geometry, hydraulic, request, seconds,
identity, skin_c, result)` receives the same actual integrated water/gas/root
receipts used by E08. It imposes the actual surface contact temperature and the
incoming liquid/gas donor temperature. Positive initial and actual positive
candidate soil temperatures use native E08, including summer temperatures above
20 C. Otherwise PG62/SF57/E13 supplies the actual liquid/ice partition, storage,
and nonlinear thermal solve. The native frozen contract currently covers
-20..20 C; it never clips temperatures. `g_down_j_m2` is conductive heat entering
the soil; `top_liquid_down_j_m2` is signed liquid enthalpy entering the soil.
All results are discarded unless `produced` is true.

`mod_b2_surface_phase_pool::trial_b2_surface_phase_pool(p, base, forcing, result)`
uses step-integrated kg/m2 and J/m2. Parameters explicitly supply pure-water
calorics, snow/ice/water densities and conductivities, snow liquid retention, and
maximum pond liquid storage. The state contains native PW31 liquid, ice, bulk
temperature, and a snow-ice origin tracer. It is a single equilibrium surface
reservoir. Refrozen liquid joins pond ice; sublimation and melt remove snow ice
first. It does not claim layered snow thermodynamics.

Rain, snowfall, hydraulic exfiltration, hydraulic infiltration, signed vapor
export, and nonadvective heat are independent inputs. Infiltration must be
available liquid after snow retention. Excess free liquid becomes explicit
runoff. The returned thermal resistance distinguishes snow ice, pond ice and
free pond water; soil half-cell resistance is added by the caller. Snow melt is
an internal conversion. E13 verifies the complete phase mass and enthalpy ledger.

The heat input is **Rn - H - soil conductive heat**, integrated over the step.
Do not also subtract latent heat: exported vapor already carries native vapor
enthalpy. Native references are liquid `4180*T`, ice `-333580+2100*T`, vapor
`2501000+1819*T`, in J/kg at Celsius T. Liquid exported to the soil carries the
actual pool temperature. Incoming liquid uses its explicit donor temperature.

Mixed ice/liquid at 0 C has an enthalpy interval. Therefore an affine
`G(Tskin)` cannot represent a melting step. The parent composition must solve
the full surface/soil/pool trial in the heat or enthalpy variable and retain the
latent plateau. A completely exhausted pool is an explicit supply transition;
the caller must solve the remaining interval with the bare-ground boundary.
No unmatched heat is discarded and no rain is forced into infiltration.

`mod_b2_winter_state` stages and accepts the optional winter component using a
base fingerprint. It contains identity, accepted generation, time, liquid/ice
theta, and surface liquid/ice/T/snow-ice. Soil temperature remains in the shared
B2 state. The parent must stage both components and accept both only after the
whole interval is accepted. Its native same-representation checkpoint uses
version 1, byte/real-size markers, identity, exact length `160+16*n`, and CRC64.
Read failures leave the destination unchanged. Shared restart framing must
bind the main and winter components to the same identity, time and generation.

Run the bounded native contracts with `winter_run.py OUTPUT --opt O0` and O2;
the default driver checks freeze/thaw, actual E13 enthalpy, discarded-repeat,
stale acceptance, cold component roundtrip, corrupt EOF, and hot-soil dispatch.
Use `--driver tests/b2-native/winter_pool_driver.f90` for rain/snow/sublimation,
retention, supply refusal, pond/runoff, and actual enthalpy tests. Build outputs
must be allocated through the shared storage policy. The runner corrects a
module-discovery regex word boundary in memory; no production source is mocked.
