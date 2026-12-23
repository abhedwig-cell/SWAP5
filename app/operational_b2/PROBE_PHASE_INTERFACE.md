# Numerical phase probes — not physical admission

`probe_phase_patch.py` acts only on owned frozen native copies after the
caloric/material-context patches. It factors the existing PW31 constitutive
candidate calculation once. Original full APIs call that same calculation and
retain their original complete E13 trajectory evaluation.

`pure_water31_probe_t` and `b2_phase_pool_probe_t` are separate numerical types.
They contain no `produced` or physical-ledger member and use unique nonzero
candidate status codes. The native pool's one common body retains its material,
supply, phase, tracer, drainage and temperature arithmetic; its numerical branch
uses prepared material properties and skips trajectory allocations/checks.
This branch can return a numerical candidate that the full E13 gate rejects.
That distinction is intentional and explicitly tested.

These APIs are currently component primitives, not an enabled operational
route. A future numerical root must be reevaluated through the complete current
native callbacks at the same physical point, including gross ports, native
root, water, heat and composed phase certificates. Only that full bundle may be
returned as physical output. Any failed probe/certificate must fall back to the
original full solver. Probe objects must never be copied into physical result
objects or given a fabricated produced flag.

Optional `patch_canopy` adds a distinct `b2_phase_canopy_probe_t` to the same
native analytic allocation/overflow body. It carries numerical throughfall,
phase and tracer candidates without trajectory arrays. Full canopy APIs still
perform the original final variable E13 evaluation. Rain overflow and the exact
empty shortcut are compared against those full APIs; minimum positive IEEE
inventory is never classified as empty.

`operational_probe_patch.py` adds separate numerical wet/ground receipt types.
Each physical/probe pair delegates to one private callback body. Ground's
canopy port is passed as explicit readiness/throughfall/temperature scalars;
no fabricated physical canopy produced flag is needed. Probe coordinate
decoding uses the same native PW31 constitutive owner and prepared material
query. Full public callback APIs retain their original complete receipts.
These maps are still components: Shared must perform a fresh full evaluation
and its existing composed certificate before any physical result is produced.

O0/O2 tests preserve original complete native receipt words within each build
and compare numerical/full candidate words for warm/cold/mixed and positive
`1e-310` states. Native zero-sign differences across optimizations are retained.
The bounded primitive timing is not a full1035 or full8479 performance claim.
