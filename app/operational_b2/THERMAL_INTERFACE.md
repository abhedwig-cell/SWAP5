# Original operational thermal boundary response

Experimental opt-in integration component; not a new soil heat model. The
original production executable/source tree remains unchanged. `thermal_patch.py`
only writes a separate caller-owned destination and refuses unknown source
hashes. It extracts the native DeVries routine, coefficient preparation and
matrix assembly into single private owners used by both paths.

The original SWAP431 numeric temperature routine uses backward Euler, **not
Crank–Nicolson**. At fixed native water candidate,
`theta_bar = .5*(theta1+theta0)`, native DeVries supplies Cv and conductivity.
The native system is `A*T1 = Cv*T0 + b_boundary`. The top-temperature RHS entry
is `Cv(1)*T0(1) - a(1)*Tinterface`. Thus two RHS applications after one native
Thomas factorization give `T1 = u + v*Tinterface` and the exact discrete
boundary response `G = Kface(1)/disnod(1)*(Tinterface-T1(1))/8.64` W/m2.
The interval contribution is `G*dt_days*86400` J/m2. No old/new flux averaging
is added. A final same-factor RHS solve reconstructs the native profile.

Proposed public API, within original `MOD_SoilTemperature`:

```
type(original_temperature_response_t) ! opaque, caller-local frozen water candidate
prepare_original_temperature_response(dt_days,theta0,theta1,T0,bottom_kind,bottom_T,
                                     top_scale,top_offset,response,status)
query_original_temperature_response(response,Tboundary,G_W_m2,status,alpha,beta)
trial_original_temperature_response(response,Tboundary,T1,G_W_m2,Tinterface,status)
prepare_current_original_temperature_response(dt_days,theta0,theta1,T0,response,status)
commit_original_temperature_response(response,Tboundary,status)
```

`G = alpha*Tboundary + beta`, downward positive. `Tinterface = top_offset +
top_scale*Tboundary`. Bare native temperature boundary uses scale1/offset0.
The current-origin convenience constructor supplies original snow resistance and actual bottom boundary automatically. It uses the SAME extracted original snow-contact body;
its actual snow state and old conductivity must be used. This interface does
not invent a second snow mass, fusion, sublimation or heat owner. Explicit
prescribed native heat-flux/top-condition4 cases require their own caller
policy; the original path remains available.

One response belongs to exactly one unchanged geometry/material/water/T0/dt and
bottom-boundary candidate. Rebuild if any changes. The response owns only its
matrix/factor/RHS and never writes native Tsoil, heat arrays, crop or water.
The convenience commit validates an exact native origin key (time/dt, water, T0, geometry/material, old Cv/K, snow and boundary data) before any global write; stale/NaN trials leave globals unchanged. It sets actual Tsoil, Cv/K, TeTop/TeBot and the bottom-table cursor once. There is no cross-interval cache. Explicit prescribed top-temperature/flux boundaries are refused by this convenience constructor; their original path remains unchanged.

Native limitations retained: Cv depends on mean water; storage is
`Cv_bar*(T1-T0)`, not `Cv1*T1-Cv0*T0`. No native liquid-water sensible advection,
root sensible heat removal, ice heat capacity or fusion enthalpy is added.
Native snow/frost remain explicit original mechanisms. This response therefore
does not establish the prototype PW31/PG62 whole-caloric contract.

The original OFF dispatch/TriDag remains. Meaningful checks use unchanged actual
full1035-day inputs, compare all daily output bytes except the generation timestamp to the immutable Windows
baseline, and wrap the actual full native SoilTemperature body to compare every
profile against its frozen-response reconstruction, including original snow
boundary values. No full-profile finite differences or manufactured column.

## ET transaction seam for the dispatcher owner

At original swap415, before Meteo3, freeze S0=SICACT plus SPEV/SAEV/LDWET.
ProcessMeteoDT currently calls ETpot1308, Rutter1353 and reduceva1378; reduceva
already mutates evaporation carry. TimeControl4 subsequently changes dt for
interception events; TimeControl5 changes dt after failed Headcalc WITHOUT
another Meteo call. The B2 dispatcher must recompute candidate interception and
soil-evaporation carry from the frozen base at every changed dt/current native
water-boundary candidate, without advancing weather/rain/irrigation cursors.
Do not call the old mutating reduction repeatedly on its previous candidate.

Only accepted integral3 updates canopy water/integrals (integral413–414) and
publishes final evaporation carry. Native actual qrot/qrosum and top reva remain
authoritative for energy; root stress depends on candidate Tp, not a fixed
Tactual/Tpotential multiplier. Native Headcalc264 is the implicit root-feedback
seam, with no second Richards solve per local atmospheric residual.

Capacity release is a same-time throughfall/material event; do not retain the
original integral419–422 classification of capacity loss as interception ET
for the new B2 branch. Original B0/B1 OFF behaviour stays unchanged.

## First actual checks

On the original Helsinki forest full1035-day case with snow and frost, O2 OFF,
full-native observer and response-commit runs each preserve the complete native
CSV byte-for-byte except its generated timestamp. The observer checked every
native full temperature profile; maximum profile difference is exactly0 C.
At its last persisted78000-call checkpoint, affine-vs-native flux difference
was8.57e-13 W/m2. Invalid-NaN and stale repeated commit refuse without mutation.
This is a thermal-interface check, not an ET/B2 regional qualification.
