# Persistent surface phase: complete bounded energy contract, V2

This is an explicitly selected manufactured control, not a historical parameter
set or a field validation. The original B1 implementation and the normal default
remain literal to admitted baseline `87ae2ecb690497088b19fc9ff2b67ad4a9599ed4`.
No numerical defect in original B1 has been established by this investigation.
The V2 correction concerns the new persistent-phase owner's repeated mass
representation. Its genuine V1 origin-mass refusal remains preserved at
`048ea9c3af837e8d90c80fdb974caae07a22c895`.

## Physical inventory and boundary

The control volume contains every soil cell and the persistent surface liquid
and ice. Soil stays unfrozen; surface ice stays positive and exports no liquid.
The actual original water solver supplies all accepted water endpoints, fluxes,
distributed exchanges and time-step reductions. It supplies sublimation demand
without clipping. There is no crop tissue, pond, rain, irrigation or runoff in
this particular application. `SWTILL=0`, `SWMACRO=0`, `SWBOTB=6`.
`SWTILL=1` with `SWBOTB=9` is excluded and is never executed as a test.

Soil sensible energy is reconstructed cell by cell from the declared linear
mixture heat capacities, cell thickness, actual water and actual temperature.
Its unit is J/cm². Surface phase energy, in J/m², is

`Uphase = L*4180*T + (M-L)*(-333580 + 2100*T)`.

`M` is the primary real128 total surface-water mass in kg/m²; `L` and `T` are
the actual caloric proposal's liquid mass and temperature. Physical ice is
`M-L`. The combined inventory is `Usoil + Uphase/10000`. Soil-water storage in
cm converts to kg/m² by multiplication by 10. Original `SSNOW` is the rounded
primary total divided by 10; `SLW` is the actual liquid divided by 10.

Exterior energy includes absorbed shortwave, absorbed longwave, emitted
longwave, sensible exchange with air, vapor enthalpy, the lower soil boundary,
and all declared distributed heat, liquid and gas exchanges. Vapor enthalpy is
`Mvapor*(2501000 + 1819*Tvapor)`. Actual liquid and gas transport carry their
declared donor enthalpies. The soil/surface contact is internal: it enters one
stock and leaves the other with the same sign-reversed amount. It is not an
extra exterior source. Unsupported or unavailable donors are refused.

## Conservation and the V2 correction

There is one fixed physical energy origin and one fixed mass origin. Exterior
prefixes accumulate actual interval exchanges; they are never reset at a day
boundary, retry, or restart. Both interval and origin-to-current residuals are
independently reconstructed. Every cell storage change is compared with all
of its face and distributed exchanges.

V1 repeatedly subtracted small sublimation amounts from a large binary64 ice
stock. Its accepted 50-step prefix accumulated enough representation error to
refuse step 51 at the unchanged physical mass gate. V2 stores total mass as a
primary real128 quantity and advances it only by actual mass ports. Before
each unchanged caloric-parent call it freshly rounds `M-L` to that parent's
binary64 ice input. The original caloric proposal and its entire cache retain
their real binary64 meaning; they are independently checked as such.

The difference between that proxy and primary physical mass is explicitly
measured and limited to `64*epsilon64*max(1,M)`. This is a representation check,
not an enlarged physical balance tolerance. No mass or heat residual is used
as a source, and no stock is clamped or repaired to make a residual pass.

The predeclared gates remain: `1e-9 J/cm²` for cell, interval and complete-origin
energy; `1e-12 kg/m²` for combined physical mass; `1e-10 J/m²` for the nonlinear
surface-source root. Independent arithmetic uses 100 decimal digits. Exact
arithmetic reuse is allowed only for a complete identical input and precision.
Every actual parent packet, status and source identity must still be checked.

## Transactions and native restart

The entire phase/soil proposal cache is retained as `S5PC5001`. The primary-mass
owner uses `S5PS5002`, version 2; the outer original-water continuation uses
`S5EW5002`. A V1 owner is not silently interpreted as a V2 stock. All declared
owner components, arrays, phase records, origins and prefixes are covered.

A genuine excessive-heat trial after acceptance must fail because the whole
positive-ice/no-liquid-export domain has no admissible root. The accepted,
pending and public thermal snapshot must remain exact, and an immediate valid
retry without restoration must reproduce the direct trial, including every
physical parent. This is bounded transaction qualification; it does not assert
bytewise restoration of all original private water/crop scratch arrays.

A fresh worker imports the complete real `result.end` and `macro.bin` after
day 1. Day 2 must match the continuous run in every native byte, every accepted
owner/cache word, every cell packet, every phase proposal and every port/prefix
record. Only independent parent diagnostic ordinals may differ. The explicit
daily calendar closure may change only the owner clock word; no temperature,
energy, mass or prefix is changed by that operation.

## Judgments remain separate

Literal functional preservation of the admitted source, bounded scientific
qualification of this manufactured domain, and actual canonical admission are
three separate decisions. Passing this contract does not establish a general
full-SWAP energy claim or historical scientific equivalence. Frozen soil,
crop-tissue energy, field calibration and universal original private rollback
remain outside this qualification. Current results and admission receipts must
state their actual scope and actual source/compiler/native identities.
