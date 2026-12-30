# Experimental saturation and dew diagnostics

This opt-in native research interface does not qualify regional or seasonal ET.
Historical callers retain `saturation_model=0`, `dew_model=0` and
`air_condensate_export=.false.`. Atmospheric condensate export is an explicit opt-in stationary research
closure described below; it requires mode2 and actual native pool calorics. Continuous physical dew (`dew_model=1`) now requires explicit native canopy
phase ownership, caloric mode and allocated `air_phase_parameters` copied from
the actual seasonal pool. Its surface component is implemented below; complete
seasonal integration must also route the returned native condensate material
through PW31. No full-season qualification follows from the component tests.

## Saturation families

`mod_b2_saturation_vapor` is the single native pressure/specific-humidity owner.
Pressure is Pa, temperatures Celsius, q kg/kg moist air. Liquid and ice surface
fluxes, conditional saturated potentials and the final air-node guard use this
selected family. The empirical q guard margin remains the historical 1e-8;
this work neither enlarges it nor clips humidity.

- Mode0 preserves the original liquid Tetens expression and original MK Eq7
  ice expression and arithmetic.
- Mode1 substitutes Murphy & Koop Eq10 liquid and unmodified Eq7 ice. Its
  atmospheric guard retains liquid saturation below0C to isolate the empirical
  fit change. This is a pure-fit audit control, not equilibrium fog physics.
- Mode2 retains Eq10 liquid and uses
  `e_ice(T)=e_MK7(T)*e_MK10(273.15)/e_MK7(273.15)`.
  This fixed reference/entropy normalization aligns the native PW31 melting
  datum0C, giving a factor1.000096712836837. It is a derived model variant,
  not literal unmodified MK7 or parameter fitting. At exactly0C both native
  pressure calls agree bit for bit. The air-node guard assumes equilibrium
  ice below0C, common saturation at0C and liquid above0C. Relative to mode1,
  both this phase policy and ice normalization change.

The primary [Murphy & Koop2005 paper](https://patarnott.com/atms360/pdf_atms360/class2017/VaporPressureIce_SupercooledH20_Murphy.pdf)
gives ice Eq7 and liquid Eq10. Native liquid Eq10 evaluation explicitly
requires123<T_K<332; ice requires110<T_K<=273.16. Invalid model, nonfinite
inputs, pressure below vapor pressure and out-of-domain evaluations are
refused. No hot extrapolation or humidity clipping is applied. All candidate
surface/node saturation evaluations are checked before solving. The saturated
counterfactual temperature bracket is reduced to the valid upper liquid limit.

## Jan9 numerical isolation

The historical negative wet potential policy immediately sets mean wet area1,
whereas its positive limit can retain a much smaller finite-store wet area.
Actual Lemvig grass Jan9 diagnostics show the resulting network jump. One-sided
same-dew-topology finite differences avoid mixing those branches when building
a Newton column; all true residual and final acceptance gates remain unchanged.
The original all-coordinate reference option retains central differences.
One-sided FD alone does not resolve the actual Jan9 case.

`diagnostic_canopy_topology=1/2` on the surface trial is solely a smooth
continuation experiment:1 extends the finite-store ODE across signed wet
potential;2 extends full wet area across positive potential. Converged
counterfactual roots are printed with actual wet-potential sign and residuals.
A diagnostic call always returns produced=false and cannot create an accepted
physical state. An inadmissible-sign continuation root is not a solution of
the historical discontinuous graph. Absence of convergence alone is not proof
that no physical root exists.

The additive native signed interval helper integrates
`S'=R-Ec-(Ew-Ec)*S/C`, with dry-area condensation potential Ec<=0,
wet signed demand Ew and 0<=S<=C. The nonnegative-coefficient branch reuses the
original exact interval owner. The negative branch integrates the exponential
and its capacity-hit time analytically, without stepping past a finite capacity.
It supplies exact mean area and separate evaporation/deposition budgets.
The explicit physical surface route below supplies native phase material
streams; callers must preserve these streams in their PW31 canopy composition.

## Focused executable verification

Run `python tests/b2-native/saturation_run.py OUTPUT --opt O0` and O2,
`python tests/b2-native/canopy_signed_run.py OUTPUT --opt O0` and O2.
The frozen-source receipts retain every source SHA, executable SHA, command,
stdout, compiler traps and return status. Saturation tests check triple-point
pressure, common native0C datum, monotonicity, normalization, exact legacy warm
arithmetic, domains and actual shared-surface vapor/material enthalpy closure.
Signed-store tests check exact exponential, empty-store deposition, native
nonnegative identity, mass and semigroup quadrature across fill/overflow/drying.
These are numerical/component contracts, not observations or full-season proof.

## Additive native phase-export component

`mod_b2_air_condensate_export` is a standalone native component; its existence
does not by itself establish seasonal atmospheric export qualification. The standalone component calls the
actual PW31 phase pool with initially zero mass, incoming vapor C at its actual
donor temperature and supplied nonadvective heat Q. It then exports all actual
native liquid and ice at the resulting equilibrium temperature, sets final
inventories to zero and re-evaluates the native E13 ledger. Warm runoff already
emitted by the pool is counted once. No capacity epsilon, residence time,
heat-capacity floor, ice-as-liquid routing or ground deposition is introduced.

`trial_b2_air_condensate_export(p,C,donorC,Q,out)` returns actual liquid/ice
amounts, temperature, external material enthalpy and the original native
caloric request/ledger. C is kg/m2 (numerically mm), Q J/m2. The helper
`observe_b2_condensate_enthalpy` uses native E13, including the PW31 mixed
phase enthalpy at0C. Negative C and nonzero Q with zero C are refused.
Its warm/cold/mixed focused tests independently check exported mass and
`C*h_v(donor)+Q=C_liquid*h_liquid(T)+C_ice*h_ice(T)`, with no end stock.
Run `python tests/b2-native/condensate_run.py OUTPUT --opt O0` and O2.

The opt-in stationary air-node coupling independently satisfies
`sum(E_land)-E_reference-C=0` and
`sum(H_land)+sum(E_land*h_v(donor))-H_reference-E_reference*h_v(donor)-C*h_c(T)=0`,
plus saturation complementarity. Land-source ET, reference vapor and exported
condensate are distinct boundaries. Surface phase-conversion LE must not be
relabeled as observed atmospheric latent heat. This stationary export
interpretation is a research assumption, not validated fog deposition.

## Continuous dry-leaf condensation (`dew_model=1`)

The native storage owner retains its continuous exact mean wet fraction f.
Wet signed vapor is f*Ew; separate dry-area condensation is
`Ec=(1-f)*min(0,rho*(qs(Tdry)-qnode)/rb)` without stomatal resistance.
Native nonnegative root transpiration remains independent. Water closure uses
`f*Ew+Eroot+Ec+Esoil=Ereference`. Negative wet demand no longer changes
thermal area discontinuously to1. The source contracts explicitly require a
canopy phase owner; no empty-store film or minimum mass is introduced.

Dry-leaf energy closes as
`(1-f)*(Rd-Hd)+Hroot-Vroot-Ec*h_v(Tnode)+Ec*h_c(Tdry)=0`.
The actual dry condensate liquid/ice material, at actual Tdry, transfers into
the common canopy pool with enthalpy `-Ec*h_c(Tdry)`. It is not added as vapor
again. The node sees the incoming signed vapor at its actual node donor
enthalpy; root vapor uses actual dry-leaf donor temperature. Component latent
heat diagnostics include this actual phase conversion without changing the
external material-enthalpy graph.

Two numerical active branches retain a fixed coordinate meaning throughout
each Newton/Jacobian/line-search solve: the noncondensing branch uses Tdry;
the condensing branch uses h_c/4180 as a specific material-property coordinate.
The latter calls actual native PW31 unit-mass equilibrium inversion, including
its mixed liquid/ice interval at exactly0C. The unit mass defines a material
coordinate, not a physical leaf stock or heat capacity. All radiation, sensible
heat, vapor laws and reported temperatures use decoded actual Tdry. Native
phase fractions select one-sided FD columns at exact phase kinks. A result is
produced only when its actual dry-vapor sign agrees with its active branch and
all original raw residual/domain gates pass. Bounds operate on actual physical
temperatures; the ice enthalpy coordinate itself can be below-80.

Result fields expose unweighted `dry_potential_vapor_mm`, nonnegative
`dry_condensation_mm`, actual `dry_condensate_liquid_mm`,
`dry_condensate_ice_mm` and `dry_condensate_specific_j_kg`.
`solver_last_x(2)` is a numerical enthalpy coordinate only for the condensing
branch; `temperature(2)` always remains actual Celsius. Trace output labels
this distinction. The native signed interval also exposes `wet_vapor_mm` and
`dry_condensation_mm` separately for the phase-canopy caller.

`dew_surface_run.py` tests the actual shared graph for cold ice, native mixed0C,
warm liquid and no-condensation branches, independent dry-material/node
enthalpy and water closure, repeated trials, required caloric properties and
continuous temperature/area across a vanishing dry-condensation onset. These
focused component tests do not establish seasonal closure without its phase
composition, nor observation agreement.

## Stationary air saturation/export graph (`air_condensate_export=true`)

This explicit physical variant requires saturation_model2, caloric mode and
allocated actual native `air_phase_parameters`. Its zero-condensate clear-air
branch retains the original equations/arithmetic and original humidity gate.
Only after that branch refuses is an active condensate branch solved. Signed
land vapor streams retain each actual donor enthalpy, including incoming
reference vapor at reference temperature. The equations are

```
C = sum(E_land) - E_reference
q_node = qs(T_node, native_equilibrium_phase)
sum(H_land) + sum(E_land*h_v(donor))
  - H_reference - E_reference*h_v(donor) - C*h_c(T_node) = 0
C > 0 on the active export branch
```

The active graph eliminates q as an independent degree of freedom by evaluating
it at the selected saturation law for every candidate/FD point. The associated
identity row/column fixes the redundant numerical increment; the air coordinate
FD includes the full saturation dependence. Tnode is decoded from native PW31
specific condensate enthalpy/4180, including its genuine0C mixed-phase interval.
All atmospheric transfer, radiation, sensible/vapor donors and output
`temperature(4)` use actual decoded Celsius. `solver_last_x(4)` is this material
coordinate on the active branch and is explicitly labeled in trace output.
Native phase signatures select one-sided FD columns at exact phase kinks.

No numerical candidate is a physical result. A converged active root requires
positive C, unchanged raw residual gates and actual native PW31/E13 export
materialization. Native exported liquid/ice and enthalpy replace provisional
material diagnostics and the physical residual is checked again. Condensate
latent heat is already implicit in the moist-enthalpy equation; no extra latent
term is added. There is no posthoc humidity clip, relaxation of the existing
clear-air humidity gate, deposition velocity, ground/canopy fog capture,
retained fog mass, minimum water mass or artificial heat capacity.

The physical hypothesis is instantaneous local phase equilibration with
immediate condensate transport outside the land column. It differs from
parcel saturation adjustment: a zero-air-volume stationary node requires this
explicit exported mass and material enthalpy. The
[Taylor2024 primary treatment](https://www.yorku.ca/pat/AdjustJan2024.pdf)
provides thermodynamic context for mass/thermal saturation adjustment, not
validation of this stationary export/transport hypothesis. Future fog
microphysical/transport observations must assess that hypothesis; current
component conservation is not observational validation.

Outputs keep distinct boundaries:

- `reference_vapor_mm`: signed Ea*dt; `vapor_air_w_m2` remains vapor enthalpy ONLY.
- `condensate_air_mm`: exported C*dt; actual `condensate_air_liquid_mm` and
  `condensate_air_ice_mm` partition it.
- `condensate_air_w_m2`: actual native exported material enthalpy/dt;
  `condensate_air_specific_j_kg` is its actual mixture enthalpy.
- Land-source ET remains wet evaporation + root transpiration + soil vapor
  minus actual wet/dry dew. Its signed loss equals reference vapor + exported
  condensate, rather than reference vapor alone. Land component LE remains
  land phase conversion, not an observed reference latent flux.

The native whole-column exterior is H_reference + vapor_air + condensate_air;
condensate must be subtracted once in the global caloric ledger. No condensate
is injected into a land pool. `fog_surface_run.py` verifies warm/cold/genuine
mixed0C active graph, exact zero-C old-branch physical output, independent
node and whole ground/air exterior mass/enthalpy, actual native ground PW31
materialization and absence of an atmospheric stock. The ground test uses a
prescribed boundary with its actual native phase demand and explicitly measured
remaining substrate heat; it does not duplicate a soil heat equation or claim
Richards/PG62 regional qualification. Source/forcing replay remains required.

## Local phase-conversion LE observer correction

Dry-leaf LE uses `Ec*(h_v(Tdry)-h_c(Tdry))`, matching the local-temperature
wet/soil phase-conversion definition. Actual incoming vapor in the physical
energy equations continues to use `h_v(Tnode)`. The difference is vapor
sensible cooling, already present in the material-enthalpy graph, rather than
additional latent heat. This changes only dry and total LE diagnostics, not
water, state, temperatures, native phase quantities or physical residuals.

`dew_le_control_run.py` compares the original donor-inclusive observer definition from
Git afb575430aa with the local-temperature observer. Both executable variants
use the SAME current physical source; only those two observer expressions are
reversed for the diagnostic control. All other production source bytes and the
focused fixture are shared. Its native
IEEE64 payload covers solved temperatures/q, raw residuals, radiation/H/G,
water/stock/Boesten/root results, vapor/rain/root-liquid/material enthalpy,
actual condensate phases/export/native caloric inventory and transfer results.
Six cold/mixed/warm/no-condensation/combined/fullwet cases are word-identical
in every recorded physical field. Only total/dry LE changes by
`Ec*1819*(Tdry-Tnode)`; wet/soil LE remains exact. Both O0/O2 controls pass.
The original frozen actual cc771cbe results retain their original observer;
they are not silently relabeled or corrected in Python.

The signed-store capacity constraint is inactive when its analytic end store is
strictly below capacity: a constant autonomous linear ODE is monotone and cannot
have overflowed earlier then ended underfilled. The new signed helper therefore
returns overflow exactly0 in that branch. It does not reinterpret subtraction
roundoff as exported ice/liquid material. This is an exact active constraint,
not a water-mass floor; the historical helper remains unchanged. A native
counterexample returning8.67e-19mm false overflow is retained as a focused
negative control and passes the corrected executable regression at O0/O2.

## Read-only saturated-node reduction diagnosis

`trace_b2_saturated_air_reduction` diagnoses failed prescribed-phase
requests. The actual Jan20 replay established native certified roots beyond a
Newton merit barrier, so the same bounded reduction is now also a numerical
safeguard for this reduced physical system. Ground and wet canopy
are prescribed (or canopy is structurally bare); at fixed native air specific
enthalpy it solves the original native dry-energy row, then inspects native
node R4, actual dry-vapor sign, C sign and actual atmospheric transfer. No
surrogate resistance, uptake or heat equation is evaluated. A bounded material
coordinate grid covers the declared phase domain, near-reference temperatures
and genuine0C liquid/ice fractions. Bracketed scalar candidates are admitted
only by the original full native trial and actual PW31/E13 certificate. Trace
results never commit water/thermal/crop state. Root factors are recomputed by
the same native law rather than sharing a mutable caller cache.

This diagnostic distinguishes a Newton merit barrier from a missing admissible
physical root. A sign change or convergence of a counterfactual branch alone
is not an acceptance certificate. Known warm/cold/mixed focused roots are
recovered and certified at O0/O2; the actual blocked Helsinki Jan20 request also has a certified native root
for every attempted interval. The original diagnostic trajectory remains
INCOMPLETE; only a new production replay can establish an advanced trajectory.

The production safeguard runs after unsuccessful Newton/frozen-transfer
conditioning for active-fog requests with prescribed ground and wet-canopy
phase temperatures (or structurally bare canopy). It uses the unchanged
native dry/node energy callbacks and bounded material-coordinate search, then
calls the original complete native trial with recursive safeguard disabled.
Only full residual, active-sign, saturation and PW31/E13 gates can produce a
result. `solver_attempt=4` identifies this numerical path; disabling
`reduced_search_enabled` retains the explicit same-law negative control.
No physical equation, tolerance or parameter changes. Decoded phase
coordinates respect the existing physical temperature search bounds.

The focused `reduced_surface_run.py` fixture retains actual Jan20 atmospheric
boundary values and isolates an inactive native root cell. It is not a
reconstruction of the actual52-cell soil state. O0/O2 demonstrate the native
merit-barrier control refusal and certified reduced solution with unchanged
exterior mass/enthalpy, repeated-trial purity and actual transfer diagnostics.
All curve/bracket/certificate records carry explicit field names and units;
raw dry potential is distinct from airborne condensate and its material energy.
Actual native source replay, not this isolated fixture, establishes trajectory
progress. Outside-HF flags remain explicit even when mathematical gates pass.

## Clear-air numerical admission safeguards

Actual original Bratislava grass Jan9 and absent-canopy maize Jan18 requests
have certified roots of the clear-air graph even when the ordinary Newton route
fails and the saturated-air candidate has negative condensate. A bounded native
reduction first closes dry-leaf energy and vapor mass at fixed decoded node
temperature, then brackets the actual node-energy residual. The final candidate
is evaluated by the original full native trial and all original domain, dry
phase, saturation, condensate-sign and raw residual gates. This is a numerical
root-search path; it adds no fog capture, humidity clip, mass floor or physical
parameter. A missing bracket does not establish rootlessness.

The safeguard applies only to explicit closed-air branches with prescribed
ground and canopy temperatures (or exactly absent canopy), after ordinary
numerical failure. The original reduced-search-disabled route remains available.
A raw-small clear candidate that still fails the original saturation guard must
also enter numerical safeguards before switching to the fog regime. The actual
Lemvig bare Jan11 boundary demonstrates this case: the competing saturated
candidate has negative condensate; a native frozen-Jacobian retry certifies a
clear C=0 root under all existing gates. Condensate is never clamped to zero.
Focused O0/O2 controls preserve the original refusal with safeguards disabled and
admit the unchanged native graph with safeguards enabled; see
[clear-air regime receipts](b2-native-evidence/clear-air-regime-routing.json).

These very strongly stable solutions can lie outside empirical transfer ranges.
A converged, conservative mathematical root is not observational validation or
physical qualification of the extreme transport regime. Actual complete coupled
trajectories and independent whole-budget audits remain separate requirements.

### Numerical interpolation and bisection reference

`request%reduced_bisection_reference=.true.` preserves the original midpoint
arithmetic, iteration limits and stopping criteria for all three reduced rows.
The alternative uses Illinois weighted secant interpolation: repeated retention
of an endpoint halves its interpolation weight, while the actual residual and
true sign bracket remain unchanged. Invalid, out-of-bracket or rounded endpoint
interpolation falls back to the original midpoint. The residual tolerances,
domain refusals, final native trial and physical sign gates are unchanged. This
is the numerical method described by [Dowell and Jarratt1971](https://www.math.ubc.ca/~loew/mech2/Dowell%2BJarratt.pdf),
not a transport parameter fit or an additional physical law.

The focused actual Bratislava atmospheric boundary comparison has the same
clear/dry-condensing phase branch and passes every original gate in O0 and O2.
The successful reduced branch uses43197 native probes with bisection and1079
with interpolation. Measured O2 CPU is15.6875 versus0.84375s. Results are not
word-identical: maximum temperature difference1.91e-8C, node-q difference1.54e-12
kg/kg, maximum vapor enthalpy flux difference9.50e-10W/m2 and dry-condensate
amount difference1.39e-12mm. See [native comparison receipts](b2-native-evidence/clear-air-interpolation.json).
Full original profile/crop same-executable controls and campaign timing remain
separate evidence; this focused result alone does not establish population cost.

### Previous successful outer-trial numerical seed

`trial_b2_shared_surface_from_previous(r,previous_success,y)` is an additive owner
wrapper. It uses only a previously PRODUCED result to pack a numerical guess:
ordinary physical temperatures for inactive-condensation coordinates, native
`hc/4180` for active dry-condensate and fog coordinates, and1000*qnode for the
humidity coordinate. The native specific condensed-material enthalpy preserves
mixed0C phase fractions; temperature alone never chooses the mixed fraction.
Current prescribed wet/ground temperatures are projected exactly. Every trial
reevaluates the current root law, fluxes, water quadrature and material calorics.
No previous stock, root sink, resistance or accepted state is copied into r.

If packing is unavailable/nonfinite or the seeded branch fails any original
sign/domain/solver/residual certificate, the wrapper runs the original complete
unseeded branch enumeration. The output-only previous_seed_attempted,
previous_seed_accepted and previous_seed_fallback_reason fields identify this
numerical path. The default existing API is unchanged. The caller must keep the
hint local to one interval, start its first outer trial unseeded, and reset on a
new interval/retry; no global or cross-interval cache exists here.

Focused O0/O2 tests cover cold, mixed and warm dry condensation, no-condensation,
legacy warm coordinates, cold/warm/mixed fog, changed prescribed temperature,
new actual root demand, wrong dry/fog branch fallback, nonfinite/unproduced
previous hints and an invalid current request. Original raw and independent node
material-enthalpy gates remain mandatory. Reusing the same current dry trial
preserves temperatures exactly in these fixtures. See [native seed receipts](b2-native-evidence/previous-surface-seed.json).
Actual same-source timing/branch/trajectory comparisons are required before a
caller selects this numerical route by default; this contract does not claim
seasonal speed or population equivalence.
