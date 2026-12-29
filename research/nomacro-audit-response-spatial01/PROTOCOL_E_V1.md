# E: independent units oracle for original root-mass concentration

Preregistered before component execution or correction. D's four observer
prefixes reproduce original journals exactly. Source inspection located two
suspect statements in original finalize_wroot_node, reached by Grass's physical
oxygen-stress route: wroot_node_top initially averages wroot_node/dz, then its
conversion divides by dz again. Its surface extrapolation also divides an
already thickness-normalized neighbor by dz. These are candidate dimensional
defects, not yet a proven explanation of the entire400-day noncontraction.

Independent oracle: compartment root mass is kg/ha and dz is cm. Therefore
w_i/dz_i is kg/ha/cm; multiplication by1e-4ha/m2 /1e-2m/cm = .01 converts it
to kg/m3. Interior interfaces use the documented arithmetic mean of neighboring
mass-per-depth values. A surface extrapolation must subtract like-dimensioned
densities. It cannot divide a density by another length. For these uniform
near-surface grids this yields .01*.5*(w_(i-1)/dz_(i-1)+w_i/dz_i) and at surface
.01*max(0,1.5*w1/dz1-.5*w2/dz2). This units oracle is separate from the complete
Bartholomeus oxygen physics and its continuum accuracy.

Execute original public initialize_rootextension and initialize_rootdistribution,
the latter actually invokes private finalize_wroot_node. Use the authentic
Grass CRP reader for root shape/defaults (RDCTB linear1→0, SWRDC0) and the
observed day31 common state RD20cm/WRT175kg/ha, actual RDC30cm/SRL383571m/kg.
Use each of the three exact retained Grass geometries. This is a frozen component
state test, not a synthetic historical project or whole crop trajectory.

Compare literal compiler-selected original module and an explicitly corrected
research-only reference with only two changes: remove the extra /dz(2) in the
surface extrapolation and remove /dz(1:noddrz) from conversion. Compile each at
O0/O2 against the same authentic mixed provider. Preserve source, actual calls,
all original outputs and every failing units-oracle observation. A legacy
failure is never relabeled a successful original scientific execution.

Require node masses conserved (sum WRT within1e-10kg/ha); oracle density residual
<=1e-10 times max(1,abs oracle density), reporting actual absolute residual.
Coarse1cm may accidentally pass; .5/.25cm expose an extra inverse-length factor
if the hypothesis is correct. Corrected reference should remove that factor in
both profiles and at the surface. Failure would reject this proposed reference.
No tolerance, physical input or production file is changed. Cost: four module/
driver/link profiles and four small component executions; zero advancing model
periods;120second compiler and30second component caps. Coupled O0/O2, cold restart,
rollback/conservation and admission remain required before any production fix.

NAMED_RELEASE_READINESS: QUALIFIED_TECHNICAL_ONLY_FIXED_RC3.
NOMACRO_FUNCTIONAL_COMPLETENESS: PARTIAL_NOT_QUALIFIED; denominator UNKNOWN.
NOMACRO_SCIENTIFIC_EQUIVALENCE: NOT_QUALIFIED.
