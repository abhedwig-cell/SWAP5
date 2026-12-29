# Public original-project energy and numerical water acceptance

Proposed, not qualified or admitted. Baseline is canonical
5473e9a653f0f7c8e488c60721cc74c32f1d71a8. The scientific authority for
the prior bounded original-caller profiles is code admission
8fe82aa1fd4ddfadd2db6d0412ee1392b9867c8c, not its metadata successor.

The existing public `app/soil_energy08/original_project.py` route owns this
change. Add an explicitly selected numerical water acceptance policy in its
builder. Keep the existing default, physical equations, soil coefficients,
original input files, numerical tolerances already required by the parent,
native codec and durable publisher. No parallel application or state owner.

The additional Newton acceptance checks use the water solver's own cell
residual F in cm/day: both 10*dt*max(abs(F)) and
10*dt*abs(sum(F)) must be <=1e-13 kg/m2. F remains private to HeadCalc.
Only acceptance is stricter; never fit a stock or flux to a residual. An
unconverged minimum-step trial must not continue as an accepted physical step.
Bind the selected policy, exact parent generated source, policy source,
generated source and executable to the build and restart identity.

Public energy remains the explicit LOCAL_DISPLACEMENT gas-reservoir model.
The counterflow gas fixtures in science99/100/101 are not its application
qualification. Real liquid ports retain their original owners and signs;
gas displacement uses the declared external reservoir temperature. E08 owns
the cell temperatures and complete sensible stock/port accounting. Units are
cm, days, degrees C, J/cm2; original prescribed W/m2 becomes 8.64 J/cm2/day.
No heat flux may be inferred from a failed energy balance. Phase change,
vapor, dry crop tissue, pressure work, Darcy dissipation and kinetic or
gravitational energy are outside this sensible contract.

Before producer execution, persist an exact source/input/provider selection.
The initial qualification domain is the original34-cell manufactured
nonmacro, no-tillage, no-drainage, BOT6 closed-water profile, with original
physical coefficients and explicit positive/negative prescribed heat.
It is a controlled verification fixture, not a recovered field calibration.
SWTILL=1 with SWBOTB=9 is excluded, including negative model executions.

A: reuse unchanged E08 constitutive/linear-solve proofs only under literal
equations, parameters, source and numerical limits. Do not execute sealed
source/science owners at a new HEAD.

B: select the new policy-to-water-acceptance interface, real water-to-energy
stocks/ports, source/cache/forcing identity, rejected thermal callback image
and exact direct retry. Distinguish the declared public thermal/water image
from all private original scratch and from a complete coupled-step rollback.
Failure traces cannot become accepted books. Do not confuse restarting a fresh
worker with undoing every donor substep inside a worker.

C: select one full two-day public application with an explicitly prescribed
positive-to-negative heat table and own whole-native hot/cold continuation.
Use the actual original AFGEN_2 interpolation at its original time, not an
assumed piecewise-constant or post hoc fitted heat rate. Select
fixed-original-origin energy and mass,
and accepted-origin prepare/discard/retry/publication. Use independent actual
requests/results and a high-precision residual-operator reference, at unchanged
cell/column/prefix energy <=1e-9 J/cm2, mass <=1e-12 kg/m2 and temperature
<=1e-10 C. Crop/root-active composition needs its own affected interface
selection; these root-free cases cannot establish crop energy completeness.

Architecture invariants 1,2,3,5,7,13,22,23,25: one existing application/kernel;
numerical policy separated from physical gas model; water residual remains
inside its solver; no new persistent physical state or restart schema.

Practical preservation, this bounded qualification, general release readiness
and historical scientific equivalence are separate judgments. None is promoted
by this prospective contract. Preserve original failures and unequal bytes.
