# Energy08: reference-model audit and complete soil-control-volume energy contract

Status: implementation contract authorised by the user's energy-qualification
instruction; not a scientific qualification or canonical admission receipt.
Baseline canonical:620cedde7ab87d857cfdd9f3cacfd4d5b1bb1f51. Science07 and all
original B0/reference/release evidence keep their original identities and roles.

## Control volume and model

The volume is the fixed-geometry mineral/organic soil matrix between its top and
bottom faces. Plant, atmosphere, pond and external water/gas reservoirs are
outside it. Complete energy means every active energy transfer and inventory
for this declared volume. It does not assert closure of an entire coupled
soil/plant/atmosphere system or every historical SWAP configuration.

The first corrected reference domain is liquid water, dry pore gas and static
solid material. Phase change, internal vapor transport, snow storage, active
macropores and mechanical deformation require additional physical owners and
are refused by this contract. No missing active energy is set to zero. A
prescribed soil-surface temperature represents an external thermal reservoir;
its conductive energy must not also be counted as radiation/latent forcing.

Each cell stores U_i = dz_i [Csolid_i + Cwater theta_i +
Cgas (porosity_i - theta_i)] (T_i - Tref), in J/cm2. Original DeVries solid
properties and liquid/gas capacities can be used unchanged. Both phase-volume
balances are required independently before producing a thermal candidate.

For every step, incoming/outgoing water and gas faces, positive external inflow,
positive external outflow and their donor temperatures are explicit. Root uptake,
drainage, groundwater inflow and irrigation are included as separate gross
transfers; simultaneous opposing sources cannot cancel their enthalpies. Outgoing
energy uses the corresponding soil-side donor. Internal face energy has one
owner and cancels exactly between adjacent cells.

An application may supply measured phase transport or explicitly select the
modelled local-displacement-reservoir closure: no internal gas flux; an external
reservoir supplies/removes each cell's changing gas volume, with explicitly
specified incoming gas temperature and soil-side outgoing temperature. This is
a named new B1 physical assumption, not an inference that legacy gas transport
was measured. External liquid temperatures are likewise explicit inputs, or an
explicitly named, provenance-bound temperature-provider policy. There is no
silent substitution of soil or air temperature for an unknown external donor.

## Reference classification and corrected energy formulation

ADR0005 distinguishes an implementation defect from a new physical formulation.
The original SWAP4 manual (Kroes et al.2017, report2780, chapter9, pp155-156)
specifies a conduction-based temperature equation and simplified apparent thermal
properties. The frozen original temperature unit implements that equation.
Adding explicit phase enthalpy is a separately qualified physical-model extension,
not automatically a B1 legacy bug fix. B1 remains unchanged unless a separate
implementation defect is actually demonstrated.
Primary source: https://www.swap.alterra.nl/Documents/Kroes_etal_2017_SWAP_version_4_ESG_Report_2780.pdf

For every cell:

    U_new - U_old = conductive_in - conductive_out
                   + liquid_enthalpy_in - liquid_enthalpy_out
                   + gas_enthalpy_in - gas_enthalpy_out
                   + external_incoming_energy - external_outgoing_energy.

Backward Euler uses end-state internal/outgoing donor temperatures, upstream
phase enthalpy, actual start/end phase inventories and supplied step-integrated
conductances/volumes. Thermal boundary conditions support an explicit heat
amount plus a thermal contact to an explicit reservoir. This replaces the
original frozen/averaged-capacity equation where that equation omits the
changing-composition and mass-carried terms under the new physical contract.

B0 and the existing B1 remain unchanged. E08-REF is an independently implemented
high-precision reference for the extended model, identified by source and forcing hashes. Its equations
are assembled by evaluating the physical cell residual operator. B2 is the real
Fortran soil-energy interface with independently assembled tridiagonal equations.
Neither implementation may call the other solver. The B1/B2 shorthand in the
initial test plan means independent reference-versus-implementation comparison;
it must not relabel the extended physics as corrected legacy B1. Existing mixture-storage,
enthalpy and reference-linear-solver evidence is inherited only for unchanged
source and domain. The earlier conservative research seam is supporting evidence,
not an automatic full-energy admission.

## Acceptance, transactions and restart

Local and column energy residuals must meet the existing absolute1e-9J/cm2 heat
limit; no stock-scaled replacement is a physical acceptance criterion. Arithmetic
roundoff diagnostics and physical residuals are separate. Complete window and
cumulative residuals are independently reported and checked. B1/B2 temperature
comparison uses1e-10K for the declared comparison cases. Reference-temperature
changes must leave physical temperatures unchanged under consistent enthalpy
rebasing and closed phase balances.

A rejected request produces no candidate and modifies no accepted input state.
Trial/discard/retry/accept and disk recovery use the same physical origin and
immutable forcing/material identity. Native continuation must preserve all
relevant temperature, phase, ledger and forcing-cursor state exactly. No old
SOURCE/BUILD/native identity is overwritten or silently adopted as this model.

## Qualification sequence and exclusions

A: unchanged-source storage/enthalpy/linear-solver evidence and original science07
raw evidence. B: actual B2 interface against independent B1, all phase-volume and
energy terms, heterogeneous cells, forward/reverse flow, gross opposing transfers,
boundary contacts, missing-input refusals, transactions, native and corruption
controls. C: source-bound carrier replays and a real original-project application
bridge, on local O0/O2 followed by targeted Windows/Ubuntu O0/O2 qualification.
No old full-period campaign is selected merely because the source HEAD changed.

Architecture review: invariants1,2,3,4,5,7,9,13,21,22,23,25,26,30. The numerical
kernel has no I/O or dependency on HeadCalc arrays. The legacy bridge owns I/O
and translation. Physical model selection remains explicit; previous release
paths and active macro production are preserved.

SWTILL=1 with SWBOTB=9 remains excluded with zero model or negative selections.
