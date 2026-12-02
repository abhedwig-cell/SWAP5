"""Seal actual-stock active candidate composition, without claiming a host solve."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile
from run_science03_material_candidate import RAW,HERE,PREVIOUS,FLUX,GEOMETRY,load
from run_science03 import REPO,RECORD,COMPILER,sha


def run():
    values={};routes=[];sources=set();executables=[];build_seconds={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-build.json'));assert build['compiler_sha256']==sha(COMPILER)
        build_seconds[opt]=sum(row['recipe']['seconds'] for row in build['outputs'].values())
        for kind,row in build['outputs'].items():
            assert row['recipe']['returncode']==0 and row['recipe']['seconds']<20
            assert sha(row['executable'])==row['executable_sha256']
            executables.append((opt+'/'+kind+'.exe',row['executable']))
            for path,digest in row['source_sha256'].items():
                assert sha(REPO/path)==digest;sources.add(path)
        for label in ('8','16','32','geometry'):
            v=load(RAW/(opt+'-'+label+'-result.json'));values[opt,label]=v
            assert v['status']=='NATIVE_ACTIVE_CONTINUATION_CANDIDATE_ACTUAL_CONTACT_VIEW_AND_NODE_INDEX_PASSED'
            assert v['runner_sha256']==sha(HERE/'run_science03_material_candidate.py')
            assert sha(RAW/(opt+'-'+label+'-input.txt'))==v['input_sha256']
            assert v['controls']==6 and v['output']['total_work']<=20000
            assert all(v[k] for k in ('late_partial_refusal_and_direct_retry_exact','accepted_state_exact',
                'missing_or_foreign_index_refused'))
            if label.isdigit():
                prior=load(PREVIOUS/(opt+f'-source{label}-result.json'))
                assert v['provenance']['prefix_input_sha256']==sha(PREVIOUS/(opt+f'-source{label}-input.txt'))
                assert v['provenance']['prefix_result_sha256']==sha(PREVIOUS/(opt+f'-source{label}-result.json'))
                assert v['provenance']['flux_result_sha256']==sha(FLUX/(opt+f'-source{label}-result.json'))
                o=v['output'];assert o['total_work']==o['construction_work']+o['prefix_work']+prior['cached_flux_work']
                assert o['values'][:2]==[str(D(prior['values'][k])) for k in (1,2)]
            else:
                assert v['provenance']['old_geometry_sha256']==sha(GEOMETRY/(opt+'-geometry-state.bin'))
                assert v['provenance']['new_geometry_sha256']==sha(GEOMETRY/(opt+'-geometry-direct-next.bin'))
                assert v['output']['actual_relative_pressure_and_tiny_stock_controls_passed']
                assert abs(D(v['output']['values'][-2]))<D('2e-14')
            for row in v['references']:
                assert sha(RAW/(opt+'-'+label)/f"node{row['node']}.txt")==row['recipe_sha256']
                assert abs(D(row['native_value'])-D(row['real128']))==D(row['reference_error'])
                assert D(row['reference_error'])<=D(row['reported_maximum_allowance'])
                assert row['work']<=20000
            route=load(RAW/(opt+'-'+label+'-route.json'))
            assert route['returncode']==0 and 0<route['seconds']<20
            assert build_seconds[opt]+route['seconds']<20;routes.append((opt,route))
        regression=load(RAW/(opt+'-regression-result.json'))
        assert regression['status']=='EXISTING_NATIVE_GEOMETRY_PROVIDER_DEFAULT_REGRESSION_PASSED'
        assert regression['compiler_sha256']==sha(COMPILER)
        assert sha(regression['executable'])==regression['executable_sha256']
        executables.append((opt+'/default-regression.exe',regression['executable']))
        for path,digest in regression['source_sha256'].items():
            assert sha(REPO/path)==digest;sources.add(path)
        r=load(RAW/(opt+'-regression-route.json'));assert r['returncode']==0 and 0<r['seconds']<20
        routes.append((opt,r))
    for label in ('8','16','32','geometry'):
        assert values['O0',label]['output']==values['O2',label]['output']
        for a,b in zip(values['O0',label]['references'],values['O2',label]['references']):assert a==b
    # Byte-for-byte token check of all pre-existing storage procedures.
    storage='src/process/macropore/mod_macropore_standard_storage.f90'
    old=subprocess.check_output(['git','show','HEAD:'+storage],cwd=REPO,text=True)
    new=(REPO/storage).read_text()
    new=re.sub(r'^  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite\n','',new,flags=re.M)
    new=re.sub(r'^  public :: derive_actual_macropore_contact_view\n','',new,flags=re.M)
    new=re.sub(r'  subroutine derive_actual_macropore_contact_view\(.*?  end subroutine derive_actual_macropore_contact_view\n',
        '',new,flags=re.S)
    assert old.split()==new.split()
    q=dict(status='CONTROLLED_NATIVE_ACTIVE_CONTINUATION_CANDIDATE_COMPOSITION_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        implementation='Native candidate builder joins supplied unsaturated matrix endpoints, supported actual capacities, actual pooled stocks and one new raw chronological frame per node. The nonlinear common reference is reconstructed before publication; accepted state is immutable.',
        contact_contract='Read actual cell stocks without summing and re-packing a rounded domain total. Full cells below, at most one partially wet front, empty cells above. Exact positive stocks, including1e-20cm, are retained. Relative macro pressure uses the actual front fraction and layer heights. Fixed contiguous vertical cells and pooled domains only; no MB kinematic-wave claim.',
        history_contract='Node indices are constructed in two charged global passes. Each indexed native query checks node/epoch membership, chronological continuity and completion at the candidate time. Old raw frames, physical births, closed epochs and all unrelated fields remain unchanged.',
        selected_contexts='The same retained16step source8/16/32 endpoints. These endpoints are supplied to native composition and flux validation, not found by a new native root solver.',
        geometry_context='Actual S3WG0001 two-cell/two-domain old and next capacity/stock bytes, with declared active history and prescribed conservative matrix transfer. This is a manufactured history qualification, not an original field hydraulic trajectory.',
        work_cap=20000,maximum_composition_prefix_and_flux_work=max(v['output']['total_work'] for v in values.values()),
        work_contract='Contact stock scans, relative pressure construction, global metadata indexing, appended frames and native reference work are charged. Retained candidates pass only the remaining shared budget into prefix construction and actual growing flux. Independent plain/indexed comparisons, retries and real128 checks are separate validation calls.',
        results={label:values['O2',label]['output'] for label in ('8','16','32','geometry')},
        independent_reference='Separate real128 direct chronological reconstruction at every constructed node, two source orders in the oracle, with native errors below the reported analytical-plus-floating allowance. Not a formal IEEE/libm certificate.',
        maximum_reference_error=str(max(D(row['reference_error']) for v in values.values() for row in v['references'])),
        O0_O2_output_reference_and_work_exact=True,existing_default_regression_O0_O2_passed=True,
        old_storage_procedure_tokens_unchanged=True,
        negative_controls=['Actual late constructor budget exhaustion publishes no candidate, heads or index; accepted state exact and direct retry exact.',
            'Foreign accepted theta, saturation target, overcapacity stock and receding front refuse.',
            'Missing or foreign-node frame indices refuse.',
            'Disconnected positive tiny pocket refuses; positive tiny front above full lower cells survives.'],
        corrected_test='The initial test hardcoded a front fraction0.5. The preserved native stock is0.009999999999999998in capacity0.02 and yields0.4999999999999999. The source correctly retained that value; only the test expectation was corrected to the actual stock ratio. Initial source/executable/raw bytes are retained in hardcoded-half-pressure-expectation.zip.',
        route_cap_seconds=20,maximum_route_seconds=max(r['seconds'] for _,r in routes),
        maximum_candidate_build_plus_route_seconds=max(build_seconds[opt]+load(RAW/(opt+'-'+label+'-route.json'))['seconds']
            for opt in ('O0','O2') for label in ('8','16','32','geometry')),
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',
        whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        scope_limit='Already-active unsaturated epochs with existing raw frames and surviving/growing pooled support. No phase creation/closure, receding material, MB dynamics, complete host Newton solve/commit, genuine hydraulic smaller retry or production codec/native restart.',
        next='Compose a genuine native coupled proposal with accepted state fixed and actual candidate stocks in every rate evaluation. One shared counter must include every root/Jacobian evaluation, prefix construction and final acceptance. Then qualify genuine hydraulic rejection/rollback/smaller retry, inactive/phase/geometry ownership and production persistence before original application gates.')
    output=RECORD/'SCIENCE03_MATERIAL_CANDIDATE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for label,path in executables:add('native/'+label,path)
    for path in sorted(sources):add('native-source/'+Path(path).as_posix(),REPO/path)
    for name in ('run_science03_material_candidate.py','run_science03_supported_geometry_regression.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_PREFIX_CACHE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_MATERIAL_CANDIDATE_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_MATERIAL_CANDIDATE_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_material_candidate_qualification']=output.name
    status['science03']['native_material_candidate_preservation']=preservation.name
    status['stage']='NATIVE_ACTIVE_CANDIDATE_COMPOSITION_QUALIFIED_TRUE_HOST_PROPOSAL_AND_PHASE_OWNER_OPEN'
    status['current_hypothesis']='Native active candidate composition now preserves actual cell water, derives contact/relative pressure without rounded total repacking, appends consistent node history and reconstructs current T. Source32 composition plus bounded prefix and actual flux uses7586work; two-node actual geometry snapshots and prescribed conservative transfer pass. O0/O2, real128 and existing default regression pass. Retained endpoints are supplied, not a native solved step. Host solve/commit, phase/death/MB ownership and original application gates remain open; day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit native active-continuation candidate builder, actual-stock pooled contact view and optional validated node-frame indices; defaults unchanged.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_composition_prefix_and_flux_work','maximum_reference_error','maximum_route_seconds')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
