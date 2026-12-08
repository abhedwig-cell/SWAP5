# Energy19: actual canopy/soil atmospheric partition and dry leaf heat ownership

Baseline actual canonical bdd2eb5179b67fb511989d2b2fbab91e099b26d9.
E17 warm finite-pond/soil and E18 actual original snow phase/caloric admission
are retained unchanged, not rerun or promoted to whole-SWAP equivalence.

The full atmospheric energy contract must name separate soil, pond, canopy,
snow and gas control volumes, their inventories and exchanged heat/enthalpy.
Radiation, sensible heat, evaporation, phase changes and root-water transport
need unique owners. A summed residual cannot replace local energy equations.
An absent thermal inventory or forcing is unavailable, not zero by omission.
The initial original B1 conduction formulation is a reference model; E17's
explicit complete liquid/gas soil model is separate and keeps its fixed limits.

## Actual meteorological partition

For the daily SWETR0 Penman route, query the actual existing private core.
Old public signatures, type layouts and every ET numerical statement remain
literal. New observation arithmetic runs only when explicitly requested.
The actual core owns raw net radiation (rns-rnl), (rnc-rnl), (rnp-rnl),
vegetation cover f, and rho*cp*1000/ras and /rac. Radiation units are J/m2/day;
contact is W/m2/K. The existing actual ras and rac ALREADY include the
1-f and f area factors. Do not multiply contacts by cover a second time.
Whole horizontal soil radiation is (rns-rnl)*(1-f), canopy radiation is
(rnc-rnl)*f. The pond branch replaces soil optics, never adds a second
uncovered surface. Shared longwave is partitioned once. Raw unweighted
soil+canopy radiation must not be summed as a whole-column source.

This new active-canopy query requires emerged crop, positive LAI and interior
1e-6<f<1-1e-6, outside the existing aerodynamic floor branches. Endpoints,
invalid or unavailable inputs refuse the new observation but retain old ET
behavior. Bare E16/E17 entries remain exact and own their separate endpoint.
Original Penman source probes and an unchanged old caller object must witness
actual values and ABI; no copied Penman formula substitutes for that reference.

## Explicit dry massless leaf component

This bounded component is a declared zero-heat-capacity dry leaf model; it is
not a claim about missing biomass heat capacity in the historical crop.
Caller supplies same-step Qc[J/cm2], Hc[J/cm2/K], Ta[C], actual transpiration
E[cm], per-layer actual root withdrawal Xi[cm], accepted donor Ti[C] and the
owned soil total liquid withdrawals Oi[cm]. Require 0<=Xi<=Oi, finite values,
explicit actual-water and donor availability, and sum(Xi)=E at the unchanged
surface inventory representation gate min(1e-10cm,128epsilon*sum(abs operands)).
Root storage, redistribution, interception, rain-on-leaf, biomass, phase
change, snow, mechanical/chemical/metabolic heat are outside this explicit
model, not implicitly assigned zero. Active/unowned terms refuse selection.

    root_to_leaf = Cl * sum(Xi*Ti)
    sensible_from_air = Hc*(Ta-Tleaf)
    vapor_export = E*(L0 + Cv*Tleaf)
    0 = Qc + sensible_from_air + root_to_leaf - vapor_export
    Tleaf = (Qc + Hc*Ta + root_to_leaf - L0*E)/(Hc+Cv*E)

Use the admitted zero-C datum Cl=4.18, Cv=1.819 J/cm3/K and L0=2501 J/cm3.
Caller explicitly owns a finite, nonempty nonnegative caloric validity range;
missing range or donor/leaf temperature outside it refuses. Manufactured
controls declare 0..80C, which is not an inferred historical parameter.
An unanchored denominator or nonfinite/out-of-range warm temperature refuses.
Recompute actual leaf balance in real128 with fixed 1e-9J/cm2 limit. Root
enthalpy is internal only when the soil owner exports the SAME Cl*Xi*Ti;
retain it in the leaf ledger and cancel it exactly once in a later composed
soil+canopy ledger. Never use potential transpiration or an energy remainder
as actual root extraction or radiation. A component trial returns no accepted
state; refusal leaves no published temperature, no mutated request and no
committed physical state. Same-process retry must reproduce direct trial.

## Admission and remaining work

Meaningful changed-component controls must independently read all amounts,
donors, mass and energy, include wrong layer donor/amount, missing ownership,
unanchored and out-of-domain refusals, and compare complete returned fields.
Use O0/O2 and actual Windows/Ubuntu original artifacts. Preserve original
failed roles, exact source/build identities and old public behavior. Until
then this is implementation work, not canonical or scientific qualification.
No broad historical model periods are selected; small new probes cost only
seconds and a few MiB below the normal capacity gate. All work is registered.

Full crop application coupling still requires an owned actual root extraction
packet, soil/skin thermal coupling, evolving biomass/interception inventories
where active, native state and real post-mutation rollback/cold continuation.
Full snow energy/phase equilibrium, complete multi-domain accounting and
universal private water/crop rollback remain open. No global historical EQ
claim follows from this component. SWTILL=1/SWBOTB=9 remains excluded from
actual and negative selections. The migration task remains active.
