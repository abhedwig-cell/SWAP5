# Experimental local ground closure

`trial_operational_ground_closure(p,ground_base,canopy_base,r,y,ground,canopy,
drain_to_soil_mm,available,input_forcing,information)` composes the actual
shared atmosphere, phase canopy and PW31/E13 ground pool. It never calls a
soil-water or temperature-profile solve. Inputs remain read-only. This is a
component interface; full operational chronology and performance are separate
gates.

Optional `input_forcing` contains whole precipitation before interception,
with explicit rain/snow temperatures, and any separately accounted material
capacity release. `r%rain_mm` must equal its liquid rain. If absent, only the
explicit liquid rain in `r` is supplied. The actual native top-soil donor is
`r%root_donor_c(1)`; no zero-degree soil donor is inferred from default forcing.

Each scalar probe calls the actual canopy closure with captured precipitation
`cover*rain/snow`. Only its current native liquid/ice/snow-origin throughfall
enters the ground pool. Current finite vapor supply is reconciled with that
same canopy receipt. No old throughfall or fixed uptake multiplier is reused.
The continuous coordinate represents negative ice temperature, then the
zero-degree ice fraction, then positive liquid temperature. Safeguarded local
secant hints and a sign bracket change numerical coordinates only. Every
returned result must retain its actual native energy/mass certificate.

The ground pool excludes the original native pond. Its local pond capacity is
zero: native pool `runoff` here means **internal drainage to the native top**,
not exterior runoff. `drain_to_soil_mm` is the sum of pool infiltration and this
internal drainage. HeadCalc remains owner of native pond and exterior runoff.
An empty warm rain-throughflow uses the actual zero-end phase certificate.
Incoming snow/ice is never discarded because the previous pool was empty.

`information%bare_soil`, `soil_vapor_mm` and `pool_vapor_mm` distinguish the
water source. The shared result's original `soil_mm` is ground-surface vapor;
under a pack it must not be interpreted as native soil extraction. The dispatcher
must map each component to its actual water owner, including signed deposition.
`accepted_forcing` is the actual phase-box receipt, not whole precipitation.

A pack has zero soil vapor, but its accepted drainage still rewets the soil.
The helper therefore calls the same native Boesten owner with zero soil demand
and actual drainage, always from the immutable old empirical carry. The caller
publishes that candidate only after accepted water/energy feedback. Failed
overall closure clears `y%produced`; a produced inner atmospheric probe cannot
be exported as a produced coupled interval.

Bare soil closes nonadvective energy minus native conductive G and surface
vapor enthalpy, with the explicit soil-liquid sensible source. Finite stock
closes `(Rn-H-G)*seconds-Q_required`; native PW31/E13 supplies the required
phase/material heat. The local residual limit is `PE_ENERGY_LIMIT=1e-5 J/m2`;
the shared atmospheric residual and phase ledgers keep their existing guards.
This does not add advection, soil ice or fusion storage to the retained native
soil-temperature equation, and does not qualify whole SWAP caloric conservation.

Initial actual tests use real shared/PW31 objects, five synthetic interface
cases and immutable retries: dry warm soil, rain throughflow, cold snow stock,
snow arriving on an empty warm surface, and pack melt rewetting a dry Boesten
carry. An unclosable energy input must refuse without a produced result.
They establish this bounded seam,
not full field qualification. Source/objects/compiler/cost receipts accompany
the driver. Nested atmospheric probes remain an explicitly measured performance
limitation; a green component gate is not proof of regional runtime.

Affected invariants: 3, 5, 7, 13, 14, 15, 21, 23, 26. The source preserves
native physical owners and immutable trials. Production integration and full
8479-cell execution remain pending their actual gates.
