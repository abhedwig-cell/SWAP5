"""Original failed PR and two genuine data-only reader hosts; no role rewrite."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,io,json,math,subprocess,zipfile
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
DATA='51ba597bfaecbe376c602cb89e7e19cfa037b7fa'
D='2eda4c473dfe3f7aa12c5802274c95b07cee6328'
C1='bc307ba9b57098faf7a010fecfff002dd380b9d6'
S1='5943566dad724923094192eab85e7df6e6c0e8de'
H=lambda raw:hashlib.sha256(raw).hexdigest()

def audit(proof=None):
    proof=proof or GitArchiveSource(R,DATA)
    with ExitStack() as stack:
        store=Archive(proof,'TILLAGE51_FIRST_PR_FAILURE_AND_DUAL_HOST_READER_CORRECTION_RAW_V1',stack)
        assert store.record['sha256']=='4c028cca0487431bddd57a4a3231c433b93a2e18dcef2301e938ced78e83a6ef'
        load=lambda name:json.loads(store.get(name))
        run=load('TILLAGE51_READER_TERMINAL_RUN_ORIGINAL_API_V1.json')
        jobs=load('TILLAGE51_READER_TERMINAL_JOBS_ORIGINAL_API_V1.json')
        assert run['head_sha']==D and run['id']==47125701691 and run['conclusion']=='success' and run['status']=='completed'
        assert run['path']=='.github/workflows/nomacro-tillage51-reader.yml'
        assert jobs['total_count']==len(jobs['jobs'])==1
        job=jobs['jobs'][0];assert job['id']==144321363697 and job['head_sha']==D and job['conclusion']=='success'
        log=store.get('TILLAGE51_READER_JOB_144321363697_ORIGINAL_HTTP_V1.log')
        transport=load('TILLAGE51_READER_JOB_144321363697_ORIGINAL_HTTP_V1.json')
        assert H(log)==transport['sha256'] and len(log)==transport['bytes'] and D.encode() in log
        assert transport['original_HTTP_log_bytes_claimed'] and not transport['decoded_text_normalized']
        artifact=load('TILLAGE51_READER_CORRECTION_ORIGINAL_ARTIFACT_V1.json')
        raw=store.get(artifact['archive']);assert H(raw)==artifact['sha256']=='e225ee108e132e8bac8f2b88ce02ac7c02b682474a6a26f2fa86b09fadad77cb'
        api_raw=store.get('TILLAGE51_READER_TERMINAL_ARTIFACTS_ORIGINAL_API_V1.json');api=json.loads(api_raw)
        item=next(v for v in api['artifacts'] if v['id']==artifact['artifact_id'])
        assert item['id']==15733725640 and item['digest']=='sha256:'+H(raw) and item['size_in_bytes']==len(raw)
        assert artifact['original_API_index_sha256']==H(api_raw) and item['workflow_run']['head_sha']==D
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None and set(z.namelist())==set(artifact['members'])
            for name,m in artifact['members'].items():assert H(z.read(name))==m['sha256'] and len(z.read(name))==m['bytes']
            linux=json.loads(z.read('RESULT.json'));assert z.read('actual-source.txt').decode().strip()==D
        windows=load('actual-Windows-reader/RESULT.json')
        method=subprocess.check_output(['git','show',D+':tests/nomacro_drainage/active_tillage51_reader_portability.py'],cwd=R)
        diagnostics=[]
        for label,q in [('Windows',windows),('Ubuntu',linux)]:
            assert q['actual_observer_source']==D and q['unchanged_program_source']==C1
            assert q['status']=='ALL_THIRTY_TWO_EXISTING_WINDOWS_UBUNTU_NATIVE_PUBLIC_THERMAL_STREAMS_READ_BACK_WITH_UNCHANGED_LIMITS_PASS_NOT_ADMITTED'
            assert q['model_executions']==q['compiler_executions']==q['old_qualified_full_periods_reexecuted']==0
            assert q['actual_method_sha256'] in (H(method),H(method.replace(b'\n',b'\r\n')))
            assert q['only_Git_subprocesses'] and all(Path(c[0]).name in ('git','git.exe') for c in q['only_Git_subprocesses'])
            assert len(q['Windows']['contexts'])==len(q['Ubuntu']['contexts'])==16
            for family in ['Windows','Ubuntu']:
                for c in q[family]['contexts']:
                    for d in c['temperature_diagnostic_reporting']:
                        assert d['unchanged_per_node_acceptance_bound']==1e-12
                        assert all(math.isfinite(v) and 0<=v<=1e-12 for v in [d['original_report'],d['independently_recomputed']])
                        if d['original_report']!=d['independently_recomputed']:diagnostics.append(dict(observer=label,family=family,case=c['case'],**d))
        assert diagnostics
        failed=load('TILLAGE51_PR1_FINAL_SUCCESS_JOB_144311938420_ORIGINAL_API_V1.json')
        assert failed['head_sha']==C1 and failed['conclusion']=='failure' and failed['run_id']==47122723811
        failed_log=store.get('original-first-PR-HTTP/144311938420.log')
        failed_transport=load('original-first-PR-HTTP/144311938420.json')
        assert H(failed_log)==failed_transport['sha256'] and S1.encode() in failed_log
        assert b'assert strip(temperature)==strip(c[\'temperature\'])' in failed_log and b'AssertionError' in failed_log
        assert not subprocess.check_output(['git','diff','--name-only',C1,D,'--','app','src','tools','reference'],cwd=R)
        for path in ['tests/nomacro_drainage/active_tillage51_cohort_archive_science.py','tests/nomacro_drainage/active_tillage51_reader_portability.py']:
            assert subprocess.check_output(['git','show','HEAD:'+path],cwd=R)==subprocess.check_output(['git','show',D+':'+path],cwd=R)
        for name in store.names:store.get(name)
    return dict(status='GENUINE_FIRST_PR_FAILURE_AND_BOTH_HOSTS_CORRECTED_READ_ONLY_NATIVE_PUBLIC_TEMPERATURE_AUDITS_PASS',actual_reader_source=D,actual_reader_run=47125701691,original_failed_candidate=C1,original_failed_synthetic=S1,original_failed_job=144311938420,diagnostic_differences=diagnostics,unchanged_temperature_law_bound=1e-12,original_model_periods_reexecuted=0,compiler_executions=0,model_executions=0,failed_role_reclassified=False)
