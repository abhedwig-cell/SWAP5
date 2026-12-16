# E22 — instantaneous wet-canopy energy contract

Status: component and original Braden-project/native controls pass Windows
and Ubuntu O0/O2 with original artifacts independently read. Canonical
admission is pending; historical scientific equivalence is NOT_QUALIFIED. E21 remains the closed admitted
dry original-project authority at metadata commit
8bbe16b51e120527b56809f884e9ebe76083215b.

## Explicit physical domain

This separate opt-in model couples warm sensible soil storage, an under-canopy
massless soil skin, and a warm massless leaf carrying the original instantaneous
Braden/Gash interception laws (SWINTER1/2). Original simple crop, daily Penman
SWETR0/SWDIVIDE1/SWMETDETAIL0, daily rainfall SWRAIN0, zero pond, no frost/snow,
and nonnegative original root withdrawals are required. The actual original
crop owner, gross/net/interception rates, qrot vector and independent qrosum
scalar are observed. A wet canopy is never declared dry. Rutter3 finite canopy
water storage, tissue/chemical energy, full snow energy and hydraulic
redistribution are outside this model. SWTILL1/SWBOTB9 is excluded, including
from controls. Whole historical SWAP scientific equivalence remains
NOT_QUALIFIED; complete private water/crop rollback is not claimed.

The original source ZIP and default original provider are literal. The separate
E22 executable replaces only its original meteo object through a reversible
two-predicate correction in ProcessMeteoDT. For instantaneous laws, a strictly
positive intercepted flux is deducted even below original small=1e-6. All
routing equations and all other interception-law threshold predicates remain
literal. The original failing controls remain negative evidence.

## Units, owners and reference

One trial uses cm liquid water per cm², days, °C and J/cm². Water sensible
enthalpy is 4.18 T J/cm³, vapor export is 2501 + 1.819 T J/cm³ liquid
equivalent, at the same explicit 0°C reference. The caloric interval is an
explicit input, not a fitted field coefficient. Original soil sensible storage
uses the admitted linear solid/water/gas mixture and the actual before/after
water contents. Atmospheric net radiation is converted by dt/10000;
conductance by dt*86400/10000. Already cover-weighted atmospheric conductances
are not weighted again.

Let Xi be original qrot(i)*dt, E be original qrosum*dt, Iin actual intercepted
liquid, Iv actual intercepted evaporation, Train the explicit bulk-rain donor,
Ti the **final actual** soil candidate, Tl leaf temperature, Ta air temperature,
Ql leaf net radiation and Hl leaf-air conductance. Instantaneous interception
has no persistent water/heat state: Iin=Iv=actual aintcdt*dt. This equality is
owned by the original instantaneous law, never inferred as a balancing energy
remainder. Gross rain plus gross irrigation must independently equal net rain
plus net irrigation plus interception.

The massless leaf equation is

    0 = Ql + Hl*(Ta-Tl) + 4.18*sum(Xi*Ti)
        + 4.18*Iin*Train - (E+Iv)*(2501+1.819*Tl).

Its denominator is Hl+1.819*(E+Iv); inputs require an available positive
denominator, caloric-range membership and independently sum(Xi)=E. The result
is rounded to its actual binary64 temperature before a fresh real128 ledger
is checked. Root energy transfers from soil into leaf **once**; initial soil
temperatures are not substituted for final donors.

For soil+skin+leaf, let ΔU be actual complete soil inventory change, Fext all
external soil sources/sinks **excluding root withdrawal**, Qs/Ql radiation,
Hs/Hl air conductances, Ts skin temperature, R actual net soil liquid input,
Es actual soil evaporation, O runoff. The independent whole-system residual is

    ΔU - Fext - Qs - Ql - Hs*(Ta-Ts) - Hl*(Ta-Tl)
       - 4.18*R*Train - 4.18*Iin*Train
       + Es*(2501+1.819*Ts) + (E+Iv)*(2501+1.819*Tl)
       + 4.18*O*Ts.

Internal soil-face heat, soil-skin exchange and root sensible heat cancel as
internal transfers. They must not be added again as external terms. The whole
residual is assembled from original inventories and independent external
fluxes, not by summing reported component residuals. Every cell, the column,
skin, leaf and whole residual must meet the existing fixed 1e-9 J/cm² bound.
Root and interception water checks use both the 1e-10 cm absolute cap and
128*binary64-epsilon times the actual nonnegative operand scale; no unit-sized
floor relaxes a tiny-water control. Independent observers use 100 decimal
digits on the actual binary64 inputs and temperatures.

## Transaction and evidence obligations

One shared numerical body performs one actual soil/skin solve followed by one
leaf trial. No physical candidate is published when any stage refuses. Old
dry public request/result layouts remain literal; actual retained compiled
callers must still produce exact original complete outputs in their own
compiler context. There is no cross-compiler byte-equivalence claim.

The original B1 thermal bridge must separately demonstrate an actual unwrapped
B1 mutation, managed refusal after that call, complete thermal-array/boundary
cursor restoration, unchanged captured original inputs and an exact valid
same-process retry. This is a scoped thermal transaction, not proof for every
private water/crop state. Full original result.end/macro.bin hot/cold bytes and
accepted trace suffixes must match within each host/optimization; the native
model identifier is S5IC2201 with zero added massless-leaf state bytes. A
foreign physical-model checkpoint must be refused.

Unchanged E20/E21 evidence retains its original source, compiler, artifact and
negative/censor roles. Local E22 original routing evidence is at data43048b4a;
corrected routing/leaf checkpoint at17601cbc; actual coupled checkpoint
ata71c5b31. Their original model periods are not replayed. Native E22 tests and
actual C/genuine-S/M source/admission evidence are still required before any
new original-project/canonical qualification. Functional support, bounded
scientific qualification and canonical admission are separate judgments.
