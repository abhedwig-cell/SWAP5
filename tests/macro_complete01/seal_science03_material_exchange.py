"""Seal the owned prepared-material rate core without full-provider admission."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_material_exchange import RAW,HERE,COMPONENT
from run_science03 import REPO,RECORD,sha


def load(p):return json.loads(Path(p).read_text())


def run():
    values={opt:load(RAW/(opt+'-result.json')) for opt in ('O0','O2')};routes=[]
    for opt,v in values.items():
        assert v['status']=='PREPARED_NATIVE_POSITIVE_MATERIAL_MAX_EXCHANGE_PASSED'
        assert v['runner_sha256']==sha(HERE/'run_science03_material_exchange.py')
        assert len(v['cases'])==7 and v['invalid_controls']==9
        assert all(v[k] for k in ('owned_history_prepared_rate_exact','missing_legacy_history_conversion_refused','closed_material_refused'))
        assert v['shared_budget_refusal']==dict(cap=17,preparation_work=12,rate_work=6,total_work=18,accepted_state_exact=True)
        for row in load(RAW/(opt+'-build.json'))['outputs'].values():
            assert sha(row['executable'])==row['executable_sha256']
            for path,digest in row['source_sha256'].items():assert sha(REPO/path)==digest
        for c in v['cases']:assert sha(RAW/opt/f"case{c['mode']}.txt")==c['request_sha256']
        route=load(RAW/(opt+'-route.json'));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
    for key in ('cases','work_refusal','preparation_refusal','shared_budget_refusal'):
        assert values['O0'][key]==values['O2'][key]
    q=dict(status='OWNED_PREPARED_NATIVE_MATERIAL_EXCHANGE_CORE_QUALIFIED_FULL_HISTORY_PROVIDER_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native_component=str(COMPONENT.relative_to(REPO)).replace('\\','/'),
        public_procedures=['prepare_owned_material_exchange','evaluate_material_exchange'],
        point_law=dict(actual_water_rate='Sum positive material weight * max(Gamma*Smax*((theta_s-theta+T-Tbirth)/(theta_s-theta_r))**alpha/(2*sqrt(activation_age)), D*(macro_head_bottom-y-matrix_head)).',
            wall='Gamma=4*nominal_P/diameter*sqrt(1-sum(actual_cell_capacities)/height). Actual domain capacity ratios do not replace nominal wall populations.',
            darcy='D=8*shape*nominal_P*K/diameter**2 * [parallel_factor+(1-parallel_factor)*(1-((theta_s-theta)/(theta_s-theta_r))**alpha)]. No additional Gamma/sqrt(1-C/H) factor multiplies this bulk Darcy coefficient.',
            coordinates='y is fixed height above cell bottom. Candidate macro head at bottom defines wet support; its stored water must agree with actual capacity times hydrostatic wet fraction.',
            age='Absorption activation age, distinct from physical wet age. Each point carries its actual supplied birth reference and current activation epoch.',
            scope='Explicit unsaturated point law at a prepared candidate. No legacy amount cap, flux reduction, saturated exchange, drainage, topology/event commit or default selection is supplied by this core.'),
        ownership='The preparation procedure obtains time, physics/source identity, active epoch, common T, capacities and water from the same typed candidate; point wet/activation birth and birth T come from its referenced active material patches. Legacy-only history is refused rather than converted. Closed/dead patches are refused. Prepared view construction leaves the owned state bitwise unchanged.',
        material_rule='Selected positive three-point Gauss rule per declared uniform cohort/support in this qualification. The owner supplies point positions/weights; the core checks finite positive weights, wet support, per-cell/domain normalization and identity. It does not construct or certify the quadrature for continuously born material, or validate Tbirth by independently rebuilding nonlinear past history.',
        same_state_limit='This binds and evaluates one supplied typed candidate. The history fixture is structurally valid with declared common/birth references; it is not a qualified physically reachable coupled trajectory. Matrix theta/head and K must still be prepared from the same actual Richards candidate by the complete runtime provider.',
        independent_reference='Separate real128 direct point-law implementation. Serialized candidate fields first round-trip to real64 then promote exactly, so the oracle evaluates the same binary candidate; all arithmetic of the reference is real128. This checks the selected finite rule, not continuous material-quadrature error.',
        original_geometry_input='Qualified native S3WG0001 two-domain/two-cell capacity/water checkpoint; contact ages and common/birth references are declared process fixtures, not the original field sorption history.',
        cases=values['O2']['cases'],maximum_absolute_reference_error=values['O2']['maximum_absolute_reference_error'],
        pointwise_versus_aggregated_max_difference=values['O2']['mixed_pointwise_minus_cellwise_max'],
        controls=['Whole Phi, whole Darcy and mixed point winners',
            'Physical wet birth changed with identical activation age gives identical rates',
            'Redistributed per-domain capacities with exact shared total and unchanged wet support give identical rates',
            'Changed shared total capacity changes Phi wall correction while preserving Darcy potential',
            'Changed common reference feeds back into the point potential',
            'Nine foreign identity/epoch, zero-age, invalid birth reference, weight, inventory, saturation and nonfinite controls refuse without rate publication'],
        preparation_refusal=values['O2']['preparation_refusal'],rate_refusal=values['O2']['work_refusal'],
        shared_budget_refusal=values['O2']['shared_budget_refusal'],direct_preparation_and_rate_material_work=24,
        work_definition='One source/material query per point in owned-view preparation and one per point in flux evaluation. Preparation work is charged before passing the remaining cap to evaluation. Structural array/history readiness checks are not counted as source queries; full-runtime work accounting remains a separate admission gate.',
        budgets=dict(source_work_cap=20000,route_cap_seconds=20,maximum_route_seconds=max(r['seconds'] for r in routes)),
        prior_failed_fixture='negative-birth-fixture-refusal.zip retains the initial fixture source/raw failure. The old absolute day100000 made the deliberately old Darcy-control birth negative; native input validation refused it. Moving the declared fixture origin to1000000 preserves its intended positive ages and the unchanged law/tolerances/budgets.',
        O0_O2_case_values_and_branch_counts_exact=True,runtime_default_behavior_changed=False,
        full_same_state_runtime_provider_wired=False,production_codec_extended=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Port actual nonlinear common-reference and birth-reference reconstruction from chronological source/geometry frames into the native candidate builder. Preserve the accepted material/source quadrature rather than homogenizing continuously born cohorts into mean-age patches. Then wire this rate core into the actual Richards candidate provider with same-state inventories and unified work accounting, and qualify production persistence and original application gates.')
    output=RECORD/'SCIENCE03_MATERIAL_EXCHANGE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+str(path.relative_to(RAW)).replace('\\','/'),path)
    for opt in ('O0','O2'):
        for kind,row in load(RAW/(opt+'-build.json'))['outputs'].items():
            add('native/'+opt+'/'+kind+'.exe',row['executable'])
            for path in row['source_sha256']:add('native-source/'+path,REPO/path)
    for name in ('run_science03_material_exchange.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    add('comparison-source/mod_ppa_wu05a6_unsat_absorption_rate.f90',REPO/'src/process/macropore/mod_ppa_wu05a6_unsat_absorption_rate.f90')
    prior=load(RECORD/'SCIENCE03_MATERIAL_STATE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_MATERIAL_EXCHANGE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_MATERIAL_EXCHANGE_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_material_exchange_qualification']=output.name
    status['science03']['native_material_exchange_preservation']=preservation.name
    status['stage']='OWNED_NATIVE_MATERIAL_POINT_EXCHANGE_QUALIFIED_NONLINEAR_HISTORY_BUILDER_AND_FULL_RUNTIME_OPEN'
    status['current_hypothesis']='Native material-rate core now uses prepared actual birth references, activation epochs and candidate geometry/water from the owned typed state. Positive weighted pointwise max(Phi,Darcy) matches independent real128 O0/O2; nominal wall population is distinct from hysteretic capacity ratios, and original bulk Darcy has no duplicate wall correction. Preparation and evaluation share a checked source budget; actual partial refusals publish no view/rates and leave state exact. Continuous-birth nonlinear reference reconstruction, complete Richards provider, production codec and original field gates remain open. Day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit native owned material-view preparation and positive pointwise max exchange core; full runtime/default selection unchanged.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_absolute_reference_error','pointwise_versus_aggregated_max_difference')}));print(json.dumps(receipt))


if __name__=='__main__':run()
