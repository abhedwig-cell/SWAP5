# Experimental saturation and dew diagnostics

This opt-in native research interface does not qualify regional or seasonal ET.
Historical callers retain `saturation_model=0`, `dew_model=0` and
`air_condensate_export=.false.`. No atmospheric condensate owner is implemented
in this stage: export=true is explicitly refused. Continuous physical dew
composition (`dew_model=1`) is also explicitly refused pending phase-owner
material and enthalpy integration. It is not silently mapped to historical dew.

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
It is not yet a physical surface dew route: dry-leaf condensation phase and
material enthalpy must be routed through native PW31 before activation.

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
DOES NOT activate atmospheric export in the shared graph. The surface still
refuses air_condensate_export=true in this stage. The component calls the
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

A future stationary air-node coupling must independently satisfy
`sum(E_land)-E_reference-C=0` and
`sum(H_land)+sum(E_land*h_v(donor))-H_reference-E_reference*h_v(donor)-C*h_c(T)=0`,
plus saturation complementarity. Land-source ET, reference vapor and exported
condensate are distinct boundaries. Surface phase-conversion LE must not be
relabeled as observed atmospheric latent heat. This stationary export
interpretation is a research assumption, not validated fog deposition.
