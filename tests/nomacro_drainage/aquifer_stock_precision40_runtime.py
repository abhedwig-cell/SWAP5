"""Explicit strict-polish AQ29 physical/native/cold composition; original input bytes."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m,own
from implicit_ria12_state import selected
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for name in ['input','reference-work','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--days',type=int,choices=[2,5,35],default=2)
    p.add_argument('--time-step-policy',choices=['original-adaptive-day-seed-v1','original-adaptive-event-closure-v1'],default='original-adaptive-day-seed-v1')
    p.add_argument('--water-polish-policy',choices=['ria12-aquifer-original-array-stock-projection-precision-v1'],default='ria12-aquifer-original-array-stock-projection-precision-v1')
    p.add_argument('--reuse-build-from-profile',type=Path);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--','app','src','tools','tests','reference')
    project=m.e.load(a.input,original_output=True,time_step_policy=a.time_step_policy,water_polish_policy=a.water_polish_policy)
    item=selected(project);assert item and item['models']==[12,12]
    a.output.mkdir();bundle=a.build_root/'bundle'
    q=dict(original_V3_source='efe54107a920d83d94690126c2853491b07d0a43',precision_reference_source='4eeeeea4bcae6376b821de2727030a593bf25304',old_SOURCE_BUILD_or_native_binding_reused=False,status='RUNNING_ACTUAL_IMPLICIT_RIA12_COMPOSITION_NOT_QUALIFIED',actual_source=head,case=a.input.name,optimization=a.optimization,days=a.days,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(bundle),selected=item,time_step_policy=project.time_step_policy,water_polish_policy=project.water_polish_policy,canonical_admission=False)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    started=time.perf_counter();save()
    try:
        if a.reuse_build_from_profile:
            prior_raw=(a.reuse_build_from_profile/'RESULT.json').read_bytes();prior=json.loads(prior_raw)
            assert prior['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
            assert prior['optimization']==a.optimization and Path(prior['build_root']).resolve()==bundle.resolve()
            assert dict(prior['input_inventory'])==dict(q['input_inventory']) and prior['selected']==item
            producer=prior.get('actual_binary_producer_source',prior['actual_source'])
            assert not git('diff','--name-only',producer,head,'--','app','src','tools','reference')
            assert SHA((bundle/'BUILD.json').read_bytes())==prior['actual_BUILD_sha256']
            q.update(actual_binary_producer_source=producer,build=dict(mode='EXACT_EXISTING_BINARY_UNCHANGED_COMPLETE_PRODUCTION_SOURCE',prior_profile=str(a.reuse_build_from_profile),prior_profile_sha256=SHA(prior_raw),compiler_executions=0,BUILD_identity_rewritten=False))
        else:
            command=[sys.executable,'-B','tools/solute/run_water.py','--model',project.model,'--experimental-project',str(a.input),'--original-output','--experimental-time-step-policy',project.time_step_policy,'--experimental-water-polish-policy',project.water_polish_policy,'--reference-work',str(a.reference_work),'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',str(bundle)]
            with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:
                child=subprocess.run(command,cwd=R,stdout=out,stderr=err,timeout=240)
            q['build']=dict(command=command,returncode=child.returncode);q['actual_binary_producer_source']=head;save();child.check_returncode()
        q['actual_BUILD_sha256']=SHA((bundle/'BUILD.json').read_bytes())
        m.validate_bundle(bundle,a.reference_work,project)
        windows=[(1,2)] if a.days==2 else ([(1,3),(3,5)] if a.days==5 else [(1,3),(15,17),(33,35)])
        snapshots={v for low,high in windows for v in range(max(1,low-1),high+1)}
        q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',a.days,snapshots,180)
        q['cold']=[];save()
        for low,high in windows:
            q['cold'].append(own(bundle,a.reference_work,project,a.output/'trajectory',data,low,high,a.output/('own-'+str(low))))
            save()
        q['status']='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
    except Exception as error:q.update(status='FAILED_ACTUAL_IMPLICIT_RIA12_COMPOSITION_NOT_QUALIFIED',error=repr(error));raise
    finally:q['seconds']=time.perf_counter()-started;save()
    assert git('rev-parse','HEAD').decode().strip()==head
    print(q['status'],a.input.name,a.optimization,a.days,q['seconds'],flush=True)


if __name__=='__main__':main()
