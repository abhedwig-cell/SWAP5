"""Render audit reports from actual independent results, never from PASS summaries."""
import csv,json,re,shutil
from pathlib import Path
R=Path(__file__).resolve().parent;E=R/'evidence'
def load(n):return json.loads((E/n).read_text())
def write(n,t):(R/n).write_text(t.strip()+'\n',encoding='utf-8')
def fmt(x):return format(float(x),'.8g')
def main():
 clean=load('fresh_rc3_independent_results.json');norm=load('refinement_norms.json');ria=load('ria-boundaries-v2/RESULT.json');obs=load('richards-observer-v6/RESULT.json')['results'];archive=load('RAW_AUDIT_OUTPUTS.index.json');mapped=load('salt-grid-followup-v2/execution.json')['results']
 shutil.copyfile(E/'ORIGINAL_FUNCTIONAL_DENOMINATOR.csv',R/'ORIGINAL_FUNCTIONAL_DENOMINATOR.csv')
 numerical='''# Numerical verification: executed results and limitations

Audit snapshot306589fea3353cde0fe61d04d018d3bf93cef759; fixed RC3 is separate.
All dates2026-12-01, Europe/Amsterdam. Protocols were committed before their
respective model experiments. This is auditor evidence, not development admission.

## Independent implementations and raw preservation

`independent_audit.py` uses60-digit Decimal to decode raw numeric records and
evaluate inventories. It imports no production verifier. `ria_execution.py`
compiles the complete real original/current RIA module using a new auditor
driver and separate Decimal derivative algebra. `richards_observer.py` adds
output only to an audit copy of real generated HeadCalc, proves its complete
literal inverse, and independently evaluates its discrete equations. The actual
production files and original build bundles remain untouched.

`RAW_AUDIT_OUTPUTS.zip` preserves every new raw source/input/log/model output,
including failed attempts; its complete per-member index binds all bytes.
Compiler products are reproducible and omitted from that scientific capsule;
their exact hashes, source, flags, original providers and commands are retained.
Existing scientific archives are retained at the pinned Git snapshot and are
referenced rather than replaced by regeneration claims.

## Daily water and chemical inventories

For inward-positive source slots0..6 and outward slots7..15, independently use
R_water=sum(S1)-sum(S0)-sum(q_in)+sum(q_out). The actual six stores include
matrix, pond, snow, interception and (inactive) macropore stores. For chemical
mass use R_solute=M1-M0-rain-irrigation-bottom+drain+decay+root. Original emission
contracts are donor_sources.py:52..76; source identity is in input_identities.
Neither reported balance error is used as the result of these calculations.
These are balances of observed ledger quantities, not independent measurements
of every physical donor or a proof of local PDE accuracy.

All18 archived RC3 project/optimization/platform cohorts (13,188 daily records)
pass the existing daily1e-10 cm and mg/cm2 limits in this independent arithmetic.
New clean builds outside Git also execute all three complete named periods:

| Fresh fixed RC3 | Days | Max water residual,cm | Signed water sum,cm | Max solute residual,mg/cm2 |
|---|---:|---:|---:|---:|
'''
 for x in clean:numerical+=f"| {x['project']} | {x['records']} | {fmt(x['max_water_cm'])} | {fmt(x['signed_water_cm'])} | {fmt(x['max_solute_mg_cm2'])} |\n"
 numerical+='''
Signed residual is stock increase minus net inflow. Decimal values differ slightly
from binary-fsum reported residuals because the raw decimal serialization is
re-summed exactly. Hupsel is close to its daily guard. No new period-integrated
water tolerance is invented and no positive physical-accuracy conclusion follows
from small residuals. Fresh successive water-store origins have zero mismatch.
The15 complete refinement applications add6,000 primary days; two original-grid
startup refusals and two first derived-file formatting refusals remain negative
observations, not zero-error trajectories.

## Actual local Richards residual and rejected water trials

In each active matrix cell evaluate
F_i=dz_i*f_i*(theta1_i-theta0_i)/dt + sink_i-source_i+root_i
     -Kmean_i*hgrad_i+Kmean_(i+1)*hgrad_(i+1),
with the actual flux/head top and bottom substitutions. This uses actual selected
conductivities and gradients, not qv faces reconstructed by continuity. Original
HeadCalc vector_F is at B0 headcalc.f90:502..630; acceptance378..419 and rollback
425..440. Captured original F is a comparison witness, not the independent result.

Direct paired donor requests cover152 days; detailed snapshots cover days1..3
and150..152. These are internally successful solver trials, separately distinguished
from external day publication. The public refinement runs supply that latter
coverage. All observed printed data records are exactly unchanged by the observer.
These direct requests did not emit terminal native snapshots; their absence is
NOT_TESTED, not byte equality. Complete raw outputs and earlier failed harness
attempts are retained. The final actual results are:

| Configuration | Successful solver steps sampled | Local equations | Max dt*F,cm | Max independent F minus captured F,cm/d | Rejected water trials |
|---|---:|---:|---:|---:|---:|
'''
 for x in obs:numerical+=f"| {x['project']} | {x['successful_solver_steps']} | {x['node_equations']} | {fmt(x['max_discrete_Richards_residual_cm'])} | {fmt(x['max_independent_minus_captured_F_cm_day'])} | {x['rejected_water_trials_observed']} |\n"
 numerical+='''
All sampled original cell and total nonlinear limits pass. The Grass local
residual2.85e-8cm demonstrates why a1e-10cm whole-day balance is not a1e-10cm
local Richards bound. No criterion is weakened. Two Grass and three Hupsel real
rejections restore h,theta,pond,gwl exactly in captured original water state.
SaltFarm has no rejected water trial in this direct cohort: rollback NOT_TESTED
there. The prescribed-groundwater Grass active matrix can be truncated at NN;
its separately reconstructed saturated tail is not independently qualified by
these NN rows. Full histories, every boundary variant and all coupled hidden
state rollback are not covered. The reported local limits are solver algebra,
not an independent field-physics oracle or constitutive-error estimate.

## Restart and external acceptance

All18 archived actual terminal control/resume ZIP pairs have byte-identical
result.end and macro.bin. Compare same-day ZIPs, not candidate-full/original
files retained at a different cut day. The earlier unmatched-file comparisons
are explicitly retained and corrected as an audit-method issue. All18 daily
suffixes match in every field except the documented instance-local revision
counter. Fresh cold suffixes also match:1462/731/1352 records. Fresh runs did not
request both terminal native snapshots, so fresh native-terminal equality is
not claimed. Original accepted source/input/compiler bindings are never edited.

The independent transaction caller executes discard, replay, stale-token refusal,
interleaved independent instances, acceptance and subsequent discard for all three
fixed RC3 projects. Actual candidate native bytes and budgets replay exactly;
accepted disk origins remain unchanged. This tests the real external API; it
does not prove every subdaily process rollback or foreign-checkpoint portability.

## Prospective refinement and discontinuous regimes

PROSPECTIVE_PROTOCOL.md freezes the400day three-configuration design, DTMAX
0.04/0.02/0.01 and NCOMP1x/2x/4x at0.01d; physical options/forcing/layer thicknesses
remain fixed. Metrics cover every daily groundwater level, initial-stock-adjusted
storage, cumulative ET/drainage/bottom exchange and active solute stock/export.
All actual rain/irrigation jumps are retained in forcing_discontinuities.csv.
Crop/management events occur through the genuine crop files; their complete
event-state discretization is not certified merely by a daily jump inventory.

Predeclared screens require contraction ratio<=0.8 unless both differences are
<=1e-8cm, finest successive water-flux/storage differences<=0.1cm, GWL<=1cm, and
active solute relative differences<=1%. These are practical auditor resolution
screens, not calibrated field uncertainty or retrospective production limits.
No asymptotic convergence order is inferred from adaptive caps or these few grids.

| Configuration | Ladder | Outcome of all predeclared screens | Finest ET difference,cm | Finest GWL difference,cm |
|---|---|---|---:|---:|
'''
 for x in norm:
  if x['status']=='EXECUTED':numerical+=f"| {x['project']} | {x['family']} | {'PASS_BOUNDED_SCREEN' if x['all_screens_pass'] else 'FAIL_SOME_SCREENS'} | {fmt(x['metrics']['ET']['medium_fine_max'])} | {fmt(x['metrics']['GWL']['medium_fine_max'])} |\n"
 numerical+='''
Grass time GWL fails contraction at only2.34e-7cm, while its material water
metrics contract and satisfy the resolution screen. Treat that tiny diagnostic
separately. Grass space is materially unresolved: ET0.22066→0.48268cm and bottom
exchange0.21970→0.48256cm differences grow on refinement. Hupsel space has
noncontracting storage/ET/drainage despite differences below the practical water
screen; GWL difference is0.61973cm. These results preclude a general spatial
convergence claim, not a proof of divergence on arbitrarily fine grids or a
specific programming defect. Attribution to root/soil/event projection is open.

SaltFarm's original initial file contains195 cells and is legitimately refused
on390/780-cell grids. A separately preregistered piecewise-constant subdivision
of original H/TSOIL/CML yields the mapped ladder. Actual initial water/solute
differences remain below1e-10. Its first unwrapped output exceeded TTUTIL record
length and failed initialization; wrapped-v2 retains identical numeric tokens
and completes both400day periods. All mapped spatial screens pass, conditional
on that declared initial-field interpretation. No historical input is replaced.

## Independent RIA and historical reference checks

The new driver queries180 original/current constitutive contexts per optimization,
two actual soil layers, three temperatures and liquid/vapor selections. Each opt
has12 positive-head legacy vapor counterexamples. Current signed-pressure
correction removes vapor at saturated physical head, retaining actual head and
original liquid K. All nonpositive original function/retention/capacity rows
are preserved. Smooth-branch FD maximum relative discrepancy is1.091e-19;
separate60-digit liquid-product differentiation differs by at most7.94e-28.
Six air-entry-crossing stencils have relative discrepancy1 and are retained:
left/right derivatives at a kink differ; no classical central derivative PASS
is assigned there. One-sided outputs are in the raw component streams.

Independent original/RC3 printed comparisons reproduce the nonzero GWL, storage,
ET, drainage, growth and solute differences in original431_independent_comparison.
Printed agreement is neither unrounded state equality nor scientific truth.
The independently recomputed historical typed-Hupsel fine-DT counterfactual
still exceeds frozen water/oxygen/solute/potential-uptake bounds. That is a
different historical typed route, not a newly demonstrated RC3 hybrid defect.
Its primitive water and chemical inventories are recomputed from dz/theta and
dissolved/sorbed fields. Full physical energy, broad AGE dryout semantics and
all original-process reference oracles remain unqualified; see the reference matrix.
'''
 numerical+='''
## Separate real original linear solver benchmark

MATRIX_SOLVER_PROTOCOL.md was persisted before execution. The literal original
TRIDAG is compiled under O0/O2; a separate60-digit dense partial-pivoting solve
uses the exact binary64 input values recovered from roundtrip decimal inputs.
Six layered systems per optimization use N34/113/195 and storage1/1e-10.
All12 solved cases have componentwise normalized backward error below1.51e-16.
The low-storage N113/N195 cases fail the predeclared1e-10 normalized forward
screen in both optimizations:5.16e-10 and4.21e-10. No bound is revised. Good
backward accuracy does not ensure the chosen forward bound in sensitive systems.
These are manufactured algebraic systems, not captured physical Jacobians; no
general physical failure is inferred. An invertible zero-first-pivot system and
an exactly singular system both return1000 in the isolated TRIDAG caller.
Original HeadCalc:217..224 has a separate alternative_solver fallback, which
this isolated benchmark does not exercise. Do not call the first isolated refusal
a demonstrated complete HeadCalc refusal. Exact fallback-domain behavior remains
NOT_TESTED. The initial link failure and earlier decimal-input oracle assessment
are retained; the final binary64-bound analysis is matrix-audit-v3/RESULT.json.
These later small matrix raw inputs/outputs are retained directly in Git beside
the main sealed model capsule, rather than rewriting that67MB immutable archive.
'''
 write('NUMERICAL_VERIFICATION_PLAN_AND_RESULTS.md',numerical)
 reference='''# Scientific reference and defect matrix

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
'''
 for x in load('original_correction_recipes.json'):
  d=x['declared_authority'];name=x['path'].split('/')[-2];scope=str(d.get('scope','See retained exact manifest')).replace('|','/').replace('\n',' ')
  reference+=f"| {name} | {scope} | {'Active source O0/O2 + independent algebra executed' if name=='NOMACRO-RIA12-ACTIVE-CONSTITUTIVE-01' else 'No separate complete independent oracle executed; do not infer PASS'} |\n"
 write('SCIENTIFIC_REFERENCE_AND_DEFECT_MATRIX.md',reference)
 write('ARCHITECTURE_AND_RELEASE_REVIEW.md','''# Architecture and release review

Pinned canonical306589fea3353cde0fe61d04d018d3bf93cef759 and frozen RC3 are
different products. This assessment follows actual executable ownership and
interfaces, not a target-architecture diagram.

The named hybrid applications execute original private Fortran donor workers
through a Python daily controller and a typed kernel transaction gateway.
app/hybrid_water/donor_adapter.f90:17..25 holds the gateway's stock/components,
pressure and ticket. Its advance routine receives a worker reply and sets solver_ok
after protocol/finite-value checks; it does not independently solve Richards.
daily_host.py:1584..1695 validates actual origin, inventories, clock and reply;
source-bound adapters own additional process/native state. Physics and much saved
state remain in original worker modules and native auxiliary codecs. This is a
real functioning architecture, but a kernel PASS must not be described as a
second independent physical solution of the donor's PDE.

External prepare/discard/accept is distinct from private worker convergence.
daily_coupling.py:542 onward restores the same accepted native origin for each
proposal and publishes only on accept. The independent caller verifies exact
candidate replay, stale refusal and instance isolation for the three RC3 profiles.
Water-trial rollback is separately observed in original HeadCalc. Neither test
establishes arbitrary hidden coupled-state rollback across every process.

The experimental frontend is broader than three hard-coded cases: the audit
actually builds and runs new DTMAX and grid configurations through its public
interface. However experimental_project.py:95..120 and234..320 contains explicit
family/composition guards and crop-structure binding to registered examples.
Source generation adds further conditional literal transforms and native
providers. The source inventory records1899 matched error/codec lines in167
hybrid files and172 distinct eight-character S5 tokens. These are lexical
maintenance indicators, not172 usable codecs, feature counts or a denominator.
The underlying sources remain evidence for every count and no ratio is used as
a scientific completion metric.

Positive architecture properties include explicit opt-in numerical policies,
actual file/source/compiler binding, private worker ownership, own-state native
validation and refusal rather than automatic process disabling. The separate
RC3 source ZIP contains its required original archives and selected inputs;
all947 manifest-bound members verify and a fresh outside-Git preparation/build
executes all three full named periods. This independently demonstrates the
standalone source route in the available Windows/GNU16.2 x86-64 environment.

Costs and risks remain substantial: exact source guards couple packaging to
generated code spelling; independent process families require many native schema
variants; numeric behavior is selected through interacting source transforms and
input guards rather than one demonstrated general physical contract. A restart
bound to source/compiler/input cannot be treated as portable across foreign
builds, and token diversity is not a proof of complete live-state capture.

Historic Windows/Ubuntu raw cohorts are reread independently, including full
daily balances and actual terminal native bytes. No fresh Ubuntu, GNU15, macOS,
ARM or other independent-user institution was available in this audit. Supported
GNU-major and x86-64 arithmetic checks in user_prepare.py:20..70 are real product
constraints. Existing remote logs are evidence from their original producers,
not new independent compiler/platform executions. A clean build by this auditor
does not prove every outside user can build arbitrary input configurations.

Actual-merge review independently verifies the prior HYDRAULIC25 receipt's ordered
parents and whole qualified tree. The audit pin is itself the later inactive-
aquifer merge, with parents b574e1b677ceead5a80ccafb0bf28c3d9b571a4c and
cf8f96ce711d131fcf1bb23926258c6078cf7e4b. Its complete tree equals its second
parent. Earlier status fields still describe that work as pending and no self-
merge receipt exists at this pin. A Git graph check is PASS; independent replay
of all actual latest-merge public/CI owners is NOT_TESTED. Do not equate old
qualification, a merge title, or tree equality with that full execution gate.

Product judgment: the named RC3 source distribution is technically usable in
its stated three-profile boundary, and canonical has additional functioning
experimental input domains. The evidence supports a collection of explicitly
bounded scientific/configuration routes. It does not establish a general public
nonmacropore SWAP successor with complete original valid-domain coverage,
universal native portability or whole scientific equivalence. General release
or certification language must wait for the missing domain/reference and
refinement evidence. No production change or proposed tolerance relaxation is
part of this audit.
''')
 findings='''# Independent findings

The audit distinguishes observed defects, failed prospective screens, missing
evidence and unknown scientific semantics. Findings do not modify acceptance
criteria or automatically revoke an unrelated bounded release qualification.

| ID/severity | Finding and independent evidence | Scientific effect / action |
|---|---|---|
| C01 Critical claim risk | Whole original valid/executable nonmacro denominator remains UNKNOWN. The new30-row risk/traceability matrix,977 lexical reader calls and2322 direct calls do not resolve dummy/host dataflow, external files and all valid cross-family reachability. | Universal functional/scientific certification is unsupported. Establish executable valid domains with authentic inputs and per-state ownership; retain UNKNOWN where unresolved. |
| M01 Major | Prospective space refinement fails on Grass ET/bottom exchange, successive differences growing to0.48268/0.48256cm; Hupsel storage/ET/drainage do not contract. All used model periods actually complete. | ET/recharge/drainage resolution can affect water allocation even while mass closes. Diagnose root/soil projection and event/grid effects on the retained exact cases; do not fit a looser screen to these results. |
| M02 Major evidence limit | Global daily balance is not local discrete Richards accuracy. The new observer measures Grass dt*F up to2.85e-8cm while original local/total criteria pass. It covers selected NN equations/windows, not every nonlinear trial or saturated-tail relation. | A1e-10 global guard cannot certify every cell. Preserve actual conductivities/gradients/sinks and full acceptance selection for affected scientific claims. No new solver defect is proven by this difference of scopes. |
| M03 Major reference defect | Original positive-head RIA can produce vapor conductivity at saturated physical water content.12 real counterexamples per optimization; independent current derivative algebra agrees on smooth branches. | Literal legacy equality would preserve an unphysical vapor path. Keep original/corrected oracles separate; retain integrated energy/temperature validity limits. |
| M04 Major | Whole energy is incomplete in actual heat_accounting.f90:37..52: advective mass-carried/reference and gas donors are unavailable, not zero. | Evaporation/frost/thermal physical equivalence cannot follow from conductive residuals alone. Supply the actual energy carriers and physical reference policy. |
| M05 Major retained scientific failure | Historical typed-Hupsel fine-DT raw reanalysis still exceeds frozen bounds: water0.31034 vs0.015894cm; oxygen0.00024452 vs5.37184e-7cm/d; solute stock0.0072305 vs0.0064775mg/cm2. | Keep scientific promotion refused for that route. This historical typed counterfactual is not the fixed-RC3 hybrid route and does not prove a new current hybrid defect. Same-input accepted-state physical attribution remains open. |
| M06 Major | Tillage has real original calls and30 saved private fields; original constraints prohibit several combinations. Active authentic management execution is not independently qualified. Explicit mean7 requires a genuine profile table; AGE dry retained-moment semantics lack a resolved physical oracle. | These are material porosity/conductivity/age gaps, not closable by field-capture counts or invented tables. Preserve authentic missing-input boundaries and implement/qualify only separately authorized future work. |
| M07 Major product scope | Broad generic-input, native-state and compiler/platform coverage is not established by named routes. Actual guarded generated-source architecture has substantial composition/schema diversity. | Keep named technical readiness distinct from general public successor claims. Document externally testable physical domains and explicit compatible native schemas. |
| m01 Minor authority | Latest actual Git merge and older status/pending fields differ; the pinned latest merge has no self-receipt in-tree. | Reconcile status with actual Git/CI custody. Do not relabel graph equality as executed actual-merge qualification. |
| m02 Minor method | Initial audit native-file comparison used different snapshot days; initial RIA central stencils cross air entry; early observer analysis/input-format attempts fail. Every original result is retained. | Use actual same-day terminal ZIPs, one-sided kink interpretation and exact public prepared input requests. No failed/censored run becomes a model PASS. |
| m03 Minor numerical scope | Isolated original TRIDAG low-storage N113/N195 forward-error screens fail at5.16e-10/4.21e-10 under both O0/O2 while backward errors stay below1.51e-16. | Preserve conditioning sensitivity and distinguish it from a production defect. The isolated pivot-required refusal does not exercise HeadCalc's alternative_solver fallback; physical Jacobian reachability and fallback remain unqualified. |

Ranked follow-up: first prevent universal claims unsupported by the denominator;
then resolve material spatial ET/recharge sensitivity and full energy/reference
gaps; then the specific tillage/mean7/AGE physical domains; finally reduce
architecture/configuration maintenance risk. These priorities follow impacts on
water, ET, recharge, drainage, head, storage and age/solute outcomes, not artifact
or PR counts. Field-observation comparisons remain descriptive because support,
measurement uncertainty and calibration independence are unavailable.

Concrete boundaries preventing broader certification are not merely a missing
test plan: authentic explicit-mean7/tillage inputs are unavailable in the examined
authority; AGE dry-domain physics has no resolved admissible oracle; general
reachability and all coupled rollback histories are incomplete; independent
whole-energy carriers/observations are missing; spatial screens have actual
negative results. Further invented inputs, adjusted limits or repaired production
physics would violate this audit's independent read-only mandate.
'''
 write('INDEPENDENT_FINDINGS.md',findings)
 write('FINAL_DECISION.md','''# Three independent final decisions

Audit: SWAP5-NOMACRO-SCIENCE-AUDIT01, issue1825,2026-12-01.
Canonical snapshot:306589fea3353cde0fe61d04d018d3bf93cef759.
Frozen RC3 source:2cedd9d0eaf8be8e8cdba321e3ab836835c558a3.

| Decision | Verdict | Executed basis and ceiling |
|---|---|---|
| NAMED_RELEASE_READINESS | QUALIFIED_TECHNICAL_ONLY_FOR_FIXED_RC3; CURRENT_CANONICAL_RELEASE_INCONCLUSIVE | Verified package files; independent fresh outside-Git GNU16.2 O2 full1827/1096/1461 and exact physical daily cold suffixes;18 archived actual same-day terminal native pairs; independent discard/replay/isolation. This is technical source readiness for those three exact profiles. Fresh terminal snapshots were not requested; their equality comes from archived actual evidence. Latest canonical full named/actual-merge/platform release gates were not all independently rerun. |
| NOMACRO_FUNCTIONAL_COMPLETENESS | NOT_QUALIFIED | Complete original valid/executable denominator UNKNOWN; active tillage, explicit mean7 source table, AGE dry-state and broader cross-family/native/public-input domains remain unproved or data dependent. Source inventory and component capture do not close them. |
| NOMACRO_SCIENTIFIC_EQUIVALENCE | NOT_QUALIFIED | New independent local residual/inventory/reference calculations provide bounded assurance, but spatial screens have real negative results; whole energy and several corrected physical oracles remain unavailable; historical typed-route scientific failures are independently retained. Exact restart and compiler consistency cannot substitute for convergence or field/reference validation. |

A general public nonmacro-successor release or universal scientific-equivalence
claim is not defensible on this evidence. A carefully bounded fixed-RC3 source
distribution remains technically defensible if its exact named scope and
scientific limitations accompany it; this audit creates no tag, release, waiver,
production promotion or positive whole-system certification advice.

All requested audit areas were investigated and the feasible independent tests
were actually executed. Unknowns and concrete limits are reportable outcomes,
not silently closed questions. The source denominator remains an open scientific
work item; no completion percentage is assigned. Recovery and exact reproduction
commands are in RECOVERY.md. Claim-level PASS/FAIL/NOT_TESTED/INCONCLUSIVE scopes
are recorded in CLAIM_EVIDENCE_MATRIX.csv.
''')
 claims=[
 ('A01','Original nested source identity','PASS','original_units.csv; input_identities.json','SHA256 verified and original source read','Outer distribution identity is not independently revalidated here'),
 ('A02','Complete original valid nonmacro denominator','INCONCLUSIVE','ORIGINAL_FUNCTIONAL_DENOMINATOR.csv; original_reader_sites.csv','Original reader/dispatch/state reconstruction','30 risk rows are not all valid configurations; dataflow and external inputs unresolved'),
 ('B01','Fresh named fixed RC3 full execution','PASS','fresh-rc3/execution.json; fresh_rc3_independent_results.json','Actual clean public preparation/build/full3','One fresh local x86-64/GNU16.2 environment; not canonical full release'),
 ('B02','Daily observed water/solute inventories','PASS','inventory_results.json; daily_independent_balances.csv','Decimal algebra on13188 archived plus fresh raw records','Ledger consistency is not every local physical flux independently measured'),
 ('B03','Selected local discrete Richards residual','PASS','richards-observer-v6/RESULT.json; RAW_AUDIT_OUTPUTS.zip','473 successful solver snapshots;48133 active matrix equations','Selected6days/config; Grass saturated tail and all historical domains unqualified'),
 ('B04','Observed original water-trial rollback','PASS','richards-observer-v6/RESULT.json','2Grass+3Hupsel actual rejected h/theta/pond/gwl snapshots exact','Salt no rejected trial; not all coupled hidden state'),
 ('B05','Named own cold restart','PASS','restart_results.json; fresh_rc3_independent_results.json','18actual terminal native pairs and all archived/fresh physical suffixes','Instance-local revision reset; fresh terminal not requested; foreign portability not tested'),
 ('B06','External proposal lifecycle and isolation','PASS','independent-transactions/RESULT.json','Real independent API caller for3RC3 projects','Not full internal rejected-trial proof'),
 ('B07','Universal temporal consistency/convergence','FAIL','refinement_norms.json','3preregistered ladders executed; Grass tiny GWL contraction screen fails','Adaptive caps not asymptotic timestep sequence; other material Grass time metrics pass'),
 ('B08','Universal spatial convergence','FAIL','refinement_norms.json; forcing_discontinuities.csv','Grass material ET/bottom and Hupsel noncontraction','Finite3grid screens do not prove infinite-grid divergence; Salt mapped bounded screens pass'),
 ('B09','Isolated TRIDAG manufactured-system forward screen','FAIL','matrix-audit-v3/RESULT.json','12layered O0/O2 solves independently compared to dense60digit pivoted Gaussian oracle','4low-storage forward failures; all backward errors small; not actual physical Jacobians or alternative_solver fallback'),
 ('C01','Active RIA corrected smooth derivative','PASS','ria-boundaries-v2/RESULT.json','Real source O0/O2 FD plus independent Decimal algebra','Exact branch kink not smooth; not arbitrary integrated thermal/vapor qualification'),
 ('C02','Original RIA positive-head physical consistency','FAIL','ria-boundaries-v2/RESULT.json','12original physical vapor counterexamples/opt','Current signed context corrects sampled inconsistency; legacy failure not current blanket defect'),
 ('C03','Whole physical energy','NOT_TESTED','heat_accounting.f90 source; reference matrix','Source identifies missing donors','No full available physical oracle; not invented as zero'),
 ('C04','AGE dry retained-moment physical equivalence','INCONCLUSIVE','reference matrix; conserved_original_age.py source','Dimensional/state policy review','No independently resolved dry-domain physical acceptance rule'),
 ('C05','Active original tillage integrated model execution','NOT_TESTED','original_tillage.f90; denominator','Original30saved fields, calls and incompatibilities independently read','Authentic active management execution not established'),
 ('C06','Explicit Szymkiewicz mean7 original table','NOT_TESTED','original_source_review.txt; denominator','Original table loader and implicit7 prohibition independently confirmed','Missing original profile-specific unformatted table; implicit7 invalid'),
 ('C07','Historical typed-Hupsel scientific promotion','FAIL','historical_typed_independent.json','Independent primitive inventories and raw error/frozen-bound comparisons','Historical different route and fine-DT counterfactual, not current RC3 defect'),
 ('C08','Observation-based field validation','INCONCLUSIVE','grass_observation_comparison.json','30date-matched original/RC3 harvest comparisons','Measurement uncertainty, calibration and harvest-day support unavailable'),
 ('C09','Every other material correction reference oracle','NOT_TESTED','original_correction_recipes.json; reference matrix','Exact located recipes and process triads reviewed','Developer PASS labels never promoted to new independent execution'),
 ('D01','Prior actual merge parents/tree','PASS','admission_graph_checks.json','Actual Git objects independently compared','Tree equality does not prove latest all-owner CI run'),
 ('D02','Latest actual canonical full release/CI qualification','INCONCLUSIVE','admission_graph_checks.json','Actual pin merge and second-parent tree checked','Not every latest actual-merge public/science/platform owner independently executed'),
 ('D03','General usable complete nonmacro successor','INCONCLUSIVE','ARCHITECTURE_AND_RELEASE_REVIEW.md','Working public variants and actual ownership/guard/codecs reviewed','Broad denominator and scientific equivalence not qualified')]
 with (R/'CLAIM_EVIDENCE_MATRIX.csv').open('w',newline='',encoding='utf-8') as f:w=csv.writer(f);w.writerow(['id','claim','status','evidence_under_evidence_directory','independent_check','limitation']);w.writerows(claims)
 write('RECOVERY.md',f'''# Durable recovery and reproduction

Workstream: independent assurance. Work unit: SWAP5-NOMACRO-SCIENCE-AUDIT01.
Audit branch codex/nomacro-science-audit01; baseline306589fea3353cde0fe61d04d018d3bf93cef759.
Status: independent audit pass completed with explicit scientific/data limits.
All seven required reports and the claim matrix are present; three verdicts are
separate. No production file/interface/invariant was modified. Do not resume a
development repair under this audit identity or silently amend its criteria.

Actual evidence capsule SHA256 `{archive['sha256']}`;
bytes{archive['bytes']}; members{len(archive['members'])}. Its index verifies every
retained original byte and records all excluded reproducible compiler products.
The central accepted copy is committed on this audit branch. Retrieve the exact
blob from Git when a working checkout has been cleaned. Existing historical
archives remain at the pinned canonical; their source/manifest identities are in
evidence/input_identities.json and the historical/refinement records.

Read FINAL_DECISION.md, INDEPENDENT_FINDINGS.md and the machine-readable results
before doing any new work. Failure history includes incomplete full checkout
(safe Git rollback, rebuilt as sparse), initial sparse missing-project source
preparation, RIA kink-crossing stencils, observer harness namespace/newline/
boundary-parser issues, original invalid S_CONC output request, original Salt
grid/ini mismatch and derived TTUTIL line-length refusal. None is relabelled
as a positive physical test. Original raw successful/failed attempts remain sealed.

## Read-only calculations

From a checkout containing the pinned Git objects (output directories may be new):

```text
python -B independent_audit.py --repo REPO --output AUDIT_EVIDENCE
python -B extended_audit.py --repo REPO --output AUDIT_EVIDENCE
python -B historical_typed_audit.py --repo REPO --output AUDIT_EVIDENCE/historical_typed_independent.json
```

The scripts resolve fixed input objects by full SHA; they do not import developer
validators. The existing required reports/results can be reread without rerunning
models. To repeat raw-only fresh analysis, extract RAW_AUDIT_OUTPUTS.zip into an
owned registered build root and preserve relative paths recorded in execution.json;
`analyze_fresh.py --work BUILDROOT --evidence AUDIT_EVIDENCE` uses those originals.
Run the storage lifecycle first and keep Python bytecode disabled.

## Actual model experiment reproduction

Extract manifest-verified candidate-source.zip at the pin outside Git to RC3SRC.
All output directories must be new and registered. Python3.12+, GNU15/16 x86-64
gfortran/gcc/ar on PATH are required by the actual public route.

```text
python -B fresh_execution.py --source RC3SRC --work BUILDROOT --evidence EV/fresh-rc3 --stage rc3
python -B fresh_execution.py --source PINNED_CANONICAL_CHECKOUT --work BUILDROOT/canonical --evidence EV/refinement-v2 --stage refine
python -B salt_grid_followup.py --source PINNED_CANONICAL_CHECKOUT --work BUILDROOT/canonical --attempt v2 --evidence EV/salt-grid-followup-v2
python -B ria_execution.py --repo PINNED_CANONICAL_CHECKOUT --provider BUILDROOT/canonical/refine-provider --work BUILDROOT/ria --evidence EV/ria-boundaries-v2
python -B transaction_probe.py --source RC3SRC --work BUILDROOT --evidence EV/independent-transactions
python -B richards_observer.py --work BUILDROOT/canonical --attempt fresh --evidence EV/richards-observer-v6
```

Copy the audit scripts from their retained branch into your audit namespace;
the canonical production source itself must remain pinned. Actual original
execution.json files own exact arguments, input hashes, compiler source paths,
caps, return codes and timing. `exit100` is the direct original donor's normal
completion; the public Python route returns0. Do not mistake original exit0
with an error file for success. Do not use a resumed checkpoint under a new
source/input/toolchain identity. The direct observer has a complete source
inverse and separate read-only audit output; no build binding is edited.

Broader verification needs authentic original inputs, resolved physical AGE and
energy contracts and independent spatial/observation oracles. These are concrete
limits on certification, not a pending user approval request. Scientific unknowns
remain open even though this audit dossier is complete.
''')
 print('Rendered seven reports, denominator, claim matrix and recovery')
if __name__=='__main__':main()
