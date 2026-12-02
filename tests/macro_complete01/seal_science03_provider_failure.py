"""Preserve real native solver failure-channel qualification and negative control."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile
from run_science03_provider_failure import RAW,HERE
from run_science03 import REPO,RECORD,COMPILER,sha


def load(p):return json.loads(Path(p).read_text())


def run():
    values={};routes=[];sources=set();executables=[]
    for opt in ('O0','O2'):
        for label in ('','-baseline'):
            build=load(RAW/(opt+label+'-build.json'))
            assert build['compiler_sha256']==sha(COMPILER) and build['recipe']['returncode']==0
            assert sha(build['executable'])==build['executable_sha256']
            executables.append((opt+label+'.exe',build['executable']))
            for path,digest in build['source_sha256'].items():
                assert sha(path)==digest;sources.add(Path(path))
            v=load(RAW/(opt+label+'-result.json'));values[opt,label]=v
            route=load(RAW/(opt+label+'-route.json'))
            assert route['returncode']==0 and 0<route['seconds']<20
            routes.append(route)
            native=load(RAW/(opt+label+'-native.json'))
            if label:
                assert native['returncode']!=0 and 'HeadCalc: active macropore derivative unavailable' in native['stderr']
                assert v['status']=='BEFORE_GUARDS_NATIVE_SOURCE_FAILURE_FATAL_NEGATIVE_CONTROL'
                assert v['healthy_current_and_before_exact']
            else:
                assert v['status']=='REAL_NATIVE_HEADCALC_EXPLICIT_PROVIDER_FAILURE_REFUSAL_AND_SMALLER_RETRY_PASSED'
                assert native['returncode']==0 and v['values'][:3]==['4','4','2']
                assert abs(D(v['values'][3]))<D('2e-14')
                assert v['runner_sha256']==sha(HERE/'run_science03_provider_failure.py')
        assert values[opt,'']['healthy_bits']==values[opt,'-baseline']['healthy_bits']
        regression=load(RAW/(opt+'-regression-result.json'))
        assert regression['status']=='EXISTING_NATIVE_GEOMETRY_PROVIDER_DEFAULT_REGRESSION_PASSED'
        assert sha(regression['executable'])==regression['executable_sha256']
        executables.append((opt+'-default-regression.exe',regression['executable']))
        for path,digest in regression['source_sha256'].items():
            assert sha(REPO/path)==digest;sources.add(REPO/path)
        route=load(RAW/(opt+'-regression-route.json'))
        assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
    assert values['O0','']['values']==values['O2','']['values']
    assert values['O0','']['healthy_bits']==values['O2','']['healthy_bits']
    contract='src/solver/mod_soil_water_solver_contract.f90'
    old=subprocess.check_output(['git','show','HEAD:'+contract],cwd=REPO,text=True)
    new=(REPO/contract).read_text()
    for typename in ('macropore_exchange_provider_t','macropore_storage_coupling_provider_t','hydraulic_evaluation_context_t'):
        pattern=r'^  type,[^\n]*:: '+typename+r'\n.*?^  end type '+typename
        a=re.search(pattern,old,re.M|re.S);b=re.search(pattern,new,re.M|re.S)
        assert a and b and a.group().split()==b.group().split()
    frozen=RAW/'before-failure-guards-headcalc.f90'
    assert frozen.read_bytes()==subprocess.check_output(['git','show','HEAD:src/legacy/b1_10_port/headcalc.f90'],cwd=REPO)
    q=dict(status='REAL_NATIVE_HEADCALC_EXPLICIT_SOURCE_FAILURE_CHANNEL_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        problem='The existing rate interface has an active flag but no recoverable evaluation-failure flag. A bounded new-law provider must not substitute inactive/zero exchange after exhausted source work; missing derivative availability previously leads to ERROR STOP.',
        implementation='An opt-in fallible_macropore_storage_provider_t sibling extends the existing storage provider and supplies evaluation_failed(). The public query returns false for every old provider. Existing base/storage type-bound signatures, slots and evaluation context fields are unchanged.',
        host_integration='Real HeadCalc checks the opt-in status immediately after all three source-rate call sites and both derivative paths. It reuses the established typed invalid-proposal return to request a smaller step. Final fresh residual evaluation returns immediately on failure, before convergence arithmetic. Default physics and convergence criteria do not change.',
        workspace_contract='The provider owns a per-proposal external workspace with a sticky failure latch and one aggregate budget. Failure remains true through all internal root/backtracking/retry/terminal calls; only the outer owner starts a new proposal. These fixture failure counters test signaling, not an actual new-law20000-work host proposal.',
        native_fixture='Four-cell declared linear constitutive law, fixed positive conductivity, constant per-cell macro source, actual real Richards/HeadCalc and reference linear solver. Existing F-SI04 fixtures supply unrelated legacy/weather external entry points. Not an original field context or a material-history solver step.',
        selected_failures=['First source rate evaluation','Second source rate evaluation during the native solve',
            'Fourth and last healthy source rate evaluation, the fresh endpoint residual check',
            'First actual storage-coupling derivative evaluation before any unavailable derivative arrays are consumed'],
        recovery='Each actual solver failure returns SW_SOLVE_RETRY_ADVISED and leaves accepted request h/theta bitwise unchanged. With a fresh proposal latch and halfdt in the same failed solver workspace, h/theta and integrated mass residual are exactly equal to a direct halfdt solve in a separate workspace.',
        before_patch_negative_control='Full native source closure is rebuilt with the exact preceding HeadCalc bytes and the new type declarations. The healthy h/theta bits remain exact. The same first source failure terminates with the original active-macropore-derivative-unavailable ERROR STOP; it cannot satisfy the new recoverable-refusal test.',
        O0_O2_healthy_bits_counters_inventory_and_retry_exact=True,
        default_provider_type_and_context_tokens_unchanged=True,existing_native_geometry_default_regression_O0_O2_passed=True,
        healthy_rate_evaluations=4,healthy_derivative_evaluations=2,controlled_native_failures_per_optimization=4,
        independent_healthy_inventory_cm=values['O2','']['values'][3],
        route_cap_seconds=20,maximum_build_and_route_seconds=max(r['seconds'] for r in routes),
        preliminary_fixture_controls='Preserved unadmitted attempts: dependency resolver did not yet include the same-file fixture module; source-sink binding omitted; macro-active flag omitted; free-drainage boundary amount omitted from the independent test inventory. The test setup/ledger was corrected from source; no physical law, budget or acceptance criterion was relaxed. Source/executable/raw bytes are retained in the named nested ZIP records.',
        runtime_default_behavior_changed=False,new_opt_in_failure_behavior_implemented=True,
        actual_new_material_provider_wired=False,actual_material_source_budget_qualified_through_host=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        scope_limit='No production material provider, complete coupled new-law solve/commit, genuine new-law hydraulic rejection, phase/death/MB owner or production restart is qualified by this fixture. Dynamic pond input call sites are guarded in source but are not exercised by this fixed-flux native test.',
        next='Use this recoverable channel in the real bounded material provider with accepted state fixed, actual candidate macro stocks, validated node indices and reusable prefix. Count all evaluations and final same-state acceptance against one20000-work proposal budget; then qualify new-law hydraulic rejection/rollback/smaller retry and persistence before original application gates.')
    output=RECORD/'SCIENCE03_PROVIDER_FAILURE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for label,path in executables:add('native/'+label,path)
    for p in sorted(sources):
        if p.is_relative_to(REPO):add('native-source/'+p.relative_to(REPO).as_posix(),p)
    for name in ('run_science03_provider_failure.py','run_science03_supported_geometry_regression.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_MATERIAL_CANDIDATE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_PROVIDER_FAILURE_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_PROVIDER_FAILURE_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_provider_failure_qualification']=output.name
    status['science03']['native_provider_failure_preservation']=preservation.name
    status['stage']='NATIVE_ACTIVE_CANDIDATE_AND_RECOVERABLE_HOST_FAILURE_QUALIFIED_FULL_MATERIAL_PROVIDER_OPEN'
    status['current_hypothesis']='Active candidate composition and actual flux are qualified separately. The real Richards host now has an opt-in recoverable source-failure channel, with unchanged old provider slots/defaults. Four controlled native failures per optimization return retry; accepted base and direct halfdt retry are exact, and preceding HeadCalc is a fatal negative control. Healthy hydraulic bits and existing geometry regression remain exact. The actual bounded material provider and new-law coupled solve/commit remain open; day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Opt-in fallible storage-provider subtype and immediate native HeadCalc refusal checks; existing base/storage slots and default behavior retained.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','controlled_native_failures_per_optimization','independent_healthy_inventory_cm','maximum_build_and_route_seconds')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
