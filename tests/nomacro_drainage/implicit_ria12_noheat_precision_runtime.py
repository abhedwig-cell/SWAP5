"""Bounded real implicit RIA12 physical/native/cold composition, no input rewrite."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m,own
from implicit_ria12_state import selected
from implicit_ria12_noheat_state import POLICY as NOHEAT
from ria12_water_polish import POLICY as PRECISION,TIME_POLICY as PRECISION_TIME
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for name in ['input','reference-work','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--days',type=int,choices=[8,35],default=8)
    p.add_argument('--reuse-build-from-profile',type=Path);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--','app','src','tools','tests','reference')
    project=m.e.load(a.input,original_output=True,time_step_policy=PRECISION_TIME,water_polish_policy=PRECISION)
    item=selected(project);assert item and item['policy']==NOHEAT and item['models']==[12,12] and item['bottom']==6 and item['drainage']==1 and item['mean'] in range(1,7)
    a.output.mkdir();bundle=a.build_root/'bundle'
    q=dict(status='RUNNING_ACTUAL_IMPLICIT_RIA12_COMPOSITION_NOT_QUALIFIED',actual_source=head,case=a.input.name,optimization=a.optimization,days=a.days,time_step_policy=project.time_step_policy,water_polish_policy=project.water_polish_policy,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(bundle),selected=item,canonical_admission=False)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    started=time.perf_counter();save()
    try:
        if a.reuse_build_from_profile:
            prior_raw=(a.reuse_build_from_profile/'RESULT.json').read_bytes();prior=json.loads(prior_raw)
            assert prior['status'] in ['ACTUAL_IMPLICIT_RIA12_POLISHED_NOHEAT_DISCRIMINATOR8_PASS_NOT_FULL','ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED']
            assert prior['time_step_policy']==PRECISION_TIME and prior['water_polish_policy']==PRECISION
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
        windows=[(1,3),(6,8)] if a.days==8 else [(1,3),(15,17),(33,35)]
        snapshots={v for low,high in windows for v in range(max(1,low-1),high+1)}
        q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',a.days,snapshots,180)
        q['cold']=[];save()
        for low,high in windows:
            q['cold'].append(own(bundle,a.reference_work,project,a.output/'trajectory',data,low,high,a.output/('own-'+str(low))))
            save()
        q['status']='ACTUAL_IMPLICIT_RIA12_POLISHED_NOHEAT_DISCRIMINATOR8_PASS_NOT_FULL' if a.days==8 else 'ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
    except Exception as error:q.update(status='FAILED_ACTUAL_IMPLICIT_RIA12_COMPOSITION_NOT_QUALIFIED',error=repr(error));raise
    finally:q['seconds']=time.perf_counter()-started;save()
    assert git('rev-parse','HEAD').decode().strip()==head
    print(q['status'],a.input.name,a.optimization,a.days,q['seconds'],flush=True)


if __name__=='__main__':main()
