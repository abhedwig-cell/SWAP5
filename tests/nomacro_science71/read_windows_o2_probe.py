"""Independent original-binary Windows O2 fragments, with original failure retained."""
import argparse,contextlib,io,json,sys,zipfile
from pathlib import Path,PurePosixPath,PureWindowsPath
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science71.joint_payload71 import evaluate
ACTOR='f4c6786f41b4670214bb839b65711b972d81021a';COMPILED='d005c07054d30cfbd0e611b1441ca50769e965d4'

def main(cache,output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    runs=json.loads((cache/'ORIGINAL_PROBE_RUNS71.json').read_bytes())['workflow_runs'];jobs=json.loads((cache/'ORIGINAL_PROBE_JOBS71.json').read_bytes())['jobs'];artifacts=json.loads((cache/'ORIGINAL_PROBE_ARTIFACTS71.json').read_bytes())['artifacts']
    assert len(runs)==len(jobs)==len(artifacts)==1
    run=runs[0];job=jobs[0];artifact=artifacts[0]
    assert run['id']==48820188136 and run['head_sha']==ACTOR and run['status']=='completed' and run['conclusion']=='success'
    assert job['run_id']==run['id'] and job['conclusion']=='success' and job['name']=='original-windows-o2'
    assert artifact['id']==16542765223 and artifact['workflow_run']['head_sha']==ACTOR and not artifact['expired']
    raw=(cache/(str(artifact['id'])+'.zip')).read_bytes();assert len(raw)==artifact['size_in_bytes'] and H(raw)==artifact['digest'][7:]
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    result=json.loads(z.read('PROBE_RESULT71.json'))
    assert result['actual_execution_actor']==ACTOR and result['actual_compilation_actor']==COMPILED
    assert result['compiler_identity_matches'] and result['compiler_executions']==result['link_executions']==0
    assert result['all_original_program_bytes_unchanged'] and result['original_stack_reserve_bytes']==2097152
    assert result['original_CI_failure_still_failure'] and not result['corrective_physical_qualification'] and not result['original_SIGSEGV_reproduced']
    pin=result['original_raw_custody'];first=git('show',pin['data']+':'+pin['path']);assert H(first)==pin['sha256']
    original=zipfile.ZipFile(io.BytesIO(zipfile.ZipFile(io.BytesIO(first)).read('artifacts/16538677813.zip')))
    build=json.loads(original.read('joint/BUILD.json'));assert build['actual_source']==COMPILED and build['status']=='FAILED_model_N4'
    assert build['events'][-1]['kind']=='model_N4' and build['events'][-1]['returncode']!=0
    assert next(e for e in build['events'] if e['kind']=='model_N2')['returncode']==0
    assert b'Program received signal SIGSEGV' in original.read('joint/model_N4.stderr')
    program=original.read('joint/joint_surface71.exe');assert H(program)==build['executable_sha256']==result['original_executable_sha256']
    fixture=original.read('joint/ACTUAL_WATER_INPUT.txt');assert H(fixture)==result['original_fixture_sha256']
    custody=json.loads(original.read('joint/WATER_INPUT_CUSTODY.json'));assert custody['input_sha256']==H(fixture)
    for path,body in blobs(COMPILED,build['model_source_sha256']).items():assert H(body)==build['model_source_sha256'][path]
    for path,body in blobs(actual,build['model_source_sha256']).items():assert H(body)==build['model_source_sha256'][path]
    for path in build['model_source_sha256']:assert H(z.read('SOURCE_SNAPSHOT/'+path))==build['model_source_sha256'][path]
    assert len(result['events'])==3;rows=[];frames=[];runtime=[]
    for event in result['events']:
        i=event['attempt'];prefix='attempt_'+str(i)+'/'
        assert event['returncode']==0 and not event['censored_timeout'] and event['complete_marker']=='COMPLETE 6 6 6 6'
        assert event['source_program_sha256']==H(program) and event['fixture_sha256']==H(fixture)
        assert z.read(prefix+'joint_surface71.exe')==program and not z.read(prefix+'model.stderr')
        body=z.read(prefix+'model.stdout');assert body.startswith(original.read('joint/model_N4.stdout')) and event['original_failed_stdout_prefix_exact']
        modules=event['actual_runtime_modules'];assert modules['available']
        needed=['libgfortran-5.dll','libgcc_s_seh-1.dll','libquadmath-0.dll','libwinpthread-1.dll']
        for name in needed:
            assert name in modules['modules'] and PureWindowsPath(modules['modules'][name]['path']).parent==PureWindowsPath(result['compiler']).parent
            assert len(modules['modules'][name]['sha256'])==64
        runtime.append({name:modules['modules'][name]['sha256'] for name in needed})
        with contextlib.redirect_stdout(io.StringIO()):read=evaluate({2:original.read('joint/model_N2.stdout'),4:body},custody)
        assert len(read['rows'])==12 and read['actual_headcalc_calls']==48
        rows.append(dict(attempt=i,actual_N2_execution_actor=COMPILED,actual_N4_execution_actor=ACTOR,actual_compilation_actor=COMPILED,original_N2_process_terminal_success=True,actual_N4_process_terminal_success=True,read=read))
        frames.append([line for line in body.decode().splitlines() if line.startswith(('BEFORE ','ACCEPTED '))])
    assert all(f==frames[0] for f in frames) and len(frames[0])==12 and all(m==runtime[0] for m in runtime)
    summary=dict(status='ORIGINAL_WINDOWS_O2_COMPLETED_N2_AND_THREE_N4_PROBE_COMPONENTS_INDEPENDENTLY_READ_FAILURE_NOT_RECLASSIFIED',actual_reader=actual,actual_execution_actor=ACTOR,actual_compilation_actor=COMPILED,actual_original_N2_execution_actor=COMPILED,original_matrix_failed_run=48815393844,actual_probe_run=run['id'],original_artifact=16538677813,probe_artifact=artifact,original_program_sha256=H(program),compiler_sha256=result['compiler_sha256'],unchanged_original_program_and_fixture=True,actual_completed_original_N2_cases=6,actual_completed_N4_probe_cases=18,actual_completed_distinct_physical_cases=12,actual_headcalc_calls_deduplicated=96,actual_forged_joint_frame_refusals_deduplicated=120,actual_successful_N4_processes=3,logical_combined_independent_reads=3,actual_runtime_DLL_sha256=runtime[0],all_GNU_runtime_DLLs_from_actual_compiler_directory=True,original_first_attempt_DLL_equality='UNKNOWN_NOT_RECORDED',all_N4_full_native_frames_exact_between_repetitions=True,original_failed_stdout_prefix_exact_in_all_repetitions=True,maxima={k:max(r['read']['maxima'][k] for r in rows) for k in rows[0]['read']['maxima']},rows=rows,bounded_completed_Windows_O2_joint_component_evidence_qualified=True,original_matrix_SIGSEGV_still_failure=True,original_failure_cause='UNRESOLVED_NOT_REPRODUCED',runtime_robustness_qualified=False,automatic_corrective_physical_qualification=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,universal_private_rollback_qualified=False,reader_compiler_executions=0,reader_model_executions=0,excluded_pair_actual_selections=0)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k not in ['rows','probe_artifact']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.cache,a.output)
