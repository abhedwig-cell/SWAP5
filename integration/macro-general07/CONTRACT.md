# General macropore water inventory and source admission

Status: implementation contract, not canonical admission or expanded field scope.
Baseline c30811377e6c95f6e66d2f31257eb2197297a46c. The previously admitted
macro-release06 source/dependency surface is unchanged at this baseline.

The next authentic field case is unavailable in the supplied projects: only
Andelst has active SWMACRO. Hupsel, Grassgrowth and SaltFarm have SWMACRO=0.
The user confirmed on 2026-12-09 that no second project/data path is available.
Bounded public-source discovery also found Andelst examples, not a second complete
downloadable source project. This is a data gap, not proof no such data exists.
Do not toggle SWMACRO in a nonmacro field project and call it field validation.

Implement a separate independent inventory interface whose geometry is explicit,
source-bound and dimensioned from material, rather than from Andelst constants.
It reads only the existing standard native2 and certified surface native4 layouts.
Native2 lacks an internal geometry certificate; require caller-supplied bound
material and label it uncertified. Native4 must match the complete internal
material/raster certificate. Never manufacture a certificate for native2.
This inventory reader cannot import, commit, repair or certify a restart owner.

Represent matrix, macropore, pond and canopy water exactly once, in cm per total
column area. Matrix area is 1-static_macropore_volume/dz, following the original
material and release06 inventory convention. Dynamic crack storage is not a
second water inventory. Preserve the existing release06 production reader and
all runtime/physical/numerical sources literally. No old profile is widened.

Qualify against the actual immutable Windows/Ubuntu O0/O2 Andelst native4 proof
and actual emitted O0/O2 independent two-cell/one-domain native2 hot/cold proof.
The latter is documented configuration verification, not field data. Exercise
CRC-correct malformed dimensions, invalid stocks and wrong native certificates;
refusal must not mutate bytes. No new native processes or compilers are needed
for this independent reader. Existing original numerical PASS stays at its own
producer identity. Input-contract checks are not new physical qualification.

Affected invariants: 3 (explicit parameters/state), 7 (read-only observation),
13 (independent water conservation), 21/22 (reuse and no solver internals),
26 (explicit evidence/limitations). No solver or process-law change.

General public input still needs a source-complete material/initial/forcing/crop/
boundary contract and dimensioned Fortran mapping/controls. The existing mapping
and its native controls still require112cells/8layers/5domains; this unit must
not report arbitrary-project readiness. New heat/chemistry and historical
equivalence remain outside scope. Native routes retain20s if later selected.

## Explicit dimensioned material seam

Add a distinct50702 material packet and an explicit allow_dimensioned argument
on the existing material normalizer. Existing callers omit the argument and
must continue to accept only the literal50701/112/8/5 contract.50702uses the same
field meanings, original initialized v5 coefficients and normalization owners;
its counts are read before allocation under the existing codec product bound.
Only array dimensions and structural admission change, no process equation or
initialization expression. A normalized JSON document supplies all fields and
original provenance explicitly, including coefficient meaning. It is not a
legacy-project reader or a calibrated field parameter set.

Select one real small O0/O2 material-normalization caller: original50701 packets
through the unchanged default route, corresponding50702content through the
explicit route, and a labelled manufactured5cell/1layer/2domain geometry. Compare
all normalized original material/state/configuration fields, and check new shape,
production readiness and independent initial water inventory. Refuse50702by the
default route, old50701with changed dimensions, missing provenance, invalid
counts/indices/coefficients/fractions and wrong CRC. Compile/link/native20s each;
no full hydraulic run, no forcing fabrication, no new solver qualification.

Primary source discovery (consulted 2026-12-09):
- https://swap.wur.nl/DownloadHistory/swap32%2836%29/TestCases_Swap3.2.36_20111107.pdf
  MacroPores1 is Andelst, not an independent site.
- https://www.swap.alterra.nl/Documents/Kroes_etal_2017_SWAP_version_4_ESG_Report_2780.pdf
  Release case catalogue identifies MacroporeFlow as Andelst.
- https://edepot.wur.nl/524224 (2020 report): describes the then-available Andelst
  preferential-flow dataset; not evidence of worldwide availability in2026.
- https://github.com/SWAP-model/swap-testcases: archived macropore example,
  not assumed equivalent to this repository's v5 or its qualification.
