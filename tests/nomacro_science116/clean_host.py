"""One affected warm+CDE suffix, starting at an accepted retained day1."""
import argparse,contextlib,json,subprocess,traceback,os
from pathlib import Path
from app.soil_energy112.original_project import identity,host
from app.coupled_recovery116.host import CoupledRecoveryHost116,AcceptedOrigin116
from tests.nomacro_science71.git_bytes import git,H


def run(work,raw,opt):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    cache=work/'science116-retained-energy112-cache-v1';bundle=cache/opt/'selected'
    case=cache/'application/case';forcing=cache/'application/energy26.dat'
    material=json.loads((cache/'MATERIALIZATION116.json').read_bytes())
    for n,r in material['materialized'].items():assert H((cache/n).read_bytes())==r['sha256']
    binding,project=identity(bundle,case,forcing)
    assert project.solute and not project.age and not project.macro
    protocol=json.loads((work/'science116-protocol-raw-v1/PROTOCOL116.json').read_bytes())
    record=protocol['observations'][opt];kernel=work/('science116-abort-kernel-'+opt+'-v1')/('day-abort116.exe' if os.name=='nt' else 'day-abort116')
    q=dict(status='BEFORE_REAL_CLEAN_WARM_CDE_NEW_CONTROL_SUFFIX',actual_source=actor,opt=opt,
      accepted_day1_sha256=H((cache/opt/'accepted-day1.zip').read_bytes()),original_binding=binding,
      actual_kernel_sha256=H(kernel.read_bytes()),actual_donor_sha256=H(host.executable(bundle,'energy26-donor').read_bytes()),
      original_day1_replayed=False,old_full_period_replayed=False,excluded_pair_actual_selections=0,
      whole_SWAP_energy_qualified=False,root_task_active=True)
    def save():(raw/('CLEAN_'+opt+'116.json')).write_text(json.dumps(q,indent=2)+'\n')
    save()
    try:
        with contextlib.ExitStack() as stack:
            runner=CoupledRecoveryHost116(stack,host.executable(bundle,'energy26-donor'),kernel,case,raw/('clean-'+opt),project,binding,
                [AcceptedOrigin116(cache/opt/'accepted-day1.zip',1,binding)],record,forcing)
            q['kernel_pid']=runner.host.process.pid;q['worker_pid']=runner.columns[0].worker.pid;save()
            before=runner.host.snapshot(1)
            row=runner.step(1,checkpoint=True)
            assert row['committed'] and row['day']==2
            after=runner.host.snapshot(1)
            q.update(status='REAL_CLEAN_WARM_CDE_NEW_CONTROL_DAY1_TO_DAY2_SUFFIX_RETURNED',before=before,after=after,
                receipt=row,actual_control_binding=runner.binding,
                accepted_checkpoint=str(runner.columns[0].last_checkpoint),accepted_checkpoint_sha256=H(runner.columns[0].last_checkpoint.read_bytes()),
                real_worker_children=1,actual_new_kernel_children=1,accepted_new_suffix_days=1)
            save();runner.close()
    except Exception:
        q['status']='REAL_CLEAN_WARM_CDE_NEW_CONTROL_SUFFIX_REFUSED_OR_FAILED'
        q['exception']=traceback.format_exc();save();raise
    print(json.dumps({k:q[k] for k in ['status','opt','real_worker_children','accepted_new_suffix_days','original_day1_replayed']}))
    return q


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.work,a.raw,a.opt)
