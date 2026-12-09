# Source-bound normalized macropore water projects

Status: Windows/Ubuntu O0/O2 qualified normalized water profile, admitted by
PR1963 at canonical4e5937265988a64462b99734d8d0310acafc3754.
Qualification and admission authority:
integration/macro-project08/STATUS.json and CONTRACT.md. This interface is
independent of Andelst dimensions; it is not an arbitrary legacy SWP converter
or a second field validation.

The public option is `--macro-v5-project`. Supply a UTF-8 project manifest with
schema `macro-v5-project/1`, explicit provenance role/reference, positive int64
tile_id, numerical_profile=original-macro-core and inputs naming four regular
files by relative path and SHA256: material, initial, boundary and forcing.
All fields are mandatory. Duplicate JSON keys, nonfinite values, linked or
escaping paths, changed source bytes, missing vectors and unknown options are
refused. All original file bytes are retained in the build bundle. Every native
packet is regenerated from those sources before native execution; CRC and a
rewritten claimed packet digest cannot replace source binding.

Material uses the admitted macro-v5-normalized-material/1 document and50702
production normalizer. Every soil/shrinkage/initialized v5 coefficient is
explicit. Initial schema macro-v5-initial/1 selects only
material-hydrostatic-equilibrium with pond_cm=0 and canopy_cm=0. The explicit
material groundwater level seeds the existing complete macropore state; no
unqualified memory fields are invented. The boundary schema macro-v5-boundary/1
requires bottom_mode2, swkimpl0, swkmean1, swsophy0, matrix_drainage_levels1 and
root_extraction=disabled. These are physical selectors, not numerical tuning.
Nonzero root uptake needs its separately owned crop/root source mapping and
is refused here. Arbitrary initial pressure/moisture and active canopy/crop,
heat, chemistry and alternative bottom selectors are outside this profile.

Forcing schema macro-v5-forcing/1 contains explicit contiguous intervals starting
at0. Each supplies t0_day, t1_day, top_flux_cm_day, bottom_flux_cm_day,
net_rain_cm_day, root_extraction_cm_day, subsurface_irrigation_cm_day and
matrix_drainage_cm_day. The last three are complete cell arrays, never implicit
zeros; root values must be zero for this profile. Rain, irrigation and drainage
sink rates are nonnegative. Top and bottom flux retain the existing kernel
sign convention: matrix inventory has -dt*top_flux+dt*bottom_flux, while the
separate original macro-top input receives net rain. Source providers must
supply a consistent coupled physical forcing; this adapter derives no weather,
crop demand, surface partition, calibration or initialized v5 coefficients.

```text
python -B tools/solute/run_water.py --macro-v5-project --build-only --input C:/input/project.json --output C:/output/build --kernel-opt O2
python -B tools/solute/run_water.py --macro-v5-project --build-bundle C:/output/build --output C:/output/hot --intervals 2
python -B tools/solute/run_water.py --macro-v5-project --build-bundle C:/output/build --output C:/output/cold --intervals 2 --restart C:/output/hot/accepted-interval-1.zip
```

Use fresh external output directories. One whole forcing interval is one native
route, capped at20seconds. Original30Newton/4backtrack/4retry/16commit,
dtmin1e-5day, temporal1cm and mass1e-9cm budgets stay fixed; no public option
relaxes them. Native component traces must close at the original child budgets.
Independent native matrix/macropore/pond/canopy stocks and source/build-bound
accepted history gate all output. The first refusal or timeout stops execution.

`latest-accepted.zip` and selected interval capsules contain the complete native2
state plus exact input/build binding and original-initial cumulative history.
The native2file alone has no internal raster certificate and is not an own
public restart. The external complete capsule checks geometry/material/source,
executable/host, clock, every linked row and component/interval/cumulative
balances before any native call. JSON history has canonical key order and CSV
history is reproduced after a cold continuation. Pending output is incomplete.

The selected qualification is only the original general07 manufactured five-cell,
two-domain10cm/daypulse over[0,.001] followed by zero input over[.001,.002].
Its source material, forcing and numerical settings are unchanged. Compare
against actual original same-host O0/O2 native proof, including own cold output;
this is configuration verification, not field data. A second authentic complete
case, source-specific coefficient derivation and full legacy crop/weather
translation remain open. The old optional Andelst project and default/nonmacro
launcher branches keep their separate existing contracts.

A complete runnable example is
`integration/macro-project08/example/project.json` in the repository. Its five
source files are byte-identical to the actual qualified manufactured context;
keep them together. From the repository root, replace the example input in the
build command with this path. Build/run output must remain outside the repository.
The example is not an authentic second field case.
