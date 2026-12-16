# Original native hydraulic evaporation envelope

`capacity_patch.generate(original_boundtop,destination)` mechanically extracts
the exact original Darcy-capacity block into one private owner in `MOD_top`.
Original `BoundTop(2)` calls that same owner. No copied conductivity law or
new water solver is introduced. The adapter refuses unrelated source hashes.

Public additive API:

```fortran
call observe_original_evaporation_capacity(capacity_cm_day,status)
```

The observer reads the current native top head, conductivity, frost reduction,
geometry, hydraulic averaging option and native dry atmospheric boundary. It
does not call HeadCalc or alter a water/flux state. It refuses before native
`BoundTop(1)` initialization or on invalid output. The nonnegative envelope is
the same `max(0,Emax)` already used by the original boundary; signed dew is
separate. Convert to an interval amount with `capacity_cm_day*10*dt_days`.

This capacity is independent of preceding actual/potential ET. Using preceding
`REVA` as the maximum would incorrectly retain an energy-limited demand as a
hydraulic limit. Native actual REVA remains an independent accepted-flux check.
For a fresh water candidate, query only when native `h(1)` and `k(1)` describe
that same candidate. This is an evaporation envelope, not a pond-energy owner.

The original atmospheric head and averaging law are retained exactly. Large
wet-profile envelope values are native values, not a claim that such evaporation
is energetically or physically realized. Atmosphere, empirical reduction and
the accepted water solve retain their separate constraints. No new Darcian
quadrature, discretization or physical clipping is introduced.

Actual component gate: new BoundTop/observer built O0/O2, other 215 original
objects remain immutable O2. Both the original Catalunya forest and original
snow/frost Helsinki forest finish all 1035 days with every physical CSV byte
identical except the generation timestamp. More than 190000/511000 native
boundary observations check unchanged profiles/flags/fluxes, actual evaporation
below the envelope, and exact capacity independence from a zeroed demand.
Native outputs remain in their unique unregistered evidence root.

This establishes the bounded native observer and OFF preservation. It does not
qualify a full B2 run or independent soil/field accuracy. Affected invariants:
3, 7, 13, 14, 15, 21, 22, 23, 26.
