# Experimental native winter composition

These are component contracts, not regional qualification. Production dispatch is unchanged.

Phase protocol V1 remains the corrected inverse-Obukhov `u_star**3` reference.
`SWAP5_B2_SEASONAL_PHASE_V2` retains its existing five parameter rows and adds
one final numeric row: `ground_air_layer_reference_m beta_lower beta_upper`.
It explicitly enables the native additive Bonan ground-log/beta model. The
model flag and all three parameters join the accepted-state CRC configuration;
V1 files are not silently reinterpreted. The standalone app records the protocol
and parameters in `transfer_model.txt`. Accepted interval output includes actual
snow-origin ice, SWE, ground thermal resistance and native RSL decomposition,
range flags and mathematical closure residual, without Python reconstruction.

Canonical canopy snow-origin storage is formed as a fraction of canonical ice.
This preserves all-snow inventory exactly and prevents a snow tracer exceeding
its physical ice by one rounding unit. Actual dt450 failure evidence retains
ice `0.0014940207335678692` and tracer `0.0014940207335678694` mm before the fix.
`winter_snow_tracer_driver` exercises the actual preceding state and a bounded
range of native vapor demands; native E13 still admits every thermal trial.
Neither total phase water nor an admission budget is clipped or relaxed.

An absent canopy returns an explicitly evaluated empty native E13 ledger. Its
admissibility must propagate into the nested phase-component produced flag,
so all three native components stage before acceptance. The `bare-vegetation`
probe checks actual Richards/heat coupling, empty canopy staging and discarded
repeat under the existing budget profile. No artificial canopy reservoir is used.

Phase protocol V3 adds exactly one final row after V2: `soil_phase_tmin_c
soil_phase_tmax_c`. It selects the explicit extended native SF57 factory through
PG62's immutable `extended_phase_domain` flag. The original factory still
refuses bounds outside -20..20 C. The additive factory permits declared bounds
inside -50..65 C; the first actual V3 campaign declares -50..50 C, matching its
existing surface-pool limits. The selected rigid freezing law, constant material
properties, partition routine and original SF57/PG62 trial bodies are unchanged.
This is an explicitly bounded research extension, not field validation of those
material assumptions. Both the mode and limits join restart configuration, and
the prepared PG62 signature includes the mode even when numerical bounds agree.

The actual V2 Helsinki continuation reached 2024-01-07 02:00 with ground below
-20 C and correctly refused the old native thermal domain. No accepted state
was clipped or reconstructed. `winter_extended_driver` preserves that default
refusal, verifies identical original-range native partition words, exercises a
mixed below--20/above-20 profile, original-PG62 comparison, malformed/NaN bounds,
repeat invariance, unchanged warm E08 routing, and stale prepared-mode refusal.
The V3 bare-ground temperature search uses the separately declared surface-pool
bounds; it does not silently change the pool domain or any caloric admission gate.
The actual V3 eight-day forest control passes the former Jan7 refusal. O0/O2
and a native six-day prefix plus fresh two-day suffix agree in all four native
end files and every joined physical interval/profile word. Minimum observed soil
cell T is -16.51969 C, ground skin -20.64710 C, canopy -21.22005 C: the actual
failure concerned the thermal boundary/donor domain, not an observed below--20 C
soil cell. Separate native mixed-profile tests exercise that colder cell case.
The longer V3 trial reaches Jan20 13:00 before refusing the historical saturation
and dew topology; no full 1035-day completion follows from these bounded controls.

The seasonal composition is `mod_b2_seasonal_coupled_interval`; actual standalone
application entry point is `app/b2_native/seasonal_main.f90`. It uses real
HeadCalc through explicit providers and the native link ABI, without test stubs.
All three accepted components (main, soil phase/ground, canopy phase) are staged
before acceptance and persisted as CRC-checked native cold-restart files.

The additive frozen pore provider preserves the incumbent FW75 unsaturated API.
It caps LIQUID storage at `theta_s - accepted_ice` inside the constitutive law
and Jacobian. At and above that cryogenic cap head, total storage is theta_s,
capacity and dK/dh are zero, and K is native cap-head K times native impedance.
Accepted saturated head is decomposed into cryogenic cap plus nonnegative
pressure excess; after heat changes ice, that pressure excess is retained on
the new cap. No candidate mass is clipped after a water solve. PG62 independently
rejects inconsistent water/phase inventories. Native liquid-head inversion uses
an explicit theta roundoff bound (1e-14 or eight spacings); SI phase masses are
retained for E13, and theta liquid is the actual hydraulic total minus native
ice theta to preserve the hydraulic total in the stored representation.

PG62 now additionally exposes read-only temperature and local-cell trial
evaluators. Its original iterative solver body is unchanged. The new Newton
adapter finite-differences those same native caloric residuals, solves the
tridiagonal system with the existing reference linear solver, and line-searches
within the native temperature domain. Native E13 and E56 must admit the final
candidate, with the original PG62 leaf residual target PE_ENERGY_LIMIT/1024.
At native SF57 ice onset, the adapter inspects actual base/plus/minus ice
inventories. If its central difference crosses the constitutive kink, it uses
a one-sided native cell difference on the current phase branch. It reconstructs
no onset temperature or phase law. `winter_kink_driver` discovers onset through
native inventories and gives a retained central-difference negative control:
24 iterations leave 2.635 J residual, while the branch-aware derivative solves
the same native problem in one iteration with zero residual, in O0 and O2.
The 24-iteration limit and every native physical admission budget are unchanged.

The additive `evaluate_soil_phase_material` in the native DeVries owner shares
the same cached solid coefficients and dry/wet blend. Explicit ice conductivity,
pore shape and sensible Cp replace liquid pore contributions; rigid SF57 uses
water-equivalent ice volume and no expansion. Exact zero ice delegates the
incumbent material route. The pre-edit and post-edit warm baselines match all
104 recorded IEEE64 words across four textures and dry/blend/wet boundaries.
The source water pore shape .14 is the tested phase inclusion geometry; other
shapes remain explicit material assumptions. No apparent latent Cp is added.

Pure-phase surface trials use temperature as outer coordinate. A mixed pool at
0 C uses ice mass fraction. Native E13 materializes required heat from the
**current** vapor amount, shared air-node donor T and actual liquid receipts,
avoiding a previous vapor mass's large reference enthalpy. PW31 remains the
equilibrium owner. Liquid rain/throughfall is massless ground throughflow until
the native B110 boundary produces a pond or ice. No numerical film/Cp floor is used.

`bind_b2_seasonal_numerics` supplies explicit `strict` and `budget` profiles.
Strict retains the prototype outer 1e-4 J target, 1e-9 C donor consistency,
1e-9 mm vapor-interface target, and whole max(0.02 J,1e-4 W/m2*seconds).
Budget uses outer 1e-4 W/m2*seconds, donor 1e-5 C, vapor-interface 1e-8 mm,
and independent whole max(0.02 J,1e-3 W/m2*seconds). Water remains 1e-7 mm,
root endpoint 1e-8 mm. Incumbent PG62/E08/PW31/E13 gates are unchanged. This
numerical composition budget is below the 0.01 W/m2 daily product budget and
fits no ET parameter. Main argument 11 selects the profile and joins the restart
configuration fingerprint; default remains strict.

The runner freezes compiled source bytes into a content-addressed ZIP/directory
before compilation. Executables are unique per source/compiler image, with raw
stdout/stderr and native-failure/timeout receipts preserved.

Optional seasonal thermal-material binding updates native ice-aware conductivity
from the actual candidate total/liquid/ice inventories. Its harmonic face and
top-contact conductances join the outer fixed point; the phase configuration,
ice conductivity and inclusion shape join the cold-restart fingerprint. Actual
Helsinki Jan1 one-hour control passed with maximum independently reconstructed
enthalpy residual 0.001531 J/m2 and conductivity relative error below 3e-11.
This does not qualify the full winter trajectory: the retained 24-hour control
currently reaches seven hours and then refuses a shared-surface Newton trial.

An exhausted pool has exactly zero inventory, without artificial heat capacity.
Its actual exported vapor enthalpy determines the endpoint temperature and E13
still admits the complete ledger. Vapor availability is measured before the
trial export. At empty subzero stores an ice saturation flag describes incipient
frost nucleation, never an existing ice mass; any actual deposit is partitioned
by PW31. This assumes immediate heterogeneous freezing rather than metastable
supercooled dew. Canopy retained water uses the existing analytic allocation's
canonical end storage, split by native PW31 phase fraction; full E13 checks the
result. This prevents a one-ulp capacity excess from invalidating the next step.

The standalone app emits actual imported ground/canopy phase stocks in
`initial_phase_state.csv`, including native cold starts. CPU timings are in
`solver_metrics.csv`; physical ledgers exclude nondeterministic clock values.
Standalone argument 12 `prepared|unprepared` controls only request-local PG62
reference-context reuse. Both execute the same Newton steps and native residuals;
the focused freeze/thaw control requires identical states and E13 storage words.
It does not alter physical configuration or checkpoint identity.
Standalone argument 13 optionally selects an absolute accepted checkpoint time
(`-` means no bound). Its clean prefix status is distinct from full completion;
the unchanged original forcing supplies all precipitation rates on both sides.
`seasonal_cold_run.py` checks a fresh-process prefix/suffix against the continuous
run's native final files and every joined physical interval/profile word. On the
actual 52-node Helsinki Jan1 source profile, 1800+1800 seconds is exact in O0 and
O2, and all six continuous physical/native output files agree across O0/O2.
With one frozen executable the immutable prepared PG62 route takes 1.496 seconds
against 3.719 seconds uncached, with byte-identical physical/native outputs. The
earlier request-bound cache was slower (7.19 seconds); it remains an interface
control, while the hot path owns its complete immutable request by construction.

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


PhaseV4 explicitly appends three integers after the V3 soil-domain pair:
`saturation_model air_condensate_export dew_model`. Existing V1/V2/V3 packets
retain their original models. V4 mode values and all phase properties join the
native restart configuration fingerprint; old checkpoints are not repaired.

Continuous dew (`dew_model=1`) uses the existing signed analytic canopy ODE.
Its dry-area demand is the negative part of the actual native dry-gradient
receipt. Actual dry condensate liquid and ice enter the canopy PW31 owner as
`material_liquid_in` and `material_ice_in` with their physical donor temperature
(`material_liquid_c`, `material_ice_c`). These are condensed material streams,
not an additional vapor input. Their enthalpy is native E13 liquid/ice enthalpy;
dry latent energy has already closed in the shared dry-leaf equation. Wet
canopy exchange alone enters the pool vapor stream. Generic condensed ice has
no snow-origin identity. Canopy ice overflow preserves its actual snow fraction;
other ice throughfall enters the ground as generic material ice. No invented
film, mass floor, or heat capacity is introduced.

The seasonal compositor binds the atmospheric phase properties from the exact
caller-owned pool parameters. Airborne condensate is exported outside the land
column, not deposited in either pool. Whole exterior energy subtracts native
`condensate_air_w_m2 * seconds` exactly once; `vapor_air_w_m2` remains vapor only.
Land water loss equals reference vapor plus airborne condensate. The ledger
reports both gross canopy evaporation and total condensation (including dry
condensation); their difference is the existing signed `wet_vapor_mm`.

`winter_canopy_material_driver.f90` checks actual warm/cold/mixed condensed
material through native PW31/E13, the signed analytic retained stock, absence
of false snow origin, mismatched material refusal, and exact discarded retry.
`seasonal_probe 60 continuous` checks the complete actual Full Richards,
PG62, ground/canopy phase, shared-surface graph and strict whole budgets.


The continuous signed canopy ODE has a monotone storage trajectory under its
constant interval rates. An underfilled endpoint therefore has exactly zero
overflow. Its native owner now enforces this analytic active constraint rather
than interpreting a floating balance subtraction of one ULP as a physical ice
film. `winter_canopy_overflow_driver.f90` preserves the negative counterexample
and exercises 100 native signed intervals after the correction. The historical
canopy helper remains unchanged. This is an exact ODE constraint, not a water
threshold; actual full-capacity overflow remains native analytic throughfall.


The seasonal PW31 compositor explicitly binds the additive native
`instantaneous_overflow` Point81 profile. See [the hard-cap contract](INSTANTANEOUS_POOL_OVERFLOW.md)
for units, Jacobian, unchanged default paths and native runoff/enthalpy proofs.
The standalone restart fingerprint and output mode bind this physical route.


The optional [native heat origin cache](WINTER_HEAT_ORIGIN.md) reuses only immutable within-interval PG62 context/prior/SF0 data. It changes no physical inventory or solver tolerance.
