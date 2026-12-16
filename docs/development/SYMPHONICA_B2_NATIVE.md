# SYMPHONICA B2 native integration (experimental)

Status: **EXPERIMENTAL_NOT_QUALIFIED**, workstream HY/TX/RT/VQ, 2026-12-16.
Baseline: integration/f-ci-canonical `b29085df7edbdee01d220478856029b28379fbe5`.
This is the SYMPHONICA surface-energy experiment, not a renaming or promotion of
the repository's separately qualified B0/B1/B2 migration reference chain.

## Route history and current work

This document records the first warm, prescribed-resistance composition. Its
"Deliberate limits" below describe that original route, which remains available;
they do not describe all subsequent opt-in B2 modules. Current atmospheric and
phase interfaces are specified in [SYMPHONICA_B2_TRANSFER.md](SYMPHONICA_B2_TRANSFER.md),
the seasonal contract at source path
`integration/symphonica-b2-seasonal/CONTRACT.md`, and the native winter interface
at source path `tests/b2-native/WINTER_INTERFACE.md`.

The newer route has native shared material calorics, dynamic RSL/stability
exchange, phase canopy and snow/pond pools, E08/PG62 heat, bounded frozen pore
hydraulics and exact native restart state. Source8860c229346 completed actual
Linux O0/O2 controls for all19 original area/PFT routes over two days, including
all four native owner cold checkpoints. The original artifacts were downloaded,
SHA-verified and independently compared: all38 segment pairs have identical
physical CSV/checkpoint bytes. This is bounded integration evidence, not
cross-host checkpoint identity or regional scientific qualification.

On that Windows candidate,17 original routes completed January2024; two Kalm
Feddes--Richards coupling cycles remain under repair. The genuine Helsinki
forest chain reached257 days before a September LAI/capacity contraction
refused its oversized canopy stock. Its required conservative initial release
is specified and isolated in [the capacity event contract](B2_CANOPY_CAPACITY_RELEASE.md);
seasonal wiring and actual event crossing remain separate gates. Longer bare
soil and annual native trajectories continue to expose later physical/numerical
limits. Native daily GASS is carbohydrate assimilation with explicit availability,
not an inferred carbon-GPP series.
Focused caloric Newton trials reuse the native PG62 residual and SF57/E13/SP56
validation, while retaining the original solver for comparison. Their numerical
agreement is not regional scientific qualification. Native vegetation/calendar
application and the full669day/all8479 comparison remain work in progress.
Durable exact-source/evidence navigation is in
`tests/b2-native/WINTER_RUNTIME_RECOVERY.md` and the private SYMPHONICA
`docs/swap-wofost/b2-native-evidence/seasonal-all19-v4/` records. The public
canonical Status-A boundary and historical reference authorities are unchanged.

## Interface decision and scope

The opt-in modules do not change public run_water dispatch or incumbent provider
interfaces. They preserve invariants 1, 2, 3, 5, 7, 13, 20, 21, 22, 23 and 25.
Physical state and candidate results are explicit; only a caller can accept a
trial. No trial updates canopy storage, Boesten memory or the committed water or
heat profile in place. Runtime scratch can change during unsuccessful solves.

The existing surface capacity provider still computes its original methods 1–6
and refuses frost/macropores/mean7. Dynamic top and solver adapter retain their
existing rainfall/ponding/head boundary responsibilities. The old root provider
remains a prescribed sink; the Feddes process remains the single uptake owner.

Inspection of production HeadCalc exposed an important scheduling distinction:
its polymorphic root callback is invoked before the nonlinear iteration, and
the residual uses that cached sink. Merely adding a provider accepting trial
heads does not create endpoint feedback. The real HeadCalc negative control in
`tests/b2-native/richards_contract.f90` preserves this finding. The proposed B2
runtime composition therefore iterates complete water trials from the same
committed base, with one surface/uptake solution supplying the actual prescribed
sink for each trial. Endpoint uptake and flux differences must pass explicit
coupling checks. No incumbent HeadCalc scheduling is changed.

## Modules

- `mod_b2_canopy_interval`: exact constant-rate interval storage and mean wetness;
  overflow, filling and drying. Signed negative demand uses explicitly declared
  whole-surface dew deposition; this is a condensation assumption, not a validated
  wetness law. The analytical helper is the only native implementation.
- `mod_b2_trial_root_sink_provider`: immutable binding and recoverable trial
  diagnostics delegated to the existing Feddes/oxygen process. It is not by itself
  an implicit Richards sink implementation.
- `mod_b2_soil_heat_response`: affine surface response and profile reconstruction
  through the real E08 native thermal solver, including native changing water
  inventory and advective terms. Original E08 gates are retained.
- `mod_b2_shared_surface_energy`: grey canopy/soil radiation, common air humidity
  and temperature, wet/dry canopy and soil temperatures, analytical interception,
  existing Boesten and Feddes processes. Counterfactual unstressed leaf and wet
  soil temperatures define conditional demands, never extra actual latent fluxes.
  Actual root uptake supplies actual canopy LE; stress feeds back on leaf and
  node temperatures, sensible flux and radiation. Resistances are explicit inputs.
- `mod_b2_coupled_interval`: experimental composition behind the existing abstract
  soil-water solver contract; native heat, actual roots and canopy/soil water are
  trialled together. Actual 900-second HeadCalc/E08 composition passes the named
  Windows O0/O2 tests below; no public seasonal producer is implied.

## Deliberate limits and admission

There is no production or regional admission. The atmospheric transfer is a
prescribed-resistance closure, without a new MOST or within-canopy resistance
qualification. Radiation uses fixed grey optics. Wet/dry leaves are massless;
interception-water and biomass sensible heat are not yet included. Constant latent
heat 2.45 MJ/kg is an explicit approximation. Soil native energy retains its own
material enthalpy bookkeeping, but whole-system material heat exchange with roots,
rain and stored canopy water still needs a common surface enthalpy contract.
Consequently neither an algebraically closing atmospheric balance nor the native
soil heat balance establishes a complete whole-system energy qualification.

Snow, freezing, ponding/saturation and macropores are refused by this composition.
Nonzero drainage or additional sources cannot silently enter the root-only
independent water ledger. The existing energy observer 66/85/87 routes only admit
their declared incumbent root type; this route does not relabel those receipts.
The existing public application remains available.

No Darcian method or graded grid is selected for production: prior spatial
refinement experiments show that the large coarse-grid evaporation reduction is
not a sufficient selection criterion. Current native capacity is retained as a
named baseline. Independent transient refinement/cost qualification remains open.
No new root, optical, resistance or Boesten parameters have been fitted to ET.

## Targeted evidence and recovery

`tests/b2-native` contains real native process and composition drivers. Python
only compiles, runs and independently checks products; it does not calculate the
model trajectory. Use registered external O0/O2 build directories. Exact compiler
commands, source hashes and native output are retained in the generated receipts.
Tests exceeding five minutes and broad F-CI are not selected: production dispatch,
legacy equations and existing public interfaces are unchanged. Existing capability
admission is not inherited for these new modules. The scope is implemented/tested
only where a named native receipt exists; canonical admission and field validation
are NOT established. See the accompanying evidence JSON for measured results.

The coupled fixture is a discriminating integration gate, not a regional run.
After convergence and conservation pass, remaining next steps are the material
enthalpy/condensation contract, seasonal forcing/geometry adapters, the guarded
public application route, unsupported winter/surface regimes, restart serialization,
regional comparison and independent field evaluation. Keep this status until
those acceptance decisions exist.

## Measured native gate

The compiled postimage is `6d31bdafd592744898e391cd526732a74e969e95`.
Full commands, raw executable stdout and verified hashes for all six contracts
at both optimizations are retained in
[Windows receipts](b2-native-evidence/windows-native-receipts.json).
The 900-second manufactured four-compartment integration converges in 19 outer
iterations. Independently reconstructed full water residual is 3.83e-16 mm;
native soil caloric inventory minus actual external transfers is -3.11e-15 J/cm2;
the massless surface energy residual is -7.86e-6 W/m2. Endpoint Feddes mismatch
is 7.83e-10 mm, conductive heat-interface mismatch 8.64e-11 W/m2. Actual EIC,
soil evaporation and transpiration are .0137181/.0176306/.0257338 mm. O0/O2
native output is identical on this Windows host. Repeated trials after seven
domain/input refusals reproduce the original candidate heads exactly.

These are verification fixtures, not a measured site or a timestep/spatial
convergence study. The small residuals are accounting results; they do not imply
scientific accuracy at that precision. The separate HeadCalc negative control
closes water to 4.51e-17 cm but differs from endpoint Feddes extraction by
.002972045236 cm/day, confirming why the outer coupling is necessary.

| Acceptance dimension | Decision at this checkpoint |
| --- | --- |
| Native shared surface + actual Richards/root/heat interval | TESTED, bounded warm fixture |
| Exact canopy mean and signed dew storage law | TESTED numerical controls; dew law not field qualified |
| Physical retry nonmutation | TESTED exact repeat after refusals |
| Atmospheric and native soil balances | TESTED separately; complete transported-enthalpy system OPEN |
| Native cold restart and full public application | NOT IMPLEMENTED for this B2 composition |
| Spatial/time convergence and regional performance | NOT QUALIFIED for this composition |
| Snow/frost/ponding/macropore regimes | REFUSED; existing production routes preserved |
| 669-day five-region B2, B0/B1/B2 evaluation | NOT EXECUTED; producer domain incomplete |
| Independent observation/vegetation/GPP validation | NOT EXECUTED |
| Scientific qualification and canonical admission | WITHHELD |

The task remains active and resumable. No accepted production option, release
tag or qualification authority is advanced by this checkpoint.

## Successor warm caloric contract (implementation in progress)

The successor is an explicit opt-in, preserving the previous massless latent-only
experiment as a control. It uses the native E08 reference 0 C and liquid specific
heat4180 J/kg/K, with the original native canopy calorics L0=2501000 J/kg and
vapor specific heat1819 J/kg/K: hl=4180T, hv=2501000+1819T. Phase-change latent
heat is hv(T)-hl(T). Vapor enthalpy uses surface donor temperature on evaporation
and air-node donor temperature on condensation. Atmospheric inflow uses forcing
temperature; outflow uses node temperature. Latent and full vapor enthalpy are
distinct diagnostics and never both charged to one ledger.

Wet canopy aggregate radiation and sensible exchange are weighted by analytical
mean wet fraction. Intercepted rain enters at declared rain temperature, overflow
leaves at wet surface temperature, and liquid stock change is
4180(S1*Twet-S0*Twater0), updated once. Dry canopy receives actual root-water
enthalpy from the native candidate soil profile. The soil skin receives uncovered
rain and canopy overflow; it passes signed actual native top liquid enthalpy into
E08 and vapor enthalpy to the shared node. Its conductive G stays separately
owned. Net infiltration's donor temperature is skin temperature, not ambient air;
native outflow retains the actual soil donor. The native affine heat adapter now
returns both conductive and liquid-transfer responses without copying its solver.

The air node conserves both vapor mass and sensible-plus-vapor enthalpy. The
independent whole inventory is soil sensible change plus canopy-water sensible
change. External terms are net radiation, atmospheric sensible/vapor exchange,
gross rain enthalpy, native bottom conduction/liquid exchange and native poregas
exchange. Soil-top and actual root-water enthalpy cancel internally. The existing
poregas replacement assumption exchanges directly with ambient air; that external
heat is explicit and is not hidden in canopy H or G. This is a declared warm
liquid model; it does not license phase change or frozen-water calorics.
