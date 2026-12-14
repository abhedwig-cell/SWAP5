"""Actual thermal refusal, same-kernel abort, verified cold worker replacement."""
import argparse,contextlib,json,traceback,zipfile,os
from pathlib import Path
from app.soil_energy112.original_project import identity,host
from app.coupled_recovery116.host import CoupledRecoveryHost116,AcceptedOrigin116
from tests.nomacro_science71.git_bytes import git,H

def run(work,raw,opt):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    cache=work/'science116-retained-energy112-cache-v1';bundle=cache/opt/'selected'
    case=cache/'application/case';forcing=cache/'application/energy26.dat'
    binding,project=identity(bundle,case,forcing)
    assert project.solute and not project.age and not project.macro
    protocol=json.loads((work/'science116-protocol-raw-v1/PROTOCOL116.json').read_bytes())
    observer=work/f'science116-rejected-thermal-observer-{opt}-v1'
    build=json.loads((observer/'OBSERVER_BUILD116.json').read_bytes())
    image=observer/'rejected-thermal-observer116.exe'
    assert build['status']=='REJECTED_ONLY_OBSERVER_BRIDGE_COMPILE_AND_LITERAL_LINK_PASS'
    assert H(image.read_bytes())==build['executable_sha256']
    kernel=work/f'science116-abort-kernel-{opt}-v1'/('day-abort116.exe' if os.name=='nt' else 'day-abort116')
    clean=json.loads((raw/f'CLEAN_{opt}116.json').read_bytes())
    q=dict(status='BEFORE_REAL_THERMAL_REFUSAL_AND_WORKER_REPLACEMENT',actual_source=actor,opt=opt,
      observer_build=build,original_day1_replayed=False,old_full_period_replayed=False,
      excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,
      same_legacy_worker_private_heap_restored=False,root_task_active=True)
    def save():(raw/f'RECOVERY_{opt}116.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    try:
        with contextlib.ExitStack() as stack:
            runner=CoupledRecoveryHost116(stack,host.executable(bundle,'energy26-donor'),kernel,case,raw/f'recovery-{opt}',
                project,binding,[AcceptedOrigin116(cache/opt/'accepted-day1.zip',1,binding)],protocol['observations'][opt],forcing,trial_observer=image)
            kp=runner.host.process.pid;wp=runner.columns[0].worker.pid
            q.update(kernel_pid=kp,rejected_worker_pid=wp);save()
            before=runner.host.snapshot(1)
            refused=runner.step(1,checkpoint=True);q['abort_receipt']=refused;save()
            assert not refused['committed'] and not refused['scientific_mass_result_available']
            assert runner.host.snapshot(1)==before and runner.columns[0].worker.poll() is not None
            assert not (runner.output/'accepted-column-1-day-2.zip').exists()
            witness=runner.columns[0].directory/'REJECTED_ROOT_OBSERVER116.txt'
            fields=witness.read_text().split();assert len(fields)==4 and fields[:2]==['2','2006']
            root0,root1=map(float,fields[2:]);assert root0!=0 and root1==2*root0
            q['actual_thermal_refusal_witness']=dict(path=str(witness),sha256=H(witness.read_bytes()),status=2006,root0=root0,injected_root=root1)
            recovery=runner.recover(1);q['recovery_receipt']=recovery;save()
            assert runner.host.process.pid==kp and runner.columns[0].worker.pid!=wp
            assert runner.host.snapshot(1)==before
            row=runner.step(1,checkpoint=True);q['retry_receipt']=row;save()
            assert row['committed'] and row['day']==2
            assert row==clean['receipt'] and runner.host.snapshot(1)==clean['after']
            checkpoint=runner.columns[0].last_checkpoint;members={}
            with zipfile.ZipFile(checkpoint) as a,zipfile.ZipFile(clean['accepted_checkpoint']) as b:
                for name in ['result.end','macro.bin']:
                    x=a.read(name);y=b.read(name);assert x==y
                    members[name]=dict(bytes=len(x),sha256=H(x),byte_equal_clean=True)
            q.update(status='REAL_WARM_CDE_THERMAL_REFUSAL_SAME_KERNEL_ABORT_NATIVE_WORKER_REPLACEMENT_AND_DIRECT_RETRY_PASS',
                     accepted_native_members=members,accepted_checkpoint=str(checkpoint),accepted_checkpoint_sha256=H(checkpoint.read_bytes()),
                     retry_full_receipt_equal_clean=True,complete_exposed_kernel_state_equal_clean=True,
                     real_worker_children=2,actual_new_kernel_children=1,accepted_new_suffix_days=1)
            save();runner.close()
    except Exception:
        q['status']='REAL_THERMAL_REFUSAL_RECOVERY_OR_RETRY_FAILED_NOT_QUALIFIED';q['exception']=traceback.format_exc();save();raise
    print(json.dumps({k:q[k] for k in ['status','opt','real_worker_children','accepted_new_suffix_days']}))
    return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.work,a.raw,a.opt)
