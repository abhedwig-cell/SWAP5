# SWAP5 Joint RC1 — candidate for owner review

This is a release candidate, not an approved general release or a final tag.
Read `integration/release-consolidation01/STATUS.json` and the qualification
matrix before using a profile. Pending or failed evidence is not qualification.

## Install and verify

Use a fresh extraction directory, Python3.13 and a supported GNU Fortran/GCC/ar
toolchain on PATH. The nonmacro original-source provider currently accepts GNU15
or16. Windows MSYS2 UCRT64 is supported by the qualified practical route;
Ubuntu must use a supported compiler rather than assuming any system version
is admitted. Each recorded host/compiler/optimization is a separate context.
Macro has additionally qualified GNU13.3 contexts under its own authority.

Verify the archive SHA256 against its supplied receipt. `RELEASE_MANIFEST.json`
names the exact source commit and hashes every distributed file. No Git checkout
is required. Source identity is read from the verified manifest; it never invents
a Git HEAD. New output directories must be outside the extraction directory.
The Python user routes use the standard library. All source and example inputs
needed by the selected routes are included.

In every command below replace `OUT` with an **absolute** external directory,
for example `C:/SWAP5-output/rc1` on Windows or `/tmp/swap5-rc1` on Ubuntu.
Run the commands from the extracted source directory. `OUT` is a placeholder,
not a relative directory to create inside the source package.

## Profile A: SWAP5 Water

The qualified practical scope is the original Grassgrowth1827day,
Hupsel1096day and prepared SaltFarm04dS1461day applications. Water, their original
crop/root and meteorological processes, applicable drainage/lower boundary,
original heat and applicable conservative/reactive solute follow their existing
case contracts. This does not admit every Cartesian combination of options.

Prepare original sources once; this compiles but does not execute a model:

```text
python -B tools/solute/run_water.py --no-macro-release --prepare-sources --reference-work OUT/provider
python -B tools/solute/run_original_project.py --project reference/swap-4.3.1/projects/1.hupselbrook --reference-work OUT/provider --build-only --kernel-opt O2 --donor-opt O2 --output OUT/hupsel-build
python -B tools/solute/run_original_project.py --project reference/swap-4.3.1/projects/1.hupselbrook --reference-work OUT/provider --build-bundle OUT/hupsel-build --checkpoint-at 365 --timeout-seconds 300 --output OUT/hupsel-run
python -B tools/solute/run_original_project.py --project reference/swap-4.3.1/projects/1.hupselbrook --reference-work OUT/provider --build-bundle OUT/hupsel-build --restart OUT/hupsel-run/accepted-column-1-day-365.zip --restart-day 365 --timeout-seconds 300 --output OUT/hupsel-cold
```

For Grassgrowth select `--project reference/swap-4.3.1/projects/2.grassgrowth`.
For SaltFarm use `run_water.py --no-macro-release --model HYBRID_SALTFARM_WATER`
with the same provider/build/run options and no `--project` argument.
SaltFarm uses the provider's original workbook preparation, not the incomplete
loose historical template. Named registered routes retain their own policies.
The separately documented `run_original_project.py --project DIRECTORY` route
retains `original-adaptive-day-seed-v1` and original output/TSPACK selection.
An arbitrary valid input is not automatically scientifically validated.

Original reports are in `original/`; `daily.jsonl`, RESULT/BUILD records and
accepted ZIPs retain machine-readable budgets, provenance and recovery state.
The retained 35day independent-water example is separate bounded verification
of tillage, hydraulic caches and drainage, not a fourth field calibration or a
promise that every tillage combination is supported. It requires its explicitly
recorded redistribution/time/water-polish policies; do not omit those switches.

```text
python -B tools/solute/run_water.py --model HYBRID_NOMACRO_WATER --experimental-project integration/release-consolidation01/examples/independent-water --original-output --experimental-time-step-policy configured-dtmax-physical-growth-v2 --experimental-tillage-reference tillage-saturated-redistribution-reference48-v1 --experimental-water-polish-policy tillage-strict-water-1e-12-pond-jacobian48-v2 --reference-work OUT/provider --build-only --kernel-opt O2 --donor-opt O2 --output OUT/independent-build
```

Run using the same selectors, replacing the three build switches with
`--build-bundle OUT/independent-build --days 35 --checkpoint-at 14 --output OUT/independent-run`.

## Profile B: SWAP5 Water + Macro v5

The field-input application is the original481day Andelst water profile with
hydraulic-potential-wall-v5, two prescribed crops and bare period, drainage,
Rutter interception, Boesten evaporation and component output. The public route
accepts registered original input bytes and explicitly projects SWHEA1 to0 in
its private water execution view. It is not original SWAP4.3.1macro equivalence.

```text
python -B tools/solute/run_water.py --macro-v5-water --build-only --input reference/swap-4.3.1/projects/3.macroporeflow --kernel-opt O2 --output OUT/andelst-build
python -B tools/solute/run_water.py --macro-v5-water --build-bundle OUT/andelst-build --checkpoint-at 232 --checkpoint-at 365 --checkpoint-at 480 --output OUT/andelst-full
python -B tools/solute/run_water.py --macro-v5-water --build-bundle OUT/andelst-build --restart OUT/andelst-full/accepted-day-365.zip --output OUT/andelst-cold
```

Every native process retains the existing20second bound and original numerical
acceptance. A failed or timed-out process is not a completed day. `latest-accepted.zip`
is published only after accepted component and total balances. Complete original-
initial `daily.csv`/`daily.jsonl` history accompanies certified native4state.
Never use `.pending` output or an unauthenticated naked native file as recovery.

The second application is a labelled manufactured five-cell/two-domain normalized
water verification project, not a second field dataset:

```text
python -B tools/solute/run_water.py --macro-v5-project --build-only --input integration/release-consolidation01/examples/macro-normalized/project.json --kernel-opt O2 --output OUT/normalized-build
python -B tools/solute/run_water.py --macro-v5-project --build-bundle OUT/normalized-build --output OUT/normalized-run
python -B tools/solute/run_water.py --macro-v5-project --build-bundle OUT/normalized-build --restart OUT/normalized-run/accepted-interval-1.zip --output OUT/normalized-cold
```

This normalized route requires explicitly hashed material, hydrostatic-equilibrium
initialization, zero initial pond/canopy, prescribed bottom-flux mode2 and complete
interval forcing. Crop/root extraction is explicitly disabled with mandatory zero
root vectors. It is not a general SWP/MET/CRP converter. It uses complete source/build-
bound native2capsules; those are not relabelled as native4. `intervals.csv`, accepted
history and selected interval capsules describe its exact accepted chronology.

## Shared kernel, distinct adapters and limits

The two profiles share the SWAP5 transactional/canonical kernel modules and one
source distribution/public launcher. A uses the admitted legacy donor-process
adapter for physical evolution; B uses the production FMR/Full Richards bootstrap.
One common source/contract architecture does not mean one identical executable,
one native schema or a fully unified physical call graph. Neither route gains a
second set of combination-specific equations in this release preparation.

Keep the existing per-profile conservation criteria. Nonmacro daily water and
applicable solute use1e-10 in their recorded units; macro component/total ledgers
have their separate accepted1e-10/1e-9 contracts. Cumulative values are reported
separately. Do not silently impose one profile's number on the other or relax a
number to hide failure. Same-context hot/cold identity is distinct from cross-host
bit equality. Accepted nonlinear convergence/status and original diagnostics are
checked; a full independent nodal PDE/energy proof is a separate scientific claim.

Unqualified scope includes universal field applicability, a second authentic
macro field validation, general macro heat/chemistry, arbitrary original-project
conversion, universal private donor-substep rollback, whole historical compatibility
and whole scientific equivalence. WOFOST/oxygen and stronger cumulative-precision
limitations retain their original evidence. SWTILL1/SWBOTB9 is excluded, including
negative tests. Ongoing energy development is not included from an unmerged branch.

Only the owner can approve a final general release or tag. Candidate qualification,
functional scope, historical compatibility and scientific equivalence are separate
decisions; consult the release assessment and original failure records.
