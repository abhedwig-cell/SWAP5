"""Immutable genuine predecessor admission and newly qualified root evidence."""
import copy
import hashlib
import io
import json
import zipfile
from tests.nomacro_science54.current_scope import BASE,SCI,blob,git,tree

H=lambda b:hashlib.sha256(b).hexdigest()
LEGACY_BASE='5ca5a454483a906f0616bac389a0f50e91895a28'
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
    assert ma['M']==LEGACY_BASE and mm['code_custody_data']==CODE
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
    changed=set(git('diff','--name-only',a['M'],LEGACY_BASE).decode().splitlines())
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
            assert sources==set(git('diff','--name-only',LEGACY_BASE,SCI).decode().splitlines())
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


def parallel_admission():
    """Preserve actual accepted ZERO10, without executing its closed owner."""
    data='4d8b773e6c7b82dc194c2d8b9bf0473e3cf8cc80'
    path='integration/macro-zero10/ADMISSION_003.zip'
    pin='648a144ff13f1b6fa9969151f7486fa394db90a6ff0c4bafffcd48fce0668dfe'
    raw=blob(data,path);assert H(raw)==pin
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    manifest=json.loads(z.read('manifest.json'))
    for row in manifest['files']:
        body=z.read(row['path']);assert len(body)==row['bytes'] and H(body)==row['sha256']
    assert manifest['implementation_PR']==1983
    assert manifest['C']=='02af36148c418631abaf3dff953a5196a2541041'
    assert manifest['S']=='394348f16678e1729dddfcecae771a3fea68aa87'
    assert manifest['M']=='5fbe8c283deb179e20ed4efa021be5fef1e824cd'
    reports=[]
    for label,name,commit_name in [('C','C2_CURRENT.json','C2_COMMIT.bin'),
                                  ('S','S2_CURRENT.json','S2_API.commit'),
                                  ('M','M_CURRENT.json','M_API.commit')]:
        actor=manifest[label];report=json.loads(z.read(name))
        assert report['actual_head']==report['source']['actual_head']==actor
        assert report['actual_tree']==git('rev-parse',actor+'^{tree}').decode().strip()
        assert z.read(commit_name)==git('cat-file','commit',actor)
        normalized=copy.deepcopy(report);normalized.pop('actual_head');normalized['source'].pop('actual_head')
        reports.append(normalized)
    assert reports[0]==reports[1]==reports[2]
    for name in ('C2_FCI_ARTIFACT.zip','M_FCI_ARTIFACT.zip'):
        with zipfile.ZipFile(io.BytesIO(z.read(name))) as inner:
            assert inner.testzip() is None
            names=[n for n in inner.namelist() if n.endswith('macro-zero10.json')]
            assert len(names)==1
            report=json.loads(inner.read(names[0]));assert report['native_calls']==report['compiler_calls']==0
            assert report['SOURCE_BOUND_FIRST_WINDOW_ZERO_UPTAKE_QUALIFIED']
            assert not report['FULL_SEASONAL_CROP_MAPPING'] and not report['SECOND_AUTHENTIC_FIELD_QUALIFIED']
    changes=set(git('diff','--name-only',manifest['M'],BASE).decode().splitlines())
    assert changes=={'docs/science/MACRO_V5_ACTIVE_CROP09.md','docs/status-a/CURRENT_ARCHITECTURE.md',
        'docs/status-a/CURRENT_STATUS.md','docs/status-a/TRACEABILITY.md',
        'integration/macro-zero10/ADMISSION_CUSTODY.json','integration/macro-zero10/COVERAGE.md',
        'integration/macro-zero10/RECOVERY.md','integration/macro-zero10/STATUS.json'}
    rawdata='79461f393789cde840dc981792d165caf1664f43'
    rawpath='integration/macro-zero10/RAW_002.zip'
    rawpin='06f5b7bc3ba3db18c0a23e327b2a7eda51b86366a6b12c816eee3ea50df78194'
    body=blob(rawdata,rawpath);assert H(body)==rawpin
    with zipfile.ZipFile(io.BytesIO(body)) as original:
        assert original.testzip() is None
        m=json.loads(original.read('manifest.json'));seen={}
        for row in m['files']+m['source_bytes']:
            if row['member'] not in seen:
                b=original.read(row['member']);seen[row['member']]=(len(b),H(b))
            assert seen[row['member']]==(row['bytes'],row['sha256'])
        assert len(m['files'])==605 and len(m['source_bytes'])==3600 and len(seen)==776
    science=reports[2]['science']
    assert science['data_commit']==rawdata and science['archive_sha256']==rawpin
    assert science['four_host_optimization_native_images_exact'] and science['all_own_restarts_exact']
    assert not science['field_qualified'] and not science['seasonal_qualified']
    assert science['native_calls']==science['compiler_calls']==0
    return dict(status='ACTUAL_CLOSED_ZERO10_CODE_C_S_M_ORIGINAL_HTTP_AND_ALL_RAW_SOURCE_ROLES_PRESERVED',
        current_canonical_baseline=BASE,admission_data=data,admission_path=path,admission_sha256=pin,
        actual_code_actors={k:manifest[k]for k in ('C','S','M')},
        original_raw_data=rawdata,original_raw_path=rawpath,original_raw_sha256=rawpin,
        all_605_raw_and_3600_source_roles_preserved=True,
        all_actual_code_reports_equal=True,only_eight_observed_metadata_and_docs_changes_after_code_M=True,
        source_bound_first_window_zero_uptake_qualified=True,
        full_seasonal_crop_mapping=False,second_authentic_field_qualified=False,
        old_closed_owner_executed=False,old_owner_HEAD_projected=False,
        native_calls=0,compiler_calls=0)

