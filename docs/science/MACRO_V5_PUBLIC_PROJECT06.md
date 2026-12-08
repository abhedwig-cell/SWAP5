# Public macropore v5 water application

## Candidate scope

This full-project route is implemented on `codex/macro-release06`; canonical
admission and the complete-period qualification remain pending. Current authority
is `integration/macro-release06/STATUS.json`, not this usage example.

The explicit `MACRO_V5_ANDELST_WATER` profile reads the registered original
Andelst project and selects the hydraulic-potential-wall-v5 water formulation.
It uses the same production Full Richards/FMR application, transaction owners,
drainage, prescribed crop calendar, Rutter interception and Boesten evaporation.
The normal launcher remains `tools/solute/run_water.py`.

The selected period contains481original days, two prescribed crops, their
harvest endpoints and the intervening bare period. The source project is
immutable. The explicit water selection creates a private execution view with
SWHEA1projected to0; its inverse and every original input hash are recorded.
This does not qualify macro heat/chemistry or historical SWAP4.3.1equivalence.
The profile accepts its registered source files; it rejects altered or arbitrary
projects instead of silently assigning them Andelst parameters.

## Build and run

Use the source checkout containing the selected implementation, Python3.13
and a qualified gfortran compiler on PATH. Windows qualification currently uses
gfortran16.2.0; Ubuntu qualification is pending. SWAP5developers allocate all
output with the shared storage tool. Choose fresh output directories outside
the checkout and OneDrive. Existing output directories are never overwritten.

From the checkout, build once:

```text
python -B tools/solute/run_water.py --macro-v5-water --build-only --input reference/swap-4.3.1/projects/3.macroporeflow --output C:/SWAP5-output/andelst-v5-build --kernel-opt O2
```

Run the complete original period through the same public entry:

```text
python -B tools/solute/run_water.py --macro-v5-water --build-bundle C:/SWAP5-output/andelst-v5-build --output C:/SWAP5-output/andelst-v5-run --checkpoint-at 232 --checkpoint-at 365 --checkpoint-at 480
```

The build bundle owns prepared source input, executable, source/compiler hashes
and the exact application binding. A run requires that binding's source/host
revision. `--days N` explicitly requests an original-initial prefix ending at
dayN; omitted means the complete registered period. All native jobs are planned
as whole original days with20seconds total per process, including creation.
The application stops at the first refusal, timeout or failed balance.

## Output and recovery

`RESULT.json` states whether the requested prefix or full period completed,
the last accepted day and each actual native process budget. A failure is not
a completed period. Each `day-NNNN` directory keeps its stdout/stderr and native
files. A failed day's private retained state is diagnostic evidence.

`daily.csv` and `daily.jsonl` contain complete original-initial accepted history,
including after a cold restart. Water stocks and integrated fluxes are centimetres
per total column area. Stocks are separate for matrix, macropores, pond and canopy.
The output includes actual matrix/macropore storage changes, signed opposite
internal transfers, matrix surface/bottom/net lateral-root-drain amounts and
macro surface/bottom/external outflows. Surface macro entry includes pond transfer;
covering-layer transfer belongs to the paired internal amounts. Each accepted
child's separate inventories and the complete daily sums are checked independently
from the canonical total-water receipt.

`latest-accepted.zip` is atomically replaced only after a fully accepted,
independently balanced day. It contains certified native4state and the exact
input/build binding with linked original-initial cumulative history. Explicit
`accepted-day-N.zip` files preserve selected earlier recovery points. Resume with:

```text
python -B tools/solute/run_water.py --macro-v5-water --build-bundle C:/SWAP5-output/andelst-v5-build --restart C:/SWAP5-output/andelst-v5-run/latest-accepted.zip --output C:/SWAP5-output/andelst-v5-resumed
```

Use a new output directory. Restart verifies the physical clock, material, native
CRC, all linked output rows and their component/total balances before native
work. The bundle is pinned to its executable and host source; a different build
is not an own restart under this contract. A final-day capsule is a closed-period
record. A `.pending` publication is incomplete and is never an accepted recovery
point. Native state alone does not provide complete cumulative output continuity.

## Relationship to other options

Without `--macro-v5-water`, the established launcher and its named nonmacro
profiles keep their original dispatch. Their independent admission contracts
still apply. The separate legacy Andelst donor-macro implementation is not
selected by this flag.

The independent10cm/two-cell rain-and-rapid-drain application verifies a second
hydrological configuration of the shared kernel. It is documented module and
application verification, not a second historical field dataset. General field
applicability, arbitrary source-project mappings, thermal/chemical combinations
and historical scientific equivalence retain their separate qualification scope.
