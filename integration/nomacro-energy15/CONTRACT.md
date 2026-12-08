# Energy15 explicit bare-soil surface and soil energy coupling

Baseline 1b78bb7c3b65dd79a2c6ce3259ecc1a34ddb830a. Proposed physical
extension; not canonically admitted, not historical scientific equivalence.
Architecture invariants 1, 2, 3, 5, 7, 9, 13, 21, 23 and 25 apply.

The original SWAP4.3.1 archive SWAP.ZIP has SHA256
1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151.
MOD_meteo.f90::penmon uses local net radiation, aerodynamic resistance and
an estimated soil heat flux to calculate potential evaporation. boundtop.f90
subsequently limits actual evaporation by hydraulic availability and nets water
at the soil face. These local Penman quantities are not an accepted actual
surface-energy boundary supplied to B1. Original B1 conduction is unchanged.
This missing coupling is a new physical option, not proof of a B1 equation bug.

Add an explicit massless bare-soil skin. Supply step-integrated net radiation,
air sensible contact, air temperature, skin-to-soil conductive contact, actual
rain, rain donor temperature, actual evaporation and runoff. No meteorological
quantity, field parameter, accepted water flux or missing energy is inferred
from an energy residual. Potential evaporation must not replace actual water
loss. No canopy, snow, ice, pond storage or condensation is admitted here.
All forcing and domain availability are explicit. Units: cm, Celsius, J/cm2
and step-integrated contact J/cm2/K; water heat capacity 4.18 J/cm3/K,
vapor 1.819 J/cm3/K and vapor reference enthalpy 2501 J/cm3. These caloric
values follow the existing E13 declared liquid/vapor convention derived from
original lambda(T)=2.501-0.002361*T MJ/kg, not field measurements.

Let Fd=max(F,0), Fu=max(-F,0), positive soil water face F directed down,
rain R, evaporation E, runoff O, soil contact K, air contact H, net radiation Q.
Water closure is R+Fu-Fd-E-O=0; reject a missing surface storage term.
With liquid enthalpy cl*T and vapor enthalpy L0+cv*T, the skin equation is

    A*Ts = Q + H*Ta + cl*R*Train - L0*E + B*T1
    A = H + K + cl*(Fd+O) + cv*E
    B = K + cl*Fu

Eliminate the skin exactly as Ts=a+b*T1. Extend the existing E08 kernel with
an optional affine top thermal donor/contact, using the same single tridiagonal
solve. No second heat solver, iteration, thermostat reaction or energy correction.
The effective top removal B-(K+cl*Fd)*b must be nonnegative and finite.
Absent the optional argument, the existing E08 path remains literally unchanged.
The original E08 mass, donor, local/column residual and nonnegative-liquid
temperature requirements remain binding. The bare skin must also remain >=0C.

Publish only when both soil and independently recomputed skin and combined
energy residuals meet the existing 1e-9 J/cm2 limit. Combined external energy
includes radiation, air sensible exchange, gross rain/vapor/runoff enthalpy,
all lower soil and interior sources; the soil/skin internal exchanges cancel.
Compute these from actual returned temperatures and actual water amounts,
with extended precision, never by assigning a closing residual to a flux.
Inputs are read-only; a refused trial returns no accepted physical state.

Qualification: a small real production driver, independent high-precision
matrix solution and mass/energy inventory, local O0/O2 first, then necessary
portable/source/admission gates. Include incoming rain, upward evaporation,
gross simultaneous rain/evaporation, runoff, no-air-contact and mixed interior
water/heat sources, refusal and same-process retry. Compare the absent-option
E08 path against exact admitted source; reuse other unchanged proof by identity.
No old full model periods. SWTILL1/SWBOTB9 has zero actual model or negative
selections. B1, practical RELEASE06 and all historical/phase claims stay separate.

## Evidence custody and execution lifecycle

Numerical qualification requires the actual source check, production driver,
independent physical assertions and original artifact upload to have succeeded,
and the original ZIP to pass independent source/binary/matrix/inventory reading.
Workflow lifecycle status is a separate technical judgment. A terminal cancelled
job is retained as cancelled, even when all those owning steps completed and its
complete original artifact independently qualifies the bounded physics. Missing,
partial or failed physical evidence fails closed. No unrelated green workflow
substitutes for missing science. Avoid repeating unchanged model observations
solely to replace an administrative lifecycle status with a green label.

Run47951307239 had three successful jobs and Windows O2 job147089803631
cancelled around the five-minute job limit after compiler installation consumed
most of that interval. Every recorded step, including the actual scientific
driver and original artifact upload, completed successfully. Artifact16118292956
was independently read. Preserve this complete observation and cancelled role;
do not describe that workflow as terminal success or erase the execution censor.
