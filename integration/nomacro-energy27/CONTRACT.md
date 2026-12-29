# Energy27: original isothermal snow coupled to warm liquid soil

Status: prospective contract, not qualified or admitted. Baseline is actual
canonical `377eee4e0d5f20a520f8775046a74d58aa164b5a`. E26 remains closed at its
actual science/admission identities. No closed model periods are selected.

The next missing interface is the physical join between the original E18
isothermal snow compartment and the E08 warm soil compartment. This is a new
explicitly selected composite model, not a correction of the B1 conduction
equation or a promotion of whole historical SWAP scientific equivalence.

## Physical scope and ownership

Snow remains at 0 C, with positive ice at both interval endpoints. Its original
one-day degree-day, rain, drainage and sublimation operations remain literal.
Clipped phase ownership and the warm-soil bypass remain unavailable. Soil has
liquid water and dry gas with explicit transport and donor temperatures;
freezing, internal vapor, macropores and mechanical deformation remain absent.
Snow lies outside this soil control volume. Its explicit separate compartment
does not permit clearing an active unsupported soil phase flag.

The combined volume includes snow and soil. Atmospheric heat to snow is an
independent supplied amount with explicit availability and identity. The
original melt coefficient is not a heat observation. Never calculate supplied
heat from melt, a target temperature or a residual. An inconsistent supplied
heat packet must fail even when the original water and soil candidates exist.
No phase equilibrium or prognostic snow temperature is asserted.

Snow-to-soil contact is a supplied nonnegative step-integrated conductance in
J/cm2/K. The sole physical conductive transfer is
`Qss = G * (0 - Tsoil_new(1))`, positive into soil. Snow receives its opposite.
E08 solves the existing backward-Euler warm soil candidate with this contact.
No second soil solver, thermostat reaction, top radiation or hidden skin is
allowed. Existing top heat/contact packets must be explicitly empty so that
the assembler cannot silently discard or double count them.

All original liquid snow export enters the soil top water face, once, at 0 C.
There is no simultaneous reverse face flow, unresolved runoff split or pond.
The actual source-observed ice melt and retained-liquid drainage stay separate;
their sum is the source export, not a second latent heat source. The supplied
soil water ledger must already agree with that actual export. Gross other soil
sources and dry-gas displacement retain their separate E08 owners.

## Units, datum and balances

Use the common zero-C enthalpy datum, explicit water conversion 10 kg/m2/cm,
liquid heat capacities 4180 J/kg/K and 4.18 J/cm3/K, vapor 1819 J/kg/K,
and the unchanged latent references 2501000 and -333580 J/kg. Ice Cp remains
positive, supplied and identified; control Cp is not a historical measurement.

The original E18/E13 caloric request receives only the new owned contact
transfer. An independently supplied second conductive packet is refused. Its
atmospheric heat, rain/snow donor temperatures and caloric properties remain
required under the existing availability rules. E13 retains its fixed
1e-12 kg/m2 phase mass and 1e-5 J/m2 energy limits. E08 retains local and column
1e-9 J/cm2 limits. New composite acceptance also uses 1e-9 J/cm2.

Independently recompute endpoint inventories and *external* transfers of the
combined volume. Contact heat and exported liquid are internal joins, not
external atmospheric energies. Report J/m2-to-J/cm2 binary conversion roundoff
separately; do not hide it as an external source or demand bit identity after
inexact unit conversion. The full composite residual must pass its unchanged
absolute limit as well as both component limits. A zero sum of two residuals
is insufficient if either compartment fails.

## Transactions and qualification

The first interface is a read-only trial. It owns no global accepted state or
native file. Publish a composite candidate only after phase, material, water,
gas, independent heat and composite balance checks all pass. Preserve observed
rejected component candidates as diagnostic observations, separately from any
admissible candidate. Full inputs and availability markers remain unchanged on
every exit; valid same-process retries must equal fresh direct trials.

The original pure Snow body can be evaluated twice at the *same* prior state:
first to observe water export, then through the existing caloric entry after
the actual soil contact is known. This is not a second day or commit. Exact
observation equality between those two evaluations is required. Existing E18
and E08 source/evidence remain literal; changed coupling gets its own tests.

First qualify small real production O0/O2 component probes against an
independent high-precision combined-volume reader, including deliberately
incompatible atmospheric heat, duplicate contact, wrong water join, unsupported
phase, malformed shapes and same-process refusal/retry. Save original failures.
Only then select fresh Windows/Ubuntu O0/O2 affected-interface evidence and a
new composed source/admission owner. Do not claim original application/native
qualification from scalar/component tests. The original source/native schema
and practical RELEASE06 profile remain unchanged.

Whole snow application, frost/phase equilibrium, tissue/chemical energy,
universal private crop/water rollback and historical/global equivalence remain
unqualified. SWTILL=1 with SWBOTB=9 remains excluded, including negative model
selections. No original field measurements or absent coefficients are invented.
