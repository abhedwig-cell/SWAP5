# Explicit soil energy extension

This opt-in model closes sensible energy for a fixed soil matrix containing
liquid water and dry pore gas. The existing original conduction-only B1 and
practical release remain the default. This is a new physical formulation,
qualified against the independent E08-REF model, not an assertion of equivalence
to the old heat equation or every historical SWAP configuration.

Every incoming liquid/gas donor temperature and thermal boundary reservoir is
explicit. The original-project bridge selects a local-displacement gas model:
changing pore gas exchanges with an external local reservoir, not a measured
legacy gas flux. The example forcing is a controlled scenario, not field data.
Supply a provenance-bound forcing file for a real application.

The original-project bridge currently requires SWHEA1, SWMACRO0, SWCALT2, no active
snow/frost/tillage and zero bottom conductive heat flux. Phase change, vapor,
mechanics and whole soil/plant/atmosphere closure require other physical owners.
Unsupported domains are refused. SWTILL1/SWBOTB9 is excluded throughout.

Create an ordinary current original-project parent with the existing
tools/solute/run_original_project.py --build-only route. Then build the energy
bridge from that parent and its exact native provider:

    python -B app/soil_energy08/original_project.py --build-only --project <case> --forcing <explicit forcing> --parent-bundle <parent> --provider-build <provider/build> --opt O2 --output <new energy bundle>

The builder checks original inputs, source/object identity and native compiler
compatibility. Never mix frozen modules from another compiler or host.

The `--water-acceptance energy-cell-stock-v1` build option adds a
stricter cell and column Newton acceptance requirement inside the original
water solver. It currently permits only the declared 34-cell, closed-bottom6,
nonmacro/no-tillage/no-drainage/explicit-conductivity domain. It retains the
local gas-reservoir energy model and changes no physical stock or port.
The build and checkpoint identity record this numerical selection. Select it
only at build time; a run uses its bundle's bound policy. `original` remains
the default. The named two-day manufactured prescribed-heat-reversal profile
has local and native Windows/Ubuntu O0/O2 qualification. Other periods or field
inputs do not inherit that application qualification. Canonical admission is
tracked separately in `integration/nomacro-science102/STATUS.json`; this option
is not a general B1 or whole-crop energy promotion. See that unit's
`QUALIFICATION.md` for measured books, rollback scope and retained differences.

Run with the new energy bundle:

    python -B app/soil_energy08/original_project.py --project <case> --forcing <explicit forcing> --build-bundle <energy bundle> --days <end day> --output <new run>

Add --restart <accepted checkpoint> --restart-day <cut day> for disk recovery.
The complete native image and exact forcing/build/runtime binding are checked.
The original native codec already retains the needed thermal state; no new
thermal footer or weakened checkpoint check was introduced.

For externally accepted daily coupling use EnergyColumn in transactions.py:
prepare produces private native output, discard leaves the accepted origin,
and accept uses the existing durable publisher. Changes to source, native
content or forcing are refused before accepting a proposal. Publication failure
requires explicit disk recovery. This proves accepted-origin semantics; it
does not claim every historical process can reuse dirty solver scratch.

The actual SRC kernel has no I/O, legacy global state or saved physical state.
It requires independent water and gas volume closure and absolute cell/column
energy residuals <=1e-9 J/cm2. Independent qualification checks every physical
face, external source, changing inventory and cumulative prefix at the same
absolute energy limit, against a 100-digit residual-operator reference.
The six-day application qualification does not promise that arbitrary future
periods have already passed the cumulative criterion.

See integration/nomacro-energy08/CONTRACT.md, STATUS.json and raw custody.
