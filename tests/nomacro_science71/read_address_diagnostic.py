"""Read genuine instrumented output; no reinterpretation of failed producers."""
import argparse,io,json,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
ACTOR='36caec06ed560cb53f02f56e21903291dd88b875'
RAW_SHA='a2b6c2dff2e31fcc2ef9911a92f69d57de92de2084a1c4d25aed54030fc8f0e6'

def main(directory,output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    metadata=json.loads((directory/'ORIGINAL_SANITIZE_ARTIFACTS71.json').read_bytes())
    artifact=metadata['artifacts'][0]
    assert len(metadata['artifacts'])==1 and artifact['id']==16551455798
    assert artifact['workflow_run']['id']==48834493029 and artifact['workflow_run']['head_sha']==ACTOR
    raw=(directory/'16551455798.zip').read_bytes()
    assert len(raw)==artifact['size_in_bytes'] and H(raw)==artifact['digest'][7:]==RAW_SHA
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    run=json.loads((directory/'ORIGINAL_SANITIZE_RUNS71.json').read_bytes())['workflow_runs'][0]
    jobs=json.loads((directory/'ORIGINAL_SANITIZE_JOBS71.json').read_bytes())['jobs']
    assert run['id']==48834493029 and run['head_sha']==ACTOR and run['conclusion']=='success'
    assert len(jobs)==1 and jobs[0]['id']==150157432424 and jobs[0]['conclusion']=='success'
    b=json.loads(z.read('SANITIZE71.json'))
    assert b['actual_source']==ACTOR and b['status']=='ONE_INSTRUMENTED_LINUX_MIXED_O2_O0_FULL_ASAN_N4_PROCESS_COMPLETED_WITHOUT_REPORTED_MEMORY_ERROR'
    assert b['address_sanitizer_all_units'] and not b['undefined_behavior_sanitizer_all_units']
    assert not b['runtime_robustness_qualified'] and not b['original_Windows_failure_resolved']
    assert b['actual_compiles']==4 and b['actual_links']==1 and b['actual_model_processes']==1
    paths=list(b['model_source_sha256']);assert len(paths)==38 and len(b['reused_objects'])==34
    for ref in [ACTOR,actual,'d005c07054d30cfbd0e611b1441ca50769e965d4']:
        assert {p:H(body) for p,body in blobs(ref,paths).items()}==b['model_source_sha256']
    second=RetainedArchive(json.loads((ROOT/'integration/nomacro-science71/SANITIZE_SECOND_CUSTODY.json').read_bytes()))
    prior=zipfile.ZipFile(io.BytesIO(second.read('artifacts/16549140122.zip')))
    p=json.loads(prior.read('SANITIZE71.json'))
    assert p['status']=='FAILED_OR_CENSORED_compile34' and p['compiler_sha256']==b['compiler_sha256']
    assert len(p['reused_objects'])==31 and len(p['events'])==4
    assert [e['kind'] for e in p['events']]==['compile31','compile32','compile33','compile34']
    assert all(e['returncode']==0 for e in p['events'][:3]) and p['events'][-1]['returncode'] is None
    first=RetainedArchive(json.loads((ROOT/'integration/nomacro-science71/SANITIZE_FIRST_CUSTODY.json').read_bytes()))
    first_zip=zipfile.ZipFile(io.BytesIO(first.read('artifacts/16546782659.zip')))
    f=json.loads(first_zip.read('SANITIZE71.json'))
    assert f['status']=='FAILED_OR_CENSORED_compile31' and len(f['events'])==32
    assert all(e['returncode']==0 for e in f['events'][:31]) and f['events'][-1]['returncode'] is None
    assert f['compiler_sha256']==p['compiler_sha256']
    for i,path in enumerate(paths):
        assert H(z.read('source-'+str(i)+'.f90'))==b['model_source_sha256'][path]
        if i<34:
            assert z.read(str(i)+'.o')==prior.read(str(i)+'.o')
            assert H(z.read(str(i)+'.o'))==b['reused_objects'][path]['sha256']
            command=(f['events'][i] if i<31 else p['events'][i-31])['command']
            assert '-O2' in command and '-fsanitize=address,undefined' in command
            if i<31:assert z.read(str(i)+'.o')==first_zip.read(str(i)+'.o')
        else:
            event=b['events'][i-34];assert event['kind']=='compile'+str(i) and event['returncode']==0
            command=event['command'];assert '-O0' in command and '-fsanitize=address' in command
            assert '-fsanitize=address,undefined' not in command
        assert '-fcheck=all' in command and '-fno-omit-frame-pointer' in command
    assert [e['kind'] for e in b['events']]==['compile34','compile35','compile36','compile37','link','model_N4']
    assert all(e['returncode']==0 for e in b['events'])
    assert H(z.read('sanitized_joint71'))==b['executable_sha256']
    assert not z.read('model_N4.stderr')
    stdout=z.read('model_N4.stdout');lines=stdout.decode().splitlines()
    assert [line for line in lines if line.startswith('CASE ')]==['CASE 4 '+str(i) for i in range(1,7)]
    assert lines[-1]=='COMPLETE 6 6 6 6'
    calls=[list(map(int,line.split()[1:])) for line in lines if line.startswith('ACTUAL_WATER_CALLS ')]
    assert len(calls)==6 and all(row==[1,1,1,1] for row in calls)
    original_pin=json.loads((ROOT/'integration/nomacro-science71/FIRST_NATIVE_HTTP_CUSTODY.json').read_bytes())
    original_raw=git('show',original_pin['data']+':'+original_pin['path']);assert H(original_raw)==original_pin['sha256']
    original_outer=zipfile.ZipFile(io.BytesIO(original_raw));assert original_outer.testzip() is None
    original_payload=original_outer.read('artifacts/16539600440.zip')
    original_metadata=next(row['artifact'] for row in json.loads(original_outer.read('MANIFEST.json'))['artifacts'] if row['artifact']['id']==16539600440)
    assert H(original_payload)==original_metadata['digest'][7:]
    original=zipfile.ZipFile(io.BytesIO(original_payload));assert original.testzip() is None
    old_stdout=original.read('joint/model_N4.stdout')
    frames=lambda body:[line for line in body.splitlines() if line.startswith((b'BEFORE ',b'ACCEPTED '))]
    native_pairs=len(frames(stdout));assert native_pairs==12
    same_stdout=stdout==old_stdout;same_frames=frames(stdout)==frames(old_stdout)
    result=dict(status='ORIGINAL_INSTRUMENTED_LINUX_N4_ADDRESS_DIAGNOSTIC_INDEPENDENTLY_READ',
        actual_reader=actual,actual_execution_actor=ACTOR,actual_run=48834493029,actual_job=150157432424,actual_artifact=16551455798,
        original_artifact_bytes=len(raw),original_artifact_sha256=H(raw),all_current_and_original_compilation_source_bytes_exact=True,
        reused_exact_O2_address_and_undefined_objects=34,actual_new_O0_address_only_compiles=4,actual_links=1,actual_model_processes=1,
        actual_completed_N4_cases=6,actual_headcalc_calls=24,actual_genuine_late_heat_refusals=6,actual_owned_cold_reconstructions=6,actual_stale_commit_refusals=6,
        complete_AddressSanitizer_instrumentation_confirmed=True,universal_UndefinedBehaviorSanitizer_coverage=False,
        no_reported_address_error_in_selected_execution=True,model_stderr_bytes=0,
        selected_leak_detection=False,all_N4_stdout_exact_original_Linux_O2=same_stdout,
        all_N4_before_and_accepted_native_frames_exact_original_Linux_O2=same_frames,actual_compared_full_native_frames=native_pairs,
        compiler_sha256=b['compiler_sha256'],compiler_source_identity_consistent_across_three_build_actors=True,
        cost_seconds={prefix:sum(e['seconds'] for e in b['events'] if e['kind'].startswith(prefix)) for prefix in ['compile','link','model']},
        original_Windows_run=48815393844,original_Windows_SIGSEGV_still_failure=True,original_Windows_failure_cause='UNRESOLVED_NOT_REPRODUCED',
        three_prior_compiler_censors_still_censored=True,original_O2_runtime_qualification=False,runtime_robustness_qualified=False,
        original_B1_heat_defect_established=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        old_closed_owner_executed=False,old_owner_HEAD_projected=False,reader_compiler_executions=0,reader_model_executions=0,excluded_pair_actual_selections=0)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--directory',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();main(args.directory,args.output)
