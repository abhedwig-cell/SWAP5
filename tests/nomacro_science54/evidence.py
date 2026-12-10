"""Immutable genuine predecessor admission and newly qualified root evidence."""
import copy
import hashlib
import io
import json
import zipfile
from tests.nomacro_science54.current_scope import BASE,SCI,blob,git,tree

H=lambda b:hashlib.sha256(b).hexdigest()
CODE='84532cb68148c191015f85653927dd3f20483570'
META='c0d09d8fee99fe2400a56fda7c66e150a1665f42'



def ordinary(ref,path,pin):
    raw=blob(ref,path);assert H(raw)==pin
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    m=json.loads(z.read('MANIFEST.json'))
    for name,p in m['files'].items():
        b=z.read(name);assert len(b)==p['bytes'] and H(b)==p['sha256']
    return z,m


def predecessor():
    code,cm=ordinary(CODE,'integration/nomacro-science53/AUDIT/SCIENCE53_CODE_ADMISSION_RAW_V1.zip',
        '071fd9fd809331674bad223be2e49b16c589a485ed434265e0f00780f4056750')
    meta,mm=ordinary(META,'integration/nomacro-science53/AUDIT/SCIENCE53_METADATA_SCOPE_V1.zip',
        '195de3ecf28bb490db015dd1b7fa6aae77d28811ff346772efb2cd859a9e77d6')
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
    assert changed=={'integration/nomacro-science53/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
    for label,name in [('S','PR_SOURCE_HTTP.zip'),('M','CANONICAL_SOURCE_HTTP.zip')]:
        z=zipfile.ZipFile(io.BytesIO(code.read('audit/'+name)));assert z.testzip() is None
        paths=[p for p in z.namelist() if p.endswith('nomacro-science53.json')];assert len(paths)==1
        assert json.loads(z.read(paths[0]))==json.loads(code.read('actors/'+label+'.json'))
    assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5
    return dict(status='ACTUAL_CLOSED_SCIENCE53_GENUINE_CODE_AND_FOUR_METADATA_C_S_M_ORIGINAL_HTTP_EXACT',
        code_data=CODE,metadata_data=META,
        code_actors={k:a[k] for k in ['P','C','S','M','actual_tree']},
        metadata_actors={k:ma[k] for k in ['P','C','S','M','actual_tree']},
        retained_actual_M_report_sha256=H(code.read('actors/M.json')),
        all_prior_capabilities_preserved_by_original_actual_source_report=True,
        old_closed_owner_executed=False,old_owner_HEAD_projected=False,
        cancelled_jobs_not_new_scientific_PASS=True,compiler_executions=0,model_executions=0)


def native_science():
    """Immutable original native science, never a closed current-HEAD owner."""
    from tests.nomacro_science54.read import assess
    data='0e4349eb53d281b643ee886feb001b955d70140a'
    path='integration/nomacro-science54/RAW/SCIENCE54_NATIVE_MICRO_OXYGEN_PROTOCOL_RAW_V1.zip'
    pin='d42227789d8daee93e3fc25de0d0dccbb97e75f23138b26a3bec37bc62ed869a'
    reader='3789034ccd6d0e0dcff819b229d78441c3397610'
    raw=blob(data,path);assert H(raw)==pin
    archive=zipfile.ZipFile(io.BytesIO(raw));assert archive.testzip() is None
    manifest=json.loads(archive.read('MANIFEST.json'))
    assert manifest['actual_science_source']==SCI and manifest['actual_native_reader']==reader
    files=manifest['files']
    def read(name):
        row=files[name];body=archive.read(row['member'])
        assert len(body)==row['bytes'] and H(body)==row['sha256'],name
        return body
    for name in files:read(name)
    report_body=read('science54-original-private-state-audit-v1/INDEPENDENT_NATIVE_V1.json')
    report=json.loads(report_body)
    assert report['actual_science_source']==SCI and report['actual_reader_source']==reader
    assert report['actual_reader_sha256'] in (H(blob(reader,'tests/nomacro_science54/read_native.py')),
        H(blob(reader,'tests/nomacro_science54/read_native.py').replace(b'\n',b'\r\n')))
    assert report['original_run']==48520386791
    assert report['compiler_executions']==report['model_executions']==report['excluded_pair_actual_selections']==0
    for key in ('public_guard_qualified','whole_private_rollback_qualified','whole_SWAP_energy_qualified',
                'all_private_cache_and_descriptor_state_observed','canonical_admitted'):
        assert report[key] is False,key
    prefix='science54-original-native-http-v1/'
    artifacts=json.loads(read(prefix+'ARTIFACTS_API.json'))['artifacts']
    jobs=json.loads(read(prefix+'JOBS_FINAL_API.json'))['jobs']
    assert len(artifacts)==len(jobs)==4 and all(j['run_id']==48520386791 and j['status']=='completed' and j['conclusion']=='success' for j in jobs)
    contexts=[]
    for artifact in artifacts:
        row=next(r for r in report['contexts'] if r['artifact_id']==artifact['id'])
        raw=read(prefix+str(artifact['id'])+'.zip')
        assert H(raw)==row['artifact_sha256']==artifact['digest'][7:]
        assert len(raw)==row['artifact_bytes']==artifact['size_in_bytes']
        assert artifact['workflow_run']['head_sha']==SCI and artifact['workflow_run']['id']==48520386791
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            names={n for n in z.namelist() if not n.endswith('/')}
            for name in names:z.read(name)
            sources={n.removeprefix('SOURCE_SNAPSHOT/') for n in names if n.startswith('SOURCE_SNAPSHOT/')}
            assert sources==set(git('diff','--name-only',BASE,SCI).decode().splitlines())
            for name in sources:assert z.read('SOURCE_SNAPSHOT/'+name)==blob(SCI,name)
            build=json.loads(z.read('composition/BUILD.json'))
            result=json.loads(z.read('composition/RESULT.json'))
            assert build['actual_source']==build['actual_binary_source']==SCI
            assert result['actual_method_source']==result['actual_binary_source']==SCI
            assert build['inherited_original_O2_objects']==62 and build['optimization']==row['optimization']
            assert build['compiler_sha256']==row['compiler_sha256']
            keys=('accepted-origin','dirty-trial','original-refusal','caller-restored','root-revalidated',
                  'revalidated-retry','clean-direct-origin','clean-direct-result')
            images={k:z.read('composition/case/'+k+'.bin') for k in keys}
            assert assess({k:images[k]for k in keys[:5]},result)==row['changes']
            for name,body in images.items():assert result['snapshots'][name]==dict(bytes=len(body),sha256=H(body))
            assert images['clean-direct-origin']==images['accepted-origin']
            assert images['clean-direct-result']==images['revalidated-retry']!=images['accepted-origin']
            marker=z.read('composition/case/actual-retry.txt').decode().split()
            assert marker[0]=='F' and float(marker[2])==.01/3 and int(marker[3])==30
            marker=z.read('composition/case/actual-refusal.txt').decode().split()
            assert marker[0]=='T' and int(marker[1])==2 and int(marker[3])==1
        contexts.append({k:row[k]for k in ('artifact_id','artifact_sha256','host','optimization',
                                           'compiler_sha256','observed_image_bytes')})
    assert {(c['host'],c['optimization'])for c in contexts}=={(h,o)for h in ('windows-latest','ubuntu-latest')for o in ('O0','O2')}
    return dict(status='BOUNDED_ORIGINAL_MICRO_OXYGEN_REFUSAL_REVALIDATION_AND_DIRECT_RETRY_NATIVE4_QUALIFIED',
        scientific_actor=SCI,original_run_id=48520386791,raw_data=data,raw_path=path,raw_sha256=pin,
        actual_independent_reader=reader,original_independent_report_sha256=H(report_body),contexts=contexts,
        qualification='Explicit manufactured same-profile original RootExtraction2 protocol, not a public guard or universal private-state restoration',
        original_timecontrol_decrease_factor=3,original_retry_dt_day='.01/3',
        public_default_repair_integrated=False,unchanged_energy_campaigns_reexecuted=0,
        accepted_original_model_intervals=0,whole_private_rollback_qualified=False,
        whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)

