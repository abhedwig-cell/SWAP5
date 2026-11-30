"""Bounded real implicit RIA12 physical/native/cold composition, no input rewrite."""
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
    p.add_argument('--days',type=int,choices=[2,35],default=2);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--','app','src','tools','tests','reference')
    project=m.e.load(a.input,original_output=True,time_step_policy='original-adaptive-day-seed-v1')
    item=selected(project);assert item and item['models']==[12,12]
    a.output.mkdir();bundle=a.build_root/'bundle'
    q=dict(status='RUNNING_ACTUAL_IMPLICIT_RIA12_COMPOSITION_NOT_QUALIFIED',actual_source=head,case=a.input.name,optimization=a.optimization,days=a.days,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(bundle),selected=item,canonical_admission=False)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    started=time.perf_counter();save()
    try:
        command=[sys.executable,'-B','tools/solute/run_water.py','--model',project.model,'--experimental-project',str(a.input),'--original-output','--experimental-time-step-policy',project.time_step_policy,'--reference-work',str(a.reference_work),'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',str(bundle)]
        with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:
            child=subprocess.run(command,cwd=R,stdout=out,stderr=err,timeout=240)
        q['build']=dict(command=command,returncode=child.returncode);save();child.check_returncode()
        q['actual_BUILD_sha256']=SHA((bundle/'BUILD.json').read_bytes())
        m.validate_bundle(bundle,a.reference_work,project)
        windows=[(1,2)] if a.days==2 else [(1,3),(15,17),(33,35)]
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
