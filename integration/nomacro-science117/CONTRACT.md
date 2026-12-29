# Finite dry-tissue sensible energy owner117

Baseline is canonical6ec8a9091fb4a0b718ecce0881df985f10fc7eb9.
Scientific116 controller authority remainsaf9e26c471764050dc2dfdb4200c1d96ba327de4;
its explicit summary erratum gives2782 thermal prefixes. Earlier sealed source,
physical calculations, negative/censor roles and original artifacts stay literal.

This work supplies an actual missing thermal stock: sensible heat of a finite
amount of dry canopy tissue. It is an explicit opt-in physical component, with
mandatory independently identified caloric input whenever dry material is present.
No dry-tissue heat capacity, initial temperature or historical field parameter is
inferred from LAI, RFCP, water content or an existing massless-leaf solution.
Existing default B1, finite-water24 and all290 default compile inputs are preserved.
SWTILL1/SWBOTB9 remains excluded, including negative physical selections.

The declared control volume has one perfectly mixed final canopy temperature,
existing root-water enthalpy, finite intercepted liquid-water sensible heat,
and one declared dry material with constant specified heat capacity and a common
Celsius enthalpy reference. Initial intercepted water and dry tissue may have
different known temperatures. Ports are integrated over an arbitrary interval:
radiation and sensible atmosphere exchange, root water, interception rain/vapor,
specified dry material inflow with known donor temperature, and dry material
outflow at the final mixed temperature. Material mass and water mass each close.

The first-law equation is solved for the actual rounded binary64 final temperature:
delta(soil-external root water plus canopy stocks) is accounted through the
explicit ports. For the canopy itself,

    delta(U_water + U_dry) = radiation + atmosphere + root_water + rain
                           - transpiration - interception_vapor
                           + dry_in_enthalpy - dry_out_enthalpy.

The component must support an isolated positive heat-capacity body, transient
heating/cooling, initial water/tissue mixing, material inflow and complete or
partial export. Positive material storage can anchor a trial even when the old
massless-leaf equation is unanchored. New material heat is never disguised as
atmospheric contact or a residual-closing source. No energy or stock clipping is
allowed. Existing absolute1e-9 J/cm2 energy acceptance remains unchanged.

Zero dry stocks and ports call the unchanged finite-water24 component, preserving
its exact outputs/refusals. Existing qualified unchanged components are inherited;
only the new component, changed composition, limiting interface and discriminating
controls are selected. Required tests include an independent Decimal first-law
reader, thermal-inertia analytic solutions, signed radiation, rounded-ledger
acceptance, foreign/missing caloric identity, mass/ownership refusals and a control
that removes the material stock from the independently reconstructed energy book.

Requests are read-only and trials publish candidates only; no global or SAVE
physical state is introduced. Application-native publication, full crop reaction
energy, stem/root temperature fields, original frozen-material phase energy and
general historical equivalence require their own applicable integration contracts.
These are not qualified by the standalone component. Manufactured caloric cases
are explicitly verification data, never original field or calibration evidence.
No general release or global energy promotion follows from this work.

For specified integrated atmosphere contact H*dt the finite-temperature equation
is the backward-Euler first-law step. A separate affected caller must verify
transient relaxation, exact per-step rounded roots and energy prefixes on16/32/64
subintervals against the independent discrete formula and continuous exponential
limit. Unchanged finite-water19/24 objects and the already built117 physical
object are reused; only the additional neutral caller is compiled.
