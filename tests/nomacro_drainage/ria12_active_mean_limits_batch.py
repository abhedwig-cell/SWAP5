"""One coherent original active-RIA cohort, reusing completed unchanged periods."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water'),str(R/'tools/solute'),str(R/'tests/nomacro_scheduled_subsurface')]
from ria12_active_science import observe
from implicit_ria12_noheat_transaction_science import observe as transactions_science
from ria12_active_state import selected
import experimental_project as e
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for name in ['reference-work','input-root','build-root','output','oracle']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--completed-profile-root',type=Path)
    p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    a.output.mkdir(exist_ok=True);assert a.build_root.is_dir()
    manifest=json.loads((a.input_root/'SOURCE.json').read_bytes());assert len(manifest['records'])==54
    target=a.output/'BATCH.json'
    q=json.loads(target.read_bytes()) if target.exists() else dict(status='RUNNING_ACTUAL_ACTIVE_RIA_COHERENT_BATCH_NOT_ADMITTED',actual_source=head,optimization=a.optimization,contexts=[],canonical_admission=False)
    assert q['actual_source']==head and q['optimization']==a.optimization
    started=time.perf_counter()
    def save():target.write_bytes((json.dumps(q,indent=2)+'\n').encode())
    def run(script,args,label):
        command=[sys.executable,'-B',str(R/'tests/nomacro_drainage'/script),*map(str,args)]
        with (a.output/(label+'.stdout.txt')).open('xb') as stdout,(a.output/(label+'.stderr.txt')).open('xb') as stderr:
            subprocess.run(command,cwd=R,check=True,stdout=stdout,stderr=stderr)
    save()
    try:
        for item in manifest['records']:
            case=item['case'];inputs=a.input_root/case;profile=a.output/'current'/case
            if a.completed_profile_root is not None:
                previous=a.completed_profile_root/case
                if (previous/'RESULT.json').exists():
                    assert not profile.exists(),'Do not replace an existing current profile'
                    profile=previous
            native=a.output/('native-'+case);tx=a.output/('transactions-'+case)
            for name,value in item['files'].items():assert SHA((inputs/name).read_bytes())==value['actual_sha256']
            project=e.load(inputs,original_output=True,time_step_policy=item['declared_time_policy']);domain=selected(project);assert domain
            prior=next((v for v in q['contexts'] if v['case']==case),None)
            if prior is not None:
                assert prior['status']=='ACTUAL_CURRENT_CONTEXT_COMPLETE_PASS' and (a.output/prior['report']).is_file()
                print('RETAINED_COMPLETE_ACTIVE_CONTEXT',a.optimization,case,flush=True);continue
            profile.parent.mkdir(exist_ok=True)
            if (profile/'RESULT.json').exists():
                prior_raw=(profile/'RESULT.json').read_bytes();runtime=json.loads(prior_raw)
                assert runtime['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED','Preserve and diagnose the actual existing failed context; do not replay it unchanged'
                assert runtime['optimization']==a.optimization and runtime['selected']==domain
                assert dict(runtime['input_inventory'])==dict(e.inventory(inputs)) and runtime['days']==35
                assert not git('diff','--name-only',runtime['actual_binary_producer_source'],head,'--','app','src','tools','reference')
                assert SHA((Path(runtime['build_root'])/'BUILD.json').read_bytes())==runtime['actual_BUILD_sha256']
                reused=dict(status='REUSED_REAL_COMPLETED_PERIOD_COMPLETE_PRODUCTION_SOURCE_UNCHANGED',actual_binary_producer=runtime['actual_binary_producer_source'],actual_trajectory_source=runtime['actual_source'],original_profile_sha256=SHA(prior_raw),new_compiler_executions=0,new_model_executions=0,old_BUILD_rebound=False)
            else:
                assert not (a.build_root/case).exists()
                run('implicit_ria12_runtime.py',['--input',inputs,'--reference-work',a.reference_work,'--build-root',a.build_root/case,'--output',profile,'--optimization',a.optimization,'--days',35,'--time-step-policy',item['declared_time_policy']],case+'-runtime')
                runtime=json.loads((profile/'RESULT.json').read_bytes());reused=None
            if (native/'RESULT.json').exists():
                value=json.loads((native/'RESULT.json').read_bytes())
                assert value['status']=='ACTUAL_ACTIVE_RIA_NATIVE_OWN_POSITIVE_ORIGINAL_READER_AND_REFUSALS_PASS_ZERO_MODEL_DAYS'
                assert value['actual_controller_raw_sha256']==SHA((R/'tests/nomacro_drainage/ria12_active_native_controls.py').read_bytes())
                assert value['actual_binary_producer_source']==runtime['actual_binary_producer_source']
            else:run('ria12_active_native_controls.py',['--profile',profile,'--reference-work',a.reference_work,'--oracle',a.oracle,'--output',native],case+'-native')
            if (tx/'RESULT.json').exists():
                value=json.loads((tx/'RESULT.json').read_bytes());assert value['status']=='ACTUAL_RIA12_DISCARD_REPLAY_ACCEPT_AND_RECOVERED_FOLLOWING_DAY_PASS'
                assert value['actual_controller_raw_sha256']==SHA((R/'tests/nomacro_drainage/implicit_ria12_transactions.py').read_bytes())
                assert value['actual_binary_producer_source']==runtime['actual_binary_producer_source']
            else:run('implicit_ria12_transactions.py',['--profile',profile,'--reference-work',a.reference_work,'--output',tx],case+'-transactions')
            rows,science=observe(profile,Path(runtime['build_root']),inputs)
            science['complete_transaction_native']=transactions_science(profile,tx)
            native_report=json.loads((native/'RESULT.json').read_bytes());assert native_report['original_reader_parameters_and_fixed_cache_exact']
            science['native_original_reader_and_compiled_refusals']=dict(refusals=len(native_report['refusals']),original_reader_dump_sha256=native_report['original_reader_dump_sha256'],actual_controller_source=native_report['actual_source'])
            report=case+'-INDEPENDENT.json';(a.output/report).write_bytes((json.dumps(science,indent=2)+'\n').encode())
            record=dict(status='ACTUAL_CURRENT_CONTEXT_COMPLETE_PASS',case=case,role=item['role'],family=item['family'],mean=item['mean'],implicit=item['implicit'],HeatOn=item['HeatOn'],VaporCond=item['VaporCond'],time_step_policy=item['declared_time_policy'],actual_binary_producer=runtime['actual_binary_producer_source'],actual_trajectory_observer=runtime['actual_source'],actual_science_observer=science['actual_science_observer'],compiled_native_refusals=len(native_report['refusals']),report=report,original_runtime_profile=str(profile),completed_period_reuse=reused)
            q['contexts'].append(record);save()
            assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
            print('ACTUAL_ACTIVE_RIA_FULL35_NATIVE_COLD_PUBLIC_PASS',a.optimization,case,len(q['contexts']),flush=True)
        assert len(q['contexts'])==54
        assert sum(v['role']=='existing-mean6-requalification' for v in q['contexts'])==30
        assert sum(v['role']=='new-representative-mean-composition' for v in q['contexts'])==24
        q.update(status='FIFTY_FOUR_ACTUAL_ACTIVE_RIA_MEAN_LIMITS_FULL35_NATIVE_COLD_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED',primary_days=1890,exact_cold_windows=162,native_own_positives=54,compiled_native_refusals=sum(v['compiled_native_refusals'] for v in q['contexts']),public_transactions=54,original_reader_parameter_and_fixed_cache_positive_comparisons=54,functional_completeness='PARTIAL',scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',RC3_changed=False)
    except Exception as error:q.update(status='FAILED_ACTUAL_ACTIVE_RIA_COHERENT_BATCH_NOT_QUALIFIED',error=repr(error));raise
    finally:q['seconds_this_observer']=time.perf_counter()-started;save()
    print(q['status'],a.optimization,q['seconds_this_observer'],flush=True)


if __name__=='__main__':main()
