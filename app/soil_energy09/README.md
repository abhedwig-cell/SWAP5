# Guarded cumulative soil-energy transactions

Experimental implementation; not yet canonically admitted. The qualified
Energy08 equation, supported domain, explicit thermal forcing and original
native files remain unchanged. This adapter adds the existing absolute
1e-9 J/cm2 cumulative criterion to each accepted public proposal.

Use the existing Energy08 build route, then import
`app.soil_energy09.transactions.EnergyColumn`. Constructor and prepare/discard/
accept operations follow the original EnergyColumn interface. Its private worker
output is audited before prepare returns. Every accepted checkpoint also stores
the initial inventory, accumulated boundary/source energy, latest physical
inventory, clock and runtime/source identity. Cold continuation retains that
origin; an old checkpoint lacking it is refused rather than silently resetting
the energy budget. Native result.end and macro.bin are unchanged.

Rejected or discarded work leaves the accepted ledger and origin unchanged.
Receipt, trace, source, native or accepted-ledger mutation is refused. Publication
failure requires disk recovery. Each candidate remains subject to the unchanged
step-level E08 acceptance, and the added guard reconstructs physical energy from
actual requests and temperatures without calling a temperature solver.

The declared scope remains fixed soil, liquid water and dry gas with explicit
external donor/reservoir forcing. No snow, phase change, active vapor, mechanics,
active macros or whole soil/plant/atmosphere qualification is introduced.
SWTILL1/SWBOTB9 remains excluded. See integration/nomacro-energy09/CONTRACT.md.
