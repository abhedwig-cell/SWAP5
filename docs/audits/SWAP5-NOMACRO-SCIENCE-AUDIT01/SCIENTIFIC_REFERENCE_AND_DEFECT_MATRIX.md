# Scientific reference and defect matrix

Literal original source is the SHA-bound nested B0 archive, not a status label.
The independently compared GNU preparation changes text in five source units;
the297-line original_to_prepared_source.patch shows conditional build selection,
not a blanket claim that all generated production physics equals B0. Actual
generated source/objects, input files, compiler and selected policy are preserved
for each new experiment. Different original, corrected, generated and typed
routes keep distinct identities.

## Reference triads and actual independent disposition

| Process/change | Literal original behavior | Corrected physical/mathematical oracle | Independent analytical/benchmark/observation | Audit disposition |
|---|---|---|---|---|
| RIA12 implicit derivative | hconduc calls SingleKcomponents; dhconduc only special-cases model2, otherwise default MvG | Differentiate selected unchanged liquid product at fixed node temperature | New Decimal product derivative and real-source five-point stencil | PASS on sampled smooth active implementation; exact branch kink INCONCLUSIVE; inactive standalone implementation not independently executed |
| RIA signed pressure/vapor | SingleKcomponents maps h=-abs(hIn), while WCRIA uses actual positive saturation | Air-filled porosity=porosity-theta=0 implies zero CondVap at positive physical pressure | Original and corrected whole-module counterexamples on actual parameters | Legacy defect independently confirmed; corrected sampled context PASS; arbitrary integrated thermal/vapor domain NOT_TESTED |
| RIA Ksat mapping/other means | Original layer/node constitutive mapping and implicit mean derivatives | Correct material mapping plus derivative of actual chosen mean, including its branch limits | New active-liquid algebra is relevant but not a full mapping/mean oracle | INCONCLUSIVE outside actually sampled functions |
| Tabular derivative/cutoff | Original saturated/dry tabular branches can differ from generic derivative assumptions | Derivative of the actual constant K branch must be zero in its interior; junction one-sided | Analytic branch statement only; no new compiled arbitrary-table campaign | NOT_TESTED general tables; do not inherit RIA PASS |
| Pond/head switch and top tangent | Original boundtop/pondrunoff regime laws and deadbands | Linear elimination tangent c*(1+dt/r)/(1+dt*c+dt/r) in the applicable runoff branch; discontinuous switches need one-sided limits | Source equation reviewed; direct real Darcy residuals cover selected actual top regimes | Bounded residual PASS; independent complete top-law reference INCONCLUSIVE |
| Day time proposal/event closure | Original adaptive dt seed and original event inequalities | End-time coverage and conservation must use the same physical interval; changing dt is numerical policy, not physical equivalence | Three prospective time ladders and actual rain/irrigation discontinuities | Two bounded screen PASS; Grass tiny GWL noncontracting; general event equivalence INCONCLUSIVE |
| Vertical grid and root/drain projection | Original finite-volume geometry and crop/root distribution | Same continuum/material/forcing and declared initial field; stable refinement required | Three executed spatial ladders | Grass/Hupsel fail contraction screens; Salt mapped bounded PASS; no global convergence certification |
| Linear matrix solve | Original TRIDAG plus separate HeadCalc alternative_solver fallback | Independent dense pivoted Gaussian solve on the same exact binary64 coefficients | O0/O2 layered manufactured systems | Backward errors small; four low-storage forward-screen failures retained; fallback not exercised |
| Fixed/subsurface chemical source | Original ignored/current-concentration and nodal-source semantics depend on route | Extensive applied mass must enter the matching control-volume inventory exactly once | New complete daily salt inventories, original printed comparison; no new isolated source-stage oracle | PASS selected inventory consistency; arbitrary source interactions INCONCLUSIVE |
| AGE source/current irrigation/dry pond | Original unit/source capture and retained moment may differ from actual gift/water state | d(first moment)/dt includes water-age production, source moments and exported moments; dry retained moment requires an explicit physical contract | Independent dimensional/source review; genuine dry-domain physical oracle unavailable | INCONCLUSIVE; no waiver or invented retained-moment evaporation rule |
| Aquifer chemical store/bottom source | Original SWBR active chemistry differs from inactive water-only card | Separate reservoir inventory and correct flux sign/reference concentrations | Daily named ledgers do not independently cover all aquifer combinations | NOT_TESTED complete aquifer reference |
| Heat/frost/snow | Numerical conduction and day-wise snow storage; original constitutive options | Endpoint energy change includes changing heat capacity and advective/latent/atmospheric terms | Current source explicitly marks missing mass-carried and gas donors; no substitute zero | Whole physical energy NOT_TESTED/NOT_QUALIFIED; water alone is insufficient |
| Root oxygen/microscopic uptake and growth | Original root-finding/stress policies and accepted state differ by route | Same actual accepted h/theta/T/root inputs plus original and independently solved physical root equations | Retained typed-Hupsel fine-DT raw reanalysis exceeds frozen bounds; no causal repair inferred | Historical FAIL retained; current hybrid route not silently assigned that failure or a blanket PASS |
| Crop and management vs observations | Original and RC3 daily outputs are close but not identical | Field yield comparison needs measurement support, units, uncertainty and independent calibration |30 actual Ruurlo cumulative harvest dates: RMSE3374.95 original /3378.33 RC3 kg/ha | Descriptive comparison executed; validation INCONCLUSIVE due uncertainty/calibration/harvest-day support |
| Tillage/reconsolidation | Real original DoTillage1/2/3 and30 saved private module variables; constraints prohibit solute/history/N/macro combinations | Constitutive parameter change plus conservative water redistribution and updated geometry/state | Original complete source and constraints independently inspected; authentic active management deck not supplied | Integrated active model-period oracle NOT_TESTED; cannot equate private-state capture to physical execution |
| Output/restart/codec changes | Original calendars, precision and incomplete old end files/native private state | Exact continuation at the same source/input/compiler and same physical terminal time |18 archived actual terminal ZIP pairs; three fresh daily suffixes; three independent transaction probes | PASS named own scopes; foreign native portability and all output mixtures NOT_TESTED |
| TSPACK optional outputs/workspace, binary/vector output | Original scratch lifetime/alias/catalog behavior has explicit correction recipes | Defined optional-output lifetime, disjoint scratch and exact original requested stream layout | Source recipes retained; no new independent compiled TSPACK/vector/binary suite | NOT_TESTED by this audit; existing developer qualification is not promoted |

The RIA paper independently motivates nonzero air entry, sigmoid intermediate
retention and a finite dry end; it is not a validation of these SWAP adapters.
Primary reference: [de Rooij, Mai and Madi2021](https://hess.copernicus.org/articles/25/983/2021/).
The [SWAP soil-water theory](https://tmp.swap.alterra.nl/manual/02_soil_water_flow.html)
describes Richards/Newton and water-closure criteria; it does not supply missing
accepted-state histories or justify matching defective legacy code. These are
external scientific context; actual source and executed calculations decide the
software claims. No numerical values are copied from these publications as a
fabricated software benchmark.

## Exhaustive located correction-manifest register

Every located patch manifest at the audit pin is retained verbatim in
original_correction_recipes.json with hashes, literal edits and original/current
identity. A manifest's historical status is a lead, not current admission proof.
Folders without a manifest and inline transformations in daily_host.py and
donor_sources.py remain additional review surfaces; the process triads above
include them. A recipe entry without a newly executed independent oracle stays
NOT_TESTED/INCONCLUSIVE regardless of its developer PASS status.

| Located recipe | Declared scope (lead only) | Independent audit oracle |
|---|---|---|
| NOMACRO-AGE-IRRIGATION-SOURCE-01 | Originaltask1Ageirr capturesCIRR0; task3irrigationCIRR changesperfixedsprinkler/surfacegift; sourcecorrectionconsumescurrentCIRR. SWAP5adapterfeedsactualcurrentvalue toexistingphysicalsurfaceprovider withoutchangingstaticnativeparameters. | No separate complete independent oracle executed; do not infer PASS |
| NOMACRO-BINARY-OUTPUT-01 | csv_out localallocatable buffer: case1allocation diesonreturn; allocate actual scratch insidecase2beforebinarywrite. ExactoriginalREAL4streamformat preserved; ASCIIbranch andphysicalformulas unchanged. | No separate complete independent oracle executed; do not infer PASS |
| NOMACRO-IMPLICIT-RIA12-DERIVATIVE-01 | NoVapor NoHeat RIA12 liquid Jacobian; original K and all physical inputs unchanged | No separate complete independent oracle executed; do not infer PASS |
| NOMACRO-IMPLICIT-TABULAR-DERIVATIVE-01 | Derivative of original actual constant saturated and dry-end tabular K branches. Unsaturated original derivative unchanged. Frost/other active compositions not yet qualified. | No separate complete independent oracle executed; do not infer PASS |
| NOMACRO-RIA12-ACTIVE-CONSTITUTIVE-01 | Active all12 RIA signed physical pressure context. Original SingleKcomponents/WCRIA/CondVap numeric equations retained as legacy oracle; zero air-filled volume at positive physical pressure gives zero vapor and constant liquid conductivity. All consistent original branches remain exact. | Active source O0/O2 + independent algebra executed |
| NOMACRO-SUBSURFACE-SOLUTE-01 | Conserved nodal chemical irrigation source and matching original ledgers only; SWMACRO0, no physics/solver tolerance change. | No separate complete independent oracle executed; do not infer PASS |
| NOMACRO-TSPACK-OPTIONAL-COSH-01 | Original SNHCSH optional-output independence; complete modified cosh value for small X whether COSHMM is present, and no write to absent SINHM for negative large X. | No separate complete independent oracle executed; do not infer PASS |
| NOMACRO-TSPACK-WORKSPACE-01 | TSPBI stores prior derivatives in WK(1:N-1); current YPC2/P calls overwrite those same slots. Restore disjoint solver scratch WK(N), as already documented by the original commented calls. Correct YPC2 dummy extent to actual accesses1:N-1 so documented minimum LWK=2*(N-1) remains valid. | No separate complete independent oracle executed; do not infer PASS |
| NOMACRO-VECTOR-OUTPUT-01 | Actual original GNU-built vars_v names/units are NUL at startup despite DATA declarations. Explicitly assign all58 catalog records and five attributes mechanically extracted from the SHA-pinned original DATA table before csv_out initialization. No vector values, physical equations, numerical guards or native state changed. | No separate complete independent oracle executed; do not infer PASS |
| TIME-EVENT-CLOSURE-01 | case3 next-proposal event clipping matches case1/2; original dtCrit1e-8 unchanged | No separate complete independent oracle executed; do not infer PASS |
