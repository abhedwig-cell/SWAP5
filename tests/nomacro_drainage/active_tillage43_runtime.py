"""Actual active-tillage host trajectory and exact own cold/output windows."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m,own
from active_tillage43 import POLICY,metadata
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser()
    for name in ['input','reference-work','bundle','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--binary-producer',required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--days',type=int,choices=[2,35],default=35);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--','app','src','tools','tests','reference')
    assert not git('diff','--name-only',a.binary_producer,head,'--','app','src','tools','reference'),'Changed actual program dependency; cannot reuse original binary'
    project=m.e.load(a.input,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=POLICY)
    a.output.mkdir();meta,case=m.validate_bundle(a.bundle,a.reference_work,project)
    build=(a.bundle/'BUILD.json').read_bytes();assert all('-'+a.optimization in meta['identity'][key] for key in ['kernel_flags','donor_flags'])
    q=dict(status='RUNNING_ACTUAL_TILLAGE_HOST_NOT_QUALIFIED',actual_observer_source=head,actual_binary_producer_source=a.binary_producer,actual_BUILD_sha256=SHA(build),controller_sha256=SHA(Path(__file__).read_bytes()),case=a.input.name,optimization=a.optimization,days=a.days,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(a.bundle),selected=metadata(project),unchanged_production_source_bridge=True,BUILD_SOURCE_or_native_rewritten=False,canonical_admission=False)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    start=time.perf_counter();save()
    try:
        windows=[(1,2)] if a.days==2 else [(1,3),(14,16),(32,35)]
        snapshots={v for low,high in windows for v in range(max(1,low-1),high+1)}
        q['trajectory'],data=m.trajectory(a.bundle,a.reference_work,project,a.output/'trajectory',a.days,snapshots,180)
        q['cold']=[];save()
        for low,high in windows:
            q['cold'].append(own(a.bundle,a.reference_work,project,a.output/'trajectory',data,low,high,a.output/('own-'+str(low))));save()
        q['status']='ACTUAL_TILLAGE_HOST_PHYSICAL_NATIVE_EXACT_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED'
    except Exception as error:q.update(status='FAILED_ACTUAL_TILLAGE_HOST_NOT_QUALIFIED',error=repr(error));raise
    finally:q['seconds']=time.perf_counter()-start;save()
    assert git('rev-parse','HEAD').decode().strip()==head and (a.bundle/'BUILD.json').read_bytes()==build
    print(q['status'],a.input.name,a.optimization,a.days,q['seconds'],flush=True)

if __name__=='__main__':main()
