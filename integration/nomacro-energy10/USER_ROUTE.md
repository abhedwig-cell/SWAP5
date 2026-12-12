# Prescribed surface heat flux with complete sensible soil energy

This is the bounded Energy10 extension, not a change to the original B1 or the
default practical release. Read STATUS.json for actual admission. Its volume is
fixed soil with liquid water and dry pore gas; snow, freeze/thaw, active vapor,
tillage, macros and whole soil/plant/atmosphere energy are outside this model.
SWTILL1/SWBOTB9 remains excluded.

In an otherwise supported original project, select SWHEA1, SWCALT2,
SWTOPBHEA3, SWBOTBHEA1 and TGSOILFILE='<your file stem>'. The original .tgs
reader consumes GC and the DATET/TGTOP table, in W/m2. Positive flux enters the
soil. Supply actual provenance-bound heat forcing; the qualification table is a
labelled control and is not recommended as measured project data. The existing
reader applies GC once; the adapter applies8.64 and actual step duration once.

Use the existing explicit donor file with ENERGY08_LOCAL_DISPLACEMENT_V1 and
boundary mode0. Its six donor temperatures identify rain/surface inflow,
groundwater inflow, irrigation, root return, drainage return and incoming pore
gas. The final two reservoir-temperature values remain required finite format
fields but are inactive for top3/bottom1. A mode1 reservoir override conflicts
with the prescribed flux and is refused. Incoming water and the named local
gas-displacement model are explicit physical assumptions; unknown active donor
energy must never be silently assigned zero.

Build an ordinary current original-project parent with
tools/solute/run_original_project.py --build-only, then use
app/soil_energy08/original_project.py --build-only with that parent, its matching
native provider, your project and donor file. Original .mod files require the
same compiler identity; changed inputs/runtime require an explicit new build.
The .tgs file is part of the ten-file qualification input identity and cannot
change while retaining an accepted origin.

For durable cumulative acceptance, use
app.soil_energy09.transactions.EnergyColumn with the new energy bundle. Prepare,
discard and accept retain the cumulative origin and the complete native image.
Recover with that guarded accepted checkpoint; an old checkpoint without the
energy-origin ledger is refused. The existing run command is also used as the
bounded physical-worker route in qualification; its kernel step checks are not
an automatic claim that an arbitrary longer trajectory passed the cumulative
criterion. Keep separate legacy worker processes for parallel columns; the
qualified adapter interaction is sequential per parent Python process.

energy08-trace.txt exposes each physical request/result.
energy10-boundary.txt exposes actual time, step duration, scaled flux, boundary
conductivity, cell thickness, accepted top-node temperature, accepted TeTop and
original table position. Tests independently verify every row and full energy
ledger, exact cold continuation across a future table knot and native equality.
No additional restart footer or numerical tolerance was introduced.
