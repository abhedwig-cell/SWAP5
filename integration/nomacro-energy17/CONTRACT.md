# Energy17 finite surface-water heat storage and complete coupled energy

Baseline actual canonical4881f3a5eb56626963c5e108d02fd968b4c7e4df.
Energy16 is admitted, including four successful original scientific jobs and
actual C/S/M source artifacts. It owns the massless bare-soil surface only.
This next work unit must add owned finite pond heat storage; it must not claim
that a closed bare-soil ledger qualifies crop, snow, ice or whole SWAP energy.

Affected invariants1/2/3/4/5/7/9/13/21/23/25: retain the single existing E08
thermal solve and original B1 equations; explicit physical state/forcing;
no rejected physical commit, residual correction or missing-data defaults.

## Physical contract

Use the same liquid/vapor caloric datum as E15: liquid4.18J/cm3/K,
vapor1.819J/cm3/K and vapor reference2501J/cm3 at0C. Inputs are step-integrated
amounts per unit horizontal area: pond liquid depths V0,V1[cm], initial pond
temperature Tp0[C], actual gross liquid inlet R[cm] and its explicit donor Tr,
actual evaporation E[cm], runoff O[cm], signed downward soil top liquid face F,
net radiation Q[J/cm2], air conductance H[J/cm2/K], air temperature Ta,
and pond/soil conductance K[J/cm2/K]. The caller must own the physical law for K;
the massless bare-soil contact distance cannot silently become a pond resistance.
Pond is a declared well-mixed warm liquid control volume with no canopy, snow,
ice, phase equilibrium, radiation penetration, external solids or dry-gas store.
All active data have availability markers. A missing initial temperature when
V0>0 is a refusal, never an inferred air/soil temperature. No universal field
validity is inferred from this explicit finite-volume physical model.

    V1-V0 = R + max(-F,0) - max(F,0) - E - O.
    Up1-Up0 = Cl*(V1*Tp1 - V0*Tp0).
    Up1-Up0 = Q + H*(Ta-Tp1) + Cl*R*Tr
                - (L0+Cv*Tp1)*E - Cl*O*Tp1
                - K*(Tp1-Tsoil1) - Cl*max(F,0)*Tp1
                + Cl*max(-F,0)*Tsoil1.

The coupled backward-Euler surface is eliminated algebraically:

    A = Cl*V1 + H + K + Cl*(max(F,0)+O) + Cv*E
    B = K + Cl*max(-F,0)
    D = Q + H*Ta + Cl*R*Tr + Cl*V0*Tp0 - L0*E
    Tp1 = D/A + (B/A)*Tsoil1.

Feed that affine donor/contact into the existing E08 solve once. No new thermal
factorization or iterative second temperature solver. Independently recompute
the full soil+pond inventories and actual external energies in extended
precision. Retain the1e-9J/cm2 soil/local/pond/combined energy limit and the E15
surface-water gate: absolute1e-10cm and128epsilon times the sum of absolute
initial/final pond inventories and actual surface transports (the new storage
equation's operands); no tolerance tuning to fit a trajectory. A=0 is unanchored and
refused. Produced Tp1 must remain finite and nonnegative. At V0=V1=0 delegate
to the unchanged E15 entry and retain bit-exact surface/soil result preservation.

The component returns a trial result only, never mutates request, prior pond
state or forcing and publishes no accepted result on refusal. New persistent
native pond heat state is required before enabling an original-project pond
route. It must store actual accepted Tp and a complete model identity, refuse
foreign/incomplete/invalid pond state and demonstrate same-process refusal,
rollback/retry and exact complete native cold continuation. Do not prescribe
future pond temperatures as a substitute for that evolving state. E16/default
routes, original native formats and their closed owners remain unchanged;
a new optional pond codec has its own identity and explicit admission.

The compact pond-state owner holds only initialized/depth/temperature, with
temperature exactly0 for an empty water store. Its trial uses the actual prior
state as the initial thermal donor and requires the actual hydrological V0 to
equal the owned prior depth exactly. It returns a separate candidate, so a failed
trial cannot publish a changed committed pond state. A new byte-level codec is
canonical little-endian:8-byte model magic S5PE1701, IEEE754 depth and temperature,
and CRC32 of the first24bytes. Total28bytes. Unknown magic, length, checksum,
nonfinite/negative properties, nonzero empty-store heat state or a foreign
expected hydrological depth are refused. Decode into a candidate only after
all checks; input bytes remain untouched. Outer original checkpoint time and
full physical-input/build binding remain required and are not replaced by CRC.
This component codec alone is not proof of original-project native admission.

## Explicit original-project adapter

The E17 route is separate from unchanged E16/default commands. A new generator
uses the exact admitted E16 adapter and forcing-mapper bytes, with recorded
checked substitutions, to preserve existing original material/cache and thermal
rollback behavior. No original B1 or old production kernel is rewritten.
Require the new ENERGY17_POND_SURFACE_V1 forcing header, atmospheric top1 and
daily Penman meteorology. Add explicit initial pond temperature and nonnegative
pond/soil film resistance [day*cm2*K/J] after the existing donor/reservoir rows.
Finite pond contact is dt/(disnod(1)/heacon(1)+film_resistance); when both pond
inventories are zero use the exact original bare contact. Zero film resistance
is allowed only as an explicit ideal-contact physical input, not a default.
Actual evaporation is (reva+epd)*dt, matching the original headcalc surface
water equation; actual F=-qtop*dt and runoff=runots. No flow is reconstructed
from an energy remainder or altered to force a thermal PASS.

For finite pond use the actual Penman pond radiation rnp-rnl, not bare-soil
rns-rnl. New read-only unvegetated queries expose both actual intermediates
from the same existing PM cores and the same atmospheric contact/temperature.
Existing default and E16 query entries and all ET equations/results retain
their behavior. Active canopy/invalid input remains unavailable. At the start
of a step, original pondm1>1e-10 selects the pond optical branch, matching the
original boundtop evaporation choice; otherwise bare-soil optics applies for
that entire hydrological step, including first formation. This explicit
stepwise optical policy must be checked against actual original Penman fields.

Owned pond state is initialized once and is committed only after all managed
thermal checks. Restore overwrites it only after the new28-byte codec validates
against actual restored hydrological pond depth. The actual generated original
nonmacro macro.bin codec gains that explicit optional section and a separate
S5EP1701 model magic. Its original body/payload is retained through a complete
source inverse. Existing macro.bin/result.end codecs and old routes remain
literal; model/build/input binding additionally prevents cross-model restart.
Preserve complete new result.end/macro.bin bytes, not a temperature-only subset.

## Numerical water closure required by the energy interface

The first actual unchanged-parent1000mm/day control refused before first-day
publication: node1 water residual3.32858740570429745e-14cm exceeded the unchanged
E08 inventory gate2.45855584176324255e-14cm. This is an actual strong-rain
counterexample to assuming that the old daily aggregate water guard implies
each thermal-step inventory. The original source/objects, partial trajectory,
refusal2, empty daily journal and full independently read rejected request are
preserved. This does not invalidate already qualified ordinary water behavior.

Add an explicit separate numerical policy ENERGY17_WATER_CLOSURE_V1 to the new
E17 build identity. It refines convergence of the SAME original Newton/PDE
operator; no second Richards solver or new constitutive law is introduced.
Apply only in the new explicit E17 generated HeadCalc. Preserve old generated
source through an exact inverse and leave existing default/E16 builds literal.

After the original convergence criteria are satisfied, also require actual
step-integrated local PDE residuals, their column sum and the separately owned
surface-water inventory residual to meet one quarter of their existing
128epsilon/absolute1e-10cm representation limits. The fixed fourfold margin
reserves room for the later original flux/inventory evaluation order; it is a
stricter numerical stop policy, not a relaxed physical gate. Evaluate in
extended precision. Layer scale is dz*(theta0+theta1), the column interface
uses the top-cell scale, and surface scale is both pond inventories plus actual
gross incoming/outgoing surface amounts. Missing/nonfinite data refuse closure.
If not closed, continue original Newton iterations or its existing bounded
step-reduction/rollback path. Do not edit water stocks/fluxes or add a projected
balancing source. The unchanged E08/E17 physical gates remain final authority.

Numerical residual assessment has a clean explicit input interface. It returns
worker scratch diagnostics, not column state or a new checkpoint field. The
original HeadCalc owns its own F array; no thermal/other module reads HeadCalc
private arrays. Publish numerical diagnostics from the external thermal adapter
only after accepted thermal state; this adds no kernel I/O. Independently read
the actual node/column/pond diagnostics and actual thermal inventories in the
same accepted step. Qualification must expose residual stagnation or bounded
failure, never hide it behind looser tolerances or easier dry controls.

## Portable executable metadata repair and inherited completed groups

Original science d4ec67033fae4d890c4c84071e82d4e01208dd44/run47978673977:
Windows O0/O2 completed successfully; Ubuntu O0/O2 completed component,
state/codec, actual-original meteorology and numerical acceptance groups, then
failed before the native kernel could launch. shutil.copyfile preserved kernel
bytes but not the executable mode on POSIX. Retain the complete original failed
HTTPs/logs and conclusions. This is a new E17 adapter transfer defect, not an
energy residual failure or evidence that those Ubuntu model days completed.

Replace only that kernel transfer with copy2. Prove the complete one-line
Python builder inverse against d4 and actual copied-kernel SHA. Run a current
local Windows build/launch smoke without repeating qualified model days.

A concurrent source audit found the original minimum-step exhausted-iteration
branch explicitly continues without convergence. The E17 generated HeadCalc
must instead refuse that branch and clear prior numerical scratch at each
entry. No PDE equation, physical state codec, forcing or convergence bound
changes. Prove the exact three control/scratch-only source insertions against
the original d4 generated hydraulic source. The original complete Windows
worker logs contain no unconverged-continuation warning, use closed bottom6
with the active full column, and record a closed numerical assessment for every
qualified step. Those successful-path observations may be inherited; the new
exhausted-minimum-step branch requires a real controlled production refusal
test. Keep original warning/reference behavior available outside the E17 route.

The Ubuntu continuation must read the actual original failed HTTP bytes from
versioned recovery custody, preserve their failed roles and reuse only their
completed unchanged component/state/meteo/water groups. Rebuild the affected
new native adapter from the same original frozen objects and execute Ubuntu's
previously missing primary/cold trajectory plus actual adapter rollback. Do
not rerun completed Windows model periods. Reports keep old and new actors
separate; a composed four-host qualification does not turn the first workflow's
two Ubuntu failures into successes or project their source onto the repaired HEAD.

## Qualification and completion

First persist physical implementation and small driver before local O0/O2.
Independent100-digit full n+1 matrix and inventory reconstruction must cover
finite storage, formation, drainage/drying, gross rain+evaporation, runoff,
upward soil donation, interior/bottom exchange and nonzero pond heating/cooling.
Include exact zero-volume E15 preservation, missing-temperature/inventory,
unbalanced water, malformed soil, nonfinite/cold/unanchored refusals, complete
input invariance and same-process valid retry. Reuse unchanged E08/E15/E16 raw
evidence by exact dependency identity; never replay their full periods.

The whole E17 work unit is not complete at component-only tests: actual owned
original-water/meteorology mapping, persistent pond heat/native transaction,
targeted native warm pond trajectory, portable affected-source proof and actual
C/genuineS/M admission remain required. Avoid broad combinations and campaigns.
Retain all new original raw/negative/censor observations once in accepted Git
custody before releasing disposable output. Keep global historical equivalence
and whole crop/snow/phase energy NOT_QUALIFIED. SWTILL1/SWBOTB9 has zero actual
model and negative selections.
