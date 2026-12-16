# SCIENCE104: fixed-origin soil and bare-surface energy inventory

Prospective baseline bdff1dcb05c07c869a5801c271e8ae3a2645151e. This work
continues the energy qualification; it does not promote the general B1 model,
whole SWAP energy or historical scientific equivalence.

A: reuse original ENERGY16 meteorological/native observations by actual Git
archive, original source, HTTP identity and member hashes. Reuse unchanged
SCIENCE102 internal thermal callback rollback and SCIENCE103 active-root books.
Do not run a closed owner at a new HEAD. The original failures and execution
roles remain unchanged. No model or compiler execution is selected for this
read-only inventory batch.

B: independently sum the declared external ports of the soil plus massless
bare skin at every original accepted step, with 100-digit arithmetic. The
soil/skin conductive and liquid enthalpy exchanges are internal and cancel.
The system storage is the actual liquid/gas/solid sensible stock in all soil
cells; the skin has no storage. The caloric datum is 0 C, liquid heat capacity
4.18 J/cm3/K, vapor capacity 1.819 J/cm3/K and vapor enthalpy intercept
2501 J/cm3. These are declared model coefficients, not field calibration.

External energy is net radiation plus air sensible exchange, gross liquid
input enthalpy, minus evaporated-vapor and runoff enthalpy, plus bottom
conductive heat, bottom liquid/gas donor transport and distributed liquid/gas
sources and sinks. The public model's local displacement gas reservoir is an
explicit external port. Never omit it or infer a missing flux from a closing
residual. No solver energy total or reported residual constructs this sum.

At every prefix compare the actual final stock minus the initial stock with
this independent external sum. Also require continuity of clock, thermal and
water states, unchanged volume/material data, local cell/column residuals,
surface mass and energy, independent thermal solution, and own cold suffix.
Limits remain 1e-9 J/cm2 energy, 1e-12 kg/m2 liquid mass and 1e-10 C temperature.
Cold continuation starts its own fixed-origin book; additionally compare its
raw physical suffix and full native payload with the original full run.

C: targeted read controls omit or reverse vapor enthalpy, reverse radiation,
omit gas-reservoir transport, change runoff units when nonzero, corrupt the
initial stock and hide prefix drift. Controls must actually discriminate;
inactive ports are explicitly unselected, never credited as rejected controls.
Read controls inject faults into a local arithmetic copy of observed ports or
the initial stock anchor; original observations and production inputs remain
immutable. The prefix control adds 5e-10 J/cm2 to each step's interpreted
radiation: each local skin residual stays below its limit until the independent
fixed-origin system book rejects the accumulating error. These are reader
interpretation controls, not additional physical model executions.

Source reuse has a bounded meaning: verify unchanged E08, actual original
surface adapter and reference bytes; for E15 verify the exact bare entry and
calculation inverse through the later partitioned-skin wrapper. This does not
qualify a changed public runtime/compiler from old binaries. A later affected
current-public interface check is separately selected if the runtime differs.

The domain is warm, liquid-only, bare soil, massless surface, no canopy, snow,
pond or phase storage. Vapor *export enthalpy at the surface* is included;
internal soil vapor transport is excluded. Crop tissue, phase change, radiation
under canopy, mechanical work, pressure dissipation and kinetic/gravitational
stocks require their own contracts. No full crop/system energy claim follows.
SWTILL=1 with SWBOTB=9 has zero actual selections, including negative models.
No production source change is selected absent a demonstrated defect.

## Separately selected current public composition

After the original read-only four-context books pass, test the current public
Energy16 route with its explicit energy-cell-stock-v1 water acceptance. Reuse
the retained ENERGY16 bare-soil case and forcing without new physical
parameters. The exact original case first fails the strict-policy domain gate
because SWDRA=1; preserve that preflight refusal with zero models/compilers.
Explicitly select SWDRA=0 for a manufactured no-drainage composition; retain
original and changed input hashes. Do not claim unchanged case equivalence.
This differs from the original observations in current public
runtime, stricter water acceptance, compiler context and later optional query
interfaces. The old native binaries do not qualify those changes.

Reuse the protected, validated current local common-profile O2 original
provider. Select one new O0 parent/thermal bundle first, then O2 only after
preflight and O0 results; use the existing public builders. One two-day full
observation plus its own day-1-to-day-2 native cold continuation per context
tests the affected composition, not a broad historical campaign. Independently
apply the full fixed-origin energy/liquid/gas books to all new frames. Preserve
each refusal before considering a correction; never loosen physical limits.
Reused old surface thermal-refusal proof and unchanged SCIENCE102 thermal
callback proof remain separately scoped, not full-private water/crop rollback.
