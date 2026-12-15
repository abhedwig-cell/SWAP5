# Native source-bound vegetation column

`vegetation_column.f90` composes the existing B2 seasonal physical owners with original crop calendars and native crop/root owners. It is experimental; bounded prefix evidence does not qualify a full regional season.

```
vegetation_column CASE FORCING NEW_OUTPUT maxstep restart.b2state|- arithmetic rsl PHASE VEGETATION_DIRECTORY DAILY_WEATHER stop_seconds|- strict|budget recompute|prepared
```

Defaults remain arithmetic capacity and strict numerical mode. Darcian wet/frozen restart support is not admitted. Argument11 is an explicit accepted-time checkpoint bound, labelled `CHECKPOINTED_PREFIX`; it cannot produce a complete-horizon receipt. Argument13 chooses recomputed/reference versus prepared native root oxygen environment (new app default prepared). The implementation path is recorded separately and changes no physical configuration/state identity. The private prepared environment refuses stale hydraulic, thermal, biomass and oxygen parameters; native potential-dependent uptake is always reevaluated. Existing shared surface callers default to recomputation.

Argument12 binds the shared seasonal numerical profile. Its mode is recorded and included in native restart configuration. Shared external forcing/daily-weather paths are supported.

The vegetation case header is `SWAP5_B2_VEGETATION_CASE_V1`. It omits the inactive forest Feddes header. Soil rows append actual source bulk density (kg/m3) after Ksat. The forcing header is `SWAP5_B2_VEGETATION_FORCING_V1`; rows contain label, start seconds, duration seconds, air C, specific humidity, pressure Pa, SW/LW W/m2, rain mm, wind m/s, reference height m, BLH m, rain C, snow mm and snow C. LAI, cover, canopy height and roots are supplied by the accepted native vegetation owner, never replayed B1 growth.

Original microscopic grass/maize routes use actual source De Willigen parameters and existing native MvG/matric-flux tables, adaptive roots, native WOFOST state, and Bartholomeus respiration/soil parameters in original ordering. Unsupported original microscopic frost stress is refused. Prescribed forest/shrub/wetland use each original calendar/CRP, native fixed phenology, original LAITB/CHTB/RDCTB and original macro Feddes/frost owner. Bare and calendar-inactive annual routes are structural zero vegetation, with no supplied forest uptake parameters or dormant biomass growth.

Every accepted physical interval is published by the typed physical kernel after independent water/caloric guards. Its actual kernel checkpoint/certificate and native root flux/stress integrals feed the immutable accepted daily crop window. Only successful native crop and delivery transactions publish the next crop state. Grass commits at day end; source annual germination and growth consume their accepted prior-day window at the next original morning. Completed daily output is timestamped to the consumed window. The final pending annual window requires its genuine following morning weather and physical state; it is retained in native restart rather than falsely completed.

`crop_daily.csv` exposes source-native PGASS/GASS in kg CH2O/ha/day with explicit availability/disabled flags. Blank unavailable GASS is not zero photosynthesis and is not labelled validated GPP. Physical interval fields include component radiation/sensible/latent heat, actual native aerodynamic node and leaf/soil temperatures, canopy state and potential/actual transpiration.

Native composite restart consists of `.b2state`, `.winter`, `.canopy` and `.crop`. The crop file carries actual crop kernel state, unfinished accepted-window integrals, management/lifecycle state, calendar, weather and stress carry. CRC, case identity, frozen source/compiler image, exact source-packet bytes, physical lineage/revision/time and native state guards are checked before publication. No CSV-to-state restoration is supported. A changed source image is deliberately incompatible.

Build from registered external storage with `vegetation_build.py OUT --opt O0|O2`. It freezes all production-only source bytes before compilation. Use `--source-build EXISTING_BUILD` to compile the other optimization from exactly the same frozen source bytes while other agents edit the checkout. The build receipt records source/compiler/image/executable hashes. The Python wrapper preserves raw refusal/timeout output and authentic input bytes.

Tests include source-specific microscopic uptake/O2 ordering, macro frost and bare checks, native 60-day controlled grass and120-day controlled annual transactions (explicitly manufactured weather/physical carrier), and an actual-input bounded cold restart with corrupt/mixed-generation/source-byte negative controls. Actual23h refusal, actual3h cold restart and partial route controls are retained centrally in SYMPHONICA `vegetation-native-binding`. Continuous actual full-day/full-season application remains gated on the shared seasonal phase/throughflow solver verification.
