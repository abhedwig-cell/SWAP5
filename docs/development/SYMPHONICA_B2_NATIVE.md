# SYMPHONICA B2 native integration (experimental)

Status: **EXPERIMENTAL_NOT_QUALIFIED**, workstream HY/TX/RT/VQ, 2026-12-15.
Baseline: integration/f-ci-canonical `b29085df7edbdee01d220478856029b28379fbe5`.
This is the SYMPHONICA surface-energy experiment, not a renaming or promotion of
the repository's separately qualified B0/B1/B2 migration reference chain.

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
  trialled together. This new composition needs its own targeted execution proof;
  source presence is not that proof.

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
