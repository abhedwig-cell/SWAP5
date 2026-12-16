"""Immutable genuine predecessor admission and newly qualified root evidence."""
import copy
import hashlib
import io
import json
import zipfile
from tests.nomacro_science53.current_scope import BASE,SCI,blob,git,tree

H=lambda b:hashlib.sha256(b).hexdigest()
CODE='b182e1ae8085b53a177b86812284b964d6b0be7b'
META='f74da47ad42cc55762247350566f862cfd883db8'
DATA='fc7afadb7bacb138e2c51d27c3c1cdff8c93910e'
PATH='integration/nomacro-science53/RAW/SCIENCE53_NATIVE_REPAIR_RAW_V1.zip'
SHA='f8da2965e5337eb7e4b901b1d285d364360d7835b163cabc89d48c6de4494652'
READER='efb9f017f95f596df89510e9f66706b027d81be8'


def ordinary(ref,path,pin):
    raw=blob(ref,path);assert H(raw)==pin
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    m=json.loads(z.read('MANIFEST.json'))
    for name,p in m['files'].items():
        b=z.read(name);assert len(b)==p['bytes'] and H(b)==p['sha256']
    return z,m


def predecessor():
    code,cm=ordinary(CODE,'integration/nomacro-energy52/AUDIT/ENERGY52_CODE_ADMISSION_RAW_V1.zip',
        'c3dd95b98211cf9666b1594a246c4086a5bd01a6a955d0f436dd06ecc395e6f7')
    meta,mm=ordinary(META,'integration/nomacro-energy52/AUDIT/ENERGY52_METADATA_SCOPE_V1.zip',
        '281349f71a31c186106d7d7f3fae2c0fa490d76742a2c3abbb2fe7c0b817b9de')
    a=cm['actual_admission'];ma=mm['actual_metadata']
    assert a['M']==ma['P']==mm['original_admitted_code_M']
    assert ma['M']==BASE and mm['code_custody_data']==CODE
    reports=[];scopes=[]
    for label in ['C','S','M']:
        actor=a[label]
        assert git('rev-parse',actor+'^{tree}').decode().strip()==a['actual_tree']
        assert code.read('actors/'+label+'.commit')==git('cat-file','commit',actor)
        r=json.loads(code.read('actors/'+label+'.json'))
        assert r['actual_head']==r['scope']['actual_head']==actor
        assert r['actual_tree']==a['actual_tree']
        n=copy.deepcopy(r);n.pop('actual_head');n['scope'].pop('actual_head');reports.append(n)
        actor=ma[label]
        assert git('rev-parse',actor+'^{tree}').decode().strip()==ma['actual_tree']
        assert meta.read('METADATA_'+label+'.commit')==git('cat-file','commit',actor)
        r=json.loads(meta.read('METADATA_ACTUAL_'+label+'.json'))
        assert r['actual_metadata_head']==actor and r['admitted_code_M']==a['M']
        r.pop('actual_metadata_head');scopes.append(r)
    assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
    for actors in [a,ma]:
        for label in ['S','M']:
            assert git('show','-s','--format=%P',actors[label]).decode().split()==[actors['P'],actors['C']]
        assert actors['premerge_guard_observed_zero_exit_before_separate_merge_call']
    changed=set(git('diff','--name-only',a['M'],BASE).decode().splitlines())
    assert changed=={'integration/nomacro-energy52/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
    for label,name in [('S','PR_SOURCE_HTTP.zip'),('M','CANONICAL_SOURCE_HTTP.zip')]:
        z=zipfile.ZipFile(io.BytesIO(code.read('audit/'+name)));assert z.testzip() is None
        paths=[p for p in z.namelist() if p.endswith('nomacro-energy52.json')];assert len(paths)==1
        assert json.loads(z.read(paths[0]))==json.loads(code.read('actors/'+label+'.json'))
    assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5
    return dict(status='ACTUAL_CLOSED_E52_GENUINE_CODE_AND_FOUR_METADATA_C_S_M_ORIGINAL_HTTP_EXACT',
        code_data=CODE,metadata_data=META,
        code_actors={k:a[k] for k in ['P','C','S','M','actual_tree']},
        metadata_actors={k:ma[k] for k in ['P','C','S','M','actual_tree']},
        retained_actual_M_report_sha256=H(code.read('actors/M.json')),
        all_prior_capabilities_preserved_by_original_actual_source_report=True,
        old_closed_owner_executed=False,old_owner_HEAD_projected=False,
        cancelled_jobs_not_new_scientific_PASS=True,compiler_executions=0,model_executions=0)


def native_science():
    raw=blob(DATA,PATH);assert H(raw)==SHA
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    mf=json.loads(z.read('MANIFEST.json'))['files']
    def read(name):
        p=mf[name];b=z.read(p['member'])
        assert len(b)==p['bytes'] and H(b)==p['sha256'];return b
    for name in mf:read(name)
    prefix='science53-original-native-http-v1/'
    report_body=read(prefix+'INDEPENDENT_NATIVE_V1.json');report=json.loads(report_body)
    assert report['actual_scientific_actor']==SCI and report['actual_reader_source']==READER
    assert report['original_run_id']==48503857933 and report['bounded_native_four_contexts_qualified']
    assert not report['downloaded_binaries_executed'] and not report['bulk_extraction']
    assert report['compiler_executions']==report['model_executions']==report['excluded_pair_actual_selections']==0
    api=json.loads(read(prefix+'ARTIFACTS_API.json'))['artifacts']
    jobs=json.loads(read(prefix+'JOBS_FINAL_API.json'))['jobs']
    assert len(api)==len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
    contexts=[]
    for a in api:
        r=next(r for r in report['contexts'] if r['artifact_id']==a['id'])
        body=read(prefix+str(a['id'])+'.zip')
        assert H(body)==r['original_HTTP_sha256']==a['digest'][7:]
        assert len(body)==a['size_in_bytes']==r['original_HTTP_bytes']
        assert a['workflow_run']['head_sha']==SCI and a['workflow_run']['id']==48503857933
        with zipfile.ZipFile(io.BytesIO(body)) as inner:
            assert inner.testzip() is None
            names={n for n in inner.namelist() if not n.endswith('/')}
            assert names==set(r['all_original_HTTP_member_pins'])
            for name,pin in r['all_original_HTTP_member_pins'].items():
                b=inner.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        for key in ['all_source_snapshots_exact','all_62_linked_original_objects_exact',
                    'literal_original_head_numerical_body_after_observer_inverse',
                    'all_four_actual_compile_link_calls_exact','root_guard_observed_image_exact',
                    'clean_direct_retry_exact','unsupported_policy_and_dirty_state_refusals_inert']:
            assert r[key],key
        assert r['successful_original_HeadCalc_calls']==2 and r['accepted_model_intervals']==0
        contexts.append({k:r[k] for k in ['artifact_id','artifact_name','original_HTTP_sha256',
            'compiler_sha256','optimization','host','retry_and_direct_sha256']})
    assert {(c['host'],c['optimization']) for c in contexts}=={(h,o) for h in ['Windows','Ubuntu'] for o in ['O0','O2']}
    return dict(status='BOUNDED_ORIGINAL_FEDDES_ROOT_REVALIDATION_REAL_REFUSAL_AND_CLEAN_DIRECT_RETRY_NATIVE4_QUALIFIED',
        scientific_actor=SCI,original_run_id=48503857933,raw_data=DATA,raw_path=PATH,
        raw_sha256=SHA,actual_independent_reader=READER,independent_report_sha256=H(report_body),
        contexts=contexts,unchanged_energy_campaigns_reexecuted=0,
        accepted_original_model_intervals=0,production_default_integrated=False,
        whole_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
