# Energy11 original nodal material and prescribed bottom temperature

Status: proposed implementation contract, not qualified or admitted.
Baseline: 89a1069f4df86b2d0503237491eb17c3a93d7ab7.

The existing fixed-soil liquid/dry-gas sensible-energy contract remains the
physical authority. No latent, vapor, phase, snow or mechanical term is set to
zero merely because input is missing. Those regimes remain excluded. Original
B1 is a conduction reference; no demonstrated B1 defect has been established by
the new bottom boundary. ADR-0005 therefore leaves B1 unchanged.

Expose a pure material query through the existing restricted-soil-temperature
owner, reusing its exact private DeVries equations and constants. Parameters
must be initialized and physically valid with matching shapes and canonical
derived caches. Query failure leaves both output arrays zero, never a partial
profile. The query owns no hydraulic/thermal state and does not advance time.
Existing trial and initialization bodies remain literal. This is an explicit
interface addition, not a copied material formula or hidden legacy scratch read.

For original SWBOTBHEA=2, accepted bottom temperature comes from original TBOT
table at t1900+dt with its original entry/exit cursor. Bottom integrated contact
is dt*k_node(n)/(0.5*dz(n)), and heat entering soil is contact*(TBOT-T_new(n)).
The public legacy heacon(n) is an averaged internal face and is unsuitable.
Nodal k uses original time-averaged water content and original material fractions.
Compare capacity, first conductivity and all averaged faces to original outputs
before trusting the new bottom contact. No original private array is exported.
Source-bound independent reference/actual original comparisons must establish
material equivalence. A table knot must distinguish start from end-time lookup.

Explicit donor forcing mode0 is required for prescribed original bottom2;
reservoir mode1 must not silently override TBOT. Original top1/2/3 ownership
and qualified top3 behavior remain unchanged; combined top4 remains excluded.
The original default route and B1 files stay literal. No state schema changes.

Qualification: small real production material driver O0/O2 with measured actual
compile/link closure, dry/interpolated/wet states, malformed shapes/parameters,
nonfinite water and atomic refusal; then short original bottom-table interaction
with independent local/column/prefix energy <=1e-9J/cm2, full native/every-frame
cold and public discard/retry/cumulative acceptance. No tolerance relaxation.
Changed material/interface requires scoped portable Windows/Ubuntu O0/O2, then
genuine current C/S/M source/admission and metadata scope. Unchanged periods and
old physical equations inherit evidence only through exact dependency checks.

SWTILL=1 with SWBOTB=9 remains excluded, with zero model or negative selections.
Whole historical/global scientific equivalence and universal internal rollback
remain NOT_QUALIFIED; accepted outer transactions do not establish inner rollback.
