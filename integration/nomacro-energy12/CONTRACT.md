# Energy12 first-node thermal constraint with explicit reaction energy

Status: proposed implementation contract, not qualified or admitted.
Baseline: 55c8d2d69b9ef5653bb7c123f429410b9b2bf350.

The E08 fixed-soil liquid/dry-gas sensible control volume remains the caloric
authority. Phase/vapor/latent, snow, mechanical and active macro energy remain
outside this extension. Whole historical/global energy is not qualified.
SWTILL=1 with SWBOTB=9 has zero model or negative selections.

The frozen original temperature unit
`reference/swap-4.3.1/b1_11_frost_source/SWAP/temperature.f90`
(SHA256 92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338)
defines top4 by replacing its first row with

    T_new(1) = TeTop - disnod(1)/heacon(1) * QTtop.

Original surface temperature and GC-adjusted flux are looked up at t1900;
QTtop is converted once by8.64. This is a discrete nodal constraint. It does
not independently enforce the original first-cell energy equation. A finite
control volume including that node needs an explicitly reported thermostat
reaction. The original flux supplied to the constraint is not also counted as
the whole-profile conductive energy inflow. These roles must stay distinct.

The [soil-temperature manual](https://tmp.swap.alterra.nl/manual/09_soil_temperature.html)
provides the conduction formulation and ordinary temperature boundary context;
the frozen code above supplies the exact top4 operation. No contradiction with
an independently established intended B1 formulation has been demonstrated.
ADR-0005 therefore leaves B1 unchanged. This extension must not be described as
a B1 bug fix or measured full surface-energy balance.

## Explicit production interface addition

Extend the existing `trial_soil_energy08(request,result)` with an optional,
named third input `top_node_temperature_c`. Existing two-argument calls keep
their exact assembly, equations, validation, ledger and refusal behavior.
The request type and packet schema remain unchanged. The new result records
whether the constraint was used and its inferred top reaction in J/cm2.
This changes the source interface explicitly; dependent binaries must rebuild.

The new mode requires n>=2, a finite nonnegative target, top heat_into=0 and
top contact=0. Existing material, donor, phase-volume and domain checks still
apply. It replaces only the first assembled linear row with T1=target; the
other cells retain their complete balances. After solving, infer H from

    H = U_new(1)-U_old(1) - energy_into_cell1_without_top_conduction.

Add H to the first conductive face, before the unchanged local/column energy
acceptance checks. This is the reaction of the independently prescribed nodal
temperature, not an adjustable residual tolerance or an extra measured forcing.
The inferred reaction can be positive or negative. All quantities and its
boundary role are retained. The final target must agree within1e-10K; existing
local/column/cumulative absolute energy limits stay1e-9J/cm2.
The binary64 amount actually transmitted in the packet must itself pass that
limit; an unrepresentable high-precision reaction is a numerical refusal.

Use the existing inventory/flux accounting in its owning kernel, rather than a
copied caloric model or repeated whole hydraulic periods. One actual thermal
solve suffices. Request is read-only, all scratch is local, refusal publishes no
temperature/reaction or committed state. Refusal followed by direct retry must
be identical to an uninterrupted valid query. This narrow guarantee does not
qualify universal rollback inside the legacy water/crop engines.

The original-project bridge remains opt-in. For top4 it must require source
boundary mode0, bind both original active tables, reproduce their original
entry/exit cursor and start-time semantics without changing shared lookup state,
and preserve the literal original first-node target. It records the original
temperature/flux/target and derived H separately. Its effective E08 packet uses
heat_into(1)=H for independent budget verification, and the model identity names
the top4 reaction interpretation. Default/B1 and old top1/2/3 are unchanged.
Existing native and cumulative receipts bind exact build/source/input identities.

## Qualification selected before execution

First persist a small real production kernel driver with explicit requests,
targets, results and reaction. Compile/link closure is LMSS, reference linear
solver and E08 only, plus the driver; measure it in O0/O2. Independent100-digit
dense reference solves the target row and remaining physical balance rows, then
reconstructs the first reaction from the residual operator. Cover conduction,
liquid/gas donor reversals, source/sink/composition change and both reaction
directions. Missing donors, malformed/imbalanced requests, nonfinite/negative
targets, conflicting top heat/contact, late failures and direct retry must fail
closed with unchanged request and no accepted reaction. Replay a bounded set of
old primitive requests through the absent-argument path to preserve old behavior;
do not repeat unchanged historical primary periods.

Only after that, select a short original top4 table-knot interaction with the
admitted bottom2 interface, independent node/face/source/column/prefix balances,
target/reaction role checks, exact full native/every-frame cold and public
discard/retry/cumulative acceptance. Local O0/O2 precede one immutable targeted
Windows/Ubuntu O0/O2 run. Original raw/source/negative roles remain central once.
Current genuine C/S/M source/admission and metadata scope remain separate gates.
