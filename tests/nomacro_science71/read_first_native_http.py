"""Read all original first-run components; preserve the failed joint job as failure."""
import argparse,contextlib,copy,io,json,sys,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science71.read_trajectory import main as trajectory_read
from tests.nomacro_science71.read_joint import main as joint_read
ACTOR='d005c07054d30cfbd0e611b1441ca50769e965d4';RUN=48815393844

def main(cache,output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    run=json.loads((cache/'ORIGINAL_RUNS71.json').read_bytes())['workflow_runs'];assert len(run)==1 and run[0]['id']==RUN
    assert run[0]['head_sha']==ACTOR and run[0]['status']=='completed' and run[0]['conclusion']=='failure'
    jobs=json.loads((cache/'ORIGINAL_JOBS71.json').read_bytes())['jobs'];artifacts=json.loads((cache/'ORIGINAL_ARTIFACTS71.json').read_bytes())['artifacts']
    assert len(jobs)==len(artifacts)==4 and sum(j['conclusion']=='success' for j in jobs)==3
    rows=[];hosts={};target=output.parent/'first-native-fresh-reads';target.mkdir(exist_ok=True)
    for artifact in artifacts:
        assert artifact['workflow_run']['id']==RUN and artifact['workflow_run']['head_sha']==ACTOR and not artifact['expired']
        name=artifact['name'];host='windows' if 'windows-latest' in name else 'ubuntu';opt='O0' if name.endswith('-O0') else 'O2'
        host_label='windows-latest' if host=='windows' else 'ubuntu-latest'
        job=next(j for j in jobs if j['name']==f'surface-energy ({host_label}, {opt})');assert job['run_id']==RUN and job['status']=='completed'
        raw=(cache/(str(artifact['id'])+'.zip')).read_bytes();assert len(raw)==artifact['size_in_bytes'] and H(raw)==artifact['digest'][7:]
        destination=cache/'materialized'/str(artifact['id']);destination.mkdir(parents=True,exist_ok=True);members={}
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            for entry in z.infolist():
                path=PurePosixPath(entry.filename);assert not path.is_absolute() and '..' not in path.parts and '\\' not in entry.filename and ':' not in entry.filename
                assert (entry.external_attr>>16)&0o170000!=0o120000
                if entry.is_dir():continue
                body=z.read(entry.filename);p=destination.joinpath(*path.parts);p.parent.mkdir(parents=True,exist_ok=True)
                if p.exists():assert p.read_bytes()==body
                else:p.write_bytes(body)
                assert p.read_bytes()==body;members[entry.filename]=dict(bytes=len(body),sha256=H(body))
        source=json.loads((destination/'SOURCE71.json').read_bytes());assert source['actual_source']==ACTOR and source['qualified_local_models_exact']
        for path,body in blobs(ACTOR,source['source_snapshot_sha256']).items():
            assert (destination/'SOURCE_SNAPSHOT'/path).read_bytes()==body and H(body)==source['source_snapshot_sha256'][path]
        build=json.loads((destination/'trajectory/BUILD.json').read_bytes());assert build['actual_source']==ACTOR and build['actual_compiles']==38 and build['actual_OS_processes']==4
        trfile=target/(str(artifact['id'])+'_TRAJECTORY_FRESH71.json')
        with contextlib.redirect_stdout(io.StringIO()):trajectory_read(destination/'trajectory',trfile)
        tr=json.loads(trfile.read_bytes());assert tr['actual_producer']==ACTOR and tr['actual_reader']==actual and tr['local_joint_multistep_process_cold_qualified']
        reports={'trajectory':tr}
        if job['conclusion']=='success':
            published=json.loads((destination/'RESULT_NATIVE71.json').read_bytes());assert published['actual_source']==ACTOR and published['actual_headcalc_calls']==86
            jrfile=target/(str(artifact['id'])+'_JOINT_FRESH71.json')
            with contextlib.redirect_stdout(io.StringIO()):joint_read(destination/'joint',jrfile)
            jr=json.loads(jrfile.read_bytes());assert jr['actual_producer']==ACTOR and jr['actual_reader']==actual and jr['local_joint_water_thermal_transaction_qualified'];reports['joint']=jr
            for kind,fresh in reports.items():
                original=json.loads((destination/('PRODUCER_'+kind.upper()+'_READ71.json')).read_bytes());a=copy.deepcopy(fresh);b=copy.deepcopy(original)
                assert a.pop('actual_reader')==actual and b.pop('actual_reader')==ACTOR and a==b
            role='ORIGINAL_SUCCESS_JOB_COMPONENTS_INDEPENDENTLY_READ'
        else:
            assert host=='windows' and opt=='O2' and job['conclusion']=='failure'
            failed=json.loads((destination/'joint/BUILD.json').read_bytes());assert failed['status']=='FAILED_model_N4'
            assert failed['events'][-1]['kind']=='model_N4' and failed['events'][-1]['returncode']!=0
            assert b'Program received signal SIGSEGV' in (destination/'joint/model_N4.stderr').read_bytes()
            assert not (destination/'RESULT_NATIVE71.json').exists()
            role='ORIGINAL_JOINT_N4_PROCESS_SIGSEGV_UNQUALIFIED; separate complete trajectory independently read'
        hosts.setdefault(host,{})[opt]=destination;rows.append(dict(artifact=artifact,job=job,original_role=role,reports=reports,actual_member_sha256=members))
    assert set(hosts)=={'windows','ubuntu'};pairs={}
    for host,variants in hosts.items():
        assert set(variants)=={'O0','O2'};count=0
        for n in [2,4]:
            for mode in ['hot','cold']:
                def frames(root):return [line for line in (root/f'trajectory/model_{mode}_N{n}.stdout').read_text().splitlines() if line.startswith(('BEFORE ','ACCEPTED '))]
                a=frames(variants['O0']);b=frames(variants['O2']);assert len(a)==len(b) and a==b;count+=len(a)
            assert (variants['O0']/f'trajectory/checkpoint_N{n}.bin').read_bytes()==(variants['O2']/f'trajectory/checkpoint_N{n}.bin').read_bytes()
        assert count==56;pairs[host]=count
    trajectory_reports=[r['reports']['trajectory'] for r in rows];joint_reports=[r['reports']['joint'] for r in rows if 'joint' in r['reports']]
    assert len(trajectory_reports)==4 and len(joint_reports)==3
    result=dict(status='FIRST_ORIGINAL_NATIVE_COMPONENTS_INDEPENDENTLY_READ_WITH_WINDOWS_O2_JOINT_FAILURE_RETAINED',actual_actor=ACTOR,actual_run=RUN,actual_reader=actual,original_jobs_success=3,original_jobs_failure=1,actual_original_trajectory_components_completed_and_independently_read=4,actual_original_joint_components_successfully_completed_and_independently_read=3,actual_trajectory_accepted_steps=112,actual_trajectory_headcalc_calls=152,actual_trajectory_OS_processes=16,actual_trajectory_full_hot_process_cold_pairs=48,actual_trajectory_O0_O2_full_native_word_pairs_by_host=pairs,actual_joint_accepted_cases_completed_components=36,actual_joint_forged_frame_refusals_completed_components=180,trajectory_maxima={k:max(r['maxima'][k] for r in trajectory_reports) for k in trajectory_reports[0]['maxima']},joint_maxima_completed_components={k:max(r['maxima'][k] for r in joint_reports) for k in joint_reports[0]['maxima']},routes=rows,native_four_bounded_trajectory_component_qualified=True,native_four_combined_joint_and_trajectory_qualified=False,native_four_qualified=False,original_Windows_O2_joint_SIGSEGV_remains_unqualified=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,universal_private_rollback_qualified=False,cross_host_native_equality_claimed=False,reader_model_executions=0,reader_compiler_executions=0,excluded_pair_actual_selections=0)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='routes'}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.cache,a.output)
