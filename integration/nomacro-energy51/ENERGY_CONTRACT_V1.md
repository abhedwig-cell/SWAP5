# E51 partial liquid drainage with positive surface ice

Status: native four-context science verified; canonical source admission pending.
This supplements the prospective CONTRACT.md and its committed component,
owner, codec and actual-water contracts; those original bytes remain literal.

The control volume contains every sensible warm-soil cell and the surface
liquid/ice inventory, with a common 0 C enthalpy reference. Primary total phase
mass is retained in real128. Physical ice is total phase mass minus actual
liquid; energy includes its latent enthalpy. The inventory, fixed initial
energy/mass origins, actual exterior integrals and every cell temperature and
water stock persist across intervals, refusal/retry and native cold restart.
There is no reset of origins and no residual heat source or stock repair.

Atmospheric exchange, phase donors/vapor, soil lower and distributed liquid
donors, and displaced gas are exterior ports with their declared caloric parents.
The soil/surface contact and exported liquid entering the soil are internal:
their contributions cancel once in the combined balance. Contact uses the
previous accepted soil temperature as prospectively declared in CONTRACT.md;
this is a new explicit quadrature, not E49/E50's implicit Robin formulation.
The actual original water face must match the read-only phase proposal. A
reduced hydraulic time step causes a fresh proposal with the reduced interval.

Qualification covers warm soil, positive surface liquid and ice at 0 C, and
positive partial liquid export. The committed manufactured forcings are test
controls, not field measurements, reconstructed historic inputs or calibration.
Fixed limits remain 1e-9 J/cm2 per cell, interval and full-origin energy and
1e-12 kg/m2 mass; independent arithmetic uses 100 decimal digits.

Original native Windows/Ubuntu O0/O2 artifacts have all been independently read.
Across 2,232 hot intervals, the maximum full-origin energy residual is
1.6248921319632072e-10 J/cm2 and mass residual 2.0751769850028621e-13 kg/m2.
All 4,472 phase and 2,236 soil parent records are checked. Complete result.end
and macro.bin cold continuations agree byte for byte within each context.
Real excessive-heat rejection after a prior acceptance preserves accepted,
pending and declared original public thermal state, followed by a direct valid
retry without an owned restore. This does not qualify every private original
water/crop field. The new owner has twelve primary state components and no
accepted diagnostic caches; all twelve are typed and serialized.

Raw data: df616698fb75ad8a514ae7a34c3907f1b661d12c, eight SHA256-indexed parts.
Compact source-bound science: 165598b1011ac76fa9b62b5630e43cd83e4c8668.
Original scientific actor: bce38ccbc1e49a6ef771f0fb1e7afea2981d3c60.
Fresh independent reader: dbd0916f683a1307139cc1d6d1008d18aff80a3c.
Failure and negative roles, including the first missing hidden workflow member,
are retained. That workflow is preserved as original Git bytes, not presented
as an HTTP member. No unchanged original numerical kernel or period was rerun.

Original B1 equations and default behavior remain literal. No original B1
implementation or numerical defect has been established; ADR-0005 requires
this new formulation to remain a separate opt-in extension. General frozen
soil/cryosuction, crop-tissue energy, pond domains, whole-SWAP energy, universal
private water/crop rollback and historical scientific equivalence remain
unqualified. Practical release preservation, this bounded new-model result,
and general historical equivalence are three separate judgments.
SWTILL=1 with SWBOTB=9 remains excluded, including negative model selections.
