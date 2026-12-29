# Dimensioned macropore material and independent water inventory

Status: Windows/Ubuntu O0/O2 module-qualified; implementation admitted by
PR1959 at canonical023f79a399fdfcf80c1151f284f952d428ad9b80.
Admission and closure authority remains integration/macro-general07/STATUS.json.
This does not extend the public Andelst release to arbitrary field projects.

The50702normalized material packet has explicit node, soil-layer and macro-domain
counts. It uses the same production material, MvG, Kim shrinkage, geometry and
standard-storage initialization owners as50701. Only dimensioned allocation and
explicit admission are added; no solver/process law is copied or replaced.
Omitting the new Fortran argument still requires the original50701/112/8/5layout.

The normalized document must supply every parameter and provenance field. See
app/hybrid_water/macro_material_general07.py for the exact named schema and units.
In particular v5sorptivity coefficients must be explicit initialized v5material,
not dummy legacy fields or silent Andelst defaults. The material identity binds
the whole normalized document, including its provenance and parameter meanings.
Supply a source-complete document, call prepare_material, and preserve the returned
packet/receipt/document together. Before handing bytes to the production adapter,
call verify_prepared_material(packet,document,receipt). It checks exact source
binding even against CRC-correct packet tampering and a rewritten claimed digest.

The existing Fortran entry requires explicit selection:

```fortran
call read_source_bound_v5_material(path,material_id,material,status,allow_dimensioned=.true.)
```

This is a material initialization interface, not a generic weather/crop/project
reader. Its structural codec limits are not qualification of every parameter
combination. Existing selector restrictions remain, including the chosen v5water
operator and the original supported shrinkage branch. Unsupported material or
an invalid complete configuration is refused. It never authorizes renaming an
old native state to the new parameter identity.

macro_inventory_general07.py observes explicitly bound material geometry. It
counts matrix, macro, pond and canopy water exactly once. Native4must match its
internal raster/material certificate. Native2has no such internal certificate;
its geometry must be bound externally and the result is labelled uncertified.
The observer does not import, repair, commit or certify a restart, or establish
solver convergence. The old Andelst inventory and public runtime are unchanged.

Independent verification reads all four original481daynative4inventories and the
original independent two-cell/one-domain native2hot/cold proof. A small production
normalizer compares old50701and corresponding50702normalized arrays/state exactly.
A manufactured5cell/1layer/2domain source tests a different material layout, actual
production handoff, complete component/total balances and own native2cold import.
It uses a10cm/daypulse over[0,.001]and zero input over[.001,.002], explicit zero
inactive-process forcing arrays, existing rapid drainage and unchanged solver,
temporal, mass and20second native budgets. This is verification, not field data.

Original test-construction refusals remain negative evidence: omitted explicit
forcing vectors are rejected before HeadCalc and leave the entire native origin
unchanged. Supplying the already declared inactive-process zeros repairs the
witness, not the physical kernel. The original O2large-module compile censor is
also retained; its single isolated compilation passed under the same60second
exception, followed by verified object reuse and public preservation. No budget
was increased to obtain acceptance.

No second authentic project is available in the inspected supplied sources, and
the user has none to add. General source-to-project mapping, source-specific v5
coefficient derivation, a second complete field application and observational
validation remain open. Thermal/chemical coupling and full historical scientific
equivalence retain their separate unqualified scope. The existing public Andelst
route remains the admitted full application.

Original scientific source e010e7c596453a39be8f05ba52cdac6662846a9a and selected
Ubuntu run48291609634 are preserved with Windows proof and all negative roles.
RECOVERY.md records immutable raw and exact compiler-source byte capsules.
CRLF compiler inputs and LF Git bodies are compared explicitly without replacing
the original hashes or claiming byte identity. Current source and admission gates
read these originals without replaying the full period or closed owners.
