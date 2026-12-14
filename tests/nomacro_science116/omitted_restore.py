"""Discriminating negative control: omit native restore in a fresh worker."""
import argparse,contextlib,json,traceback,os
from pathlib import Path
from app.soil_energy112.original_project import identity,host
from app.coupled_recovery116.host import CoupledRecoveryHost116,AcceptedOrigin116
from tests.nomacro_science71.git_bytes import git,H

class OmittedNativeHost116(CoupledRecoveryHost116):
    omit_native116=False
    omitted116=None
    def _start(self,stack,command,directory,name,**kwargs):
        if name=='donor' and self.omit_native116:
            source=directory/'macro-origin.bin';held=directory/'macro-origin.OMITTED116.bin'
            digest=H(source.read_bytes());source.rename(held)
            self.omitted116=dict(original=str(source),held=str(held),sha256=digest)
        return super()._start(stack,command,directory,name,**kwargs)

def run(work,raw,opt):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    cache=work/'science116-retained-energy112-cache-v1';bundle=cache/opt/'selected'
    forcing=cache/'application/energy26.dat';case=cache/'application/case'
    binding,project=identity(bundle,case,forcing)
    protocol=json.loads((work/'science116-protocol-raw-v1/PROTOCOL116.json').read_bytes())
    kernel=work/f'science116-abort-kernel-{opt}-v1'/('day-abort116.exe' if os.name=='nt' else 'day-abort116')
    observer=work/f'science116-rejected-thermal-observer-{opt}-v1/rejected-thermal-observer116.exe'
    q=dict(status='BEFORE_ACTUAL_OMITTED_NATIVE_RESTORE_CONTROL',actual_source=actor,opt=opt,
           original_day1_replayed=False,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False)
    def save():(raw/f'OMITTED_RESTORE_{opt}116.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    with contextlib.ExitStack() as stack:
        runner=OmittedNativeHost116(stack,host.executable(bundle,'energy26-donor'),kernel,case,raw/f'omitted-{opt}',
             project,binding,[AcceptedOrigin116(cache/opt/'accepted-day1.zip',1,binding)],protocol['observations'][opt],forcing,trial_observer=observer)
        before=runner.host.snapshot(1);abort=runner.step(1,checkpoint=True);assert not abort['committed']
        runner.omit_native116=True
        try:runner.recover(1)
        except (RuntimeError,ValueError) as error:
            q.update(refusal_type=type(error).__name__,reason=str(error),traceback=traceback.format_exc())
        else:raise AssertionError('Omitted native restore was accepted')
        assert runner.omitted116 is not None
        q['omission']=runner.omitted116
        assert H(Path(q['omission']['held']).read_bytes())==q['omission']['sha256']
        assert runner.host.snapshot(1)==before and runner.records[0]['aborted']
        try:runner.step(1,checkpoint=True)
        except ValueError as error:q['subsequent_step_refused']=str(error)
        else:raise AssertionError('Retired worker allowed a step')
        assert not (runner.output/'accepted-column-1-day-2.zip').exists()
        q.update(status='ACTUAL_OMITTED_NATIVE_RESTORE_REJECTED_BEFORE_COMMIT_KERNEL_UNCHANGED',
                 kernel_before=before,kernel_after=runner.host.snapshot(1),accepted_origin_sha256=H((cache/opt/'accepted-day1.zip').read_bytes()),
                 actual_new_kernel_children=1,actual_real_worker_children=2,accepted_suffix_days=0)
        save();runner.close()
    print(json.dumps({k:q[k] for k in ['status','opt','refusal_type','accepted_suffix_days']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.work,a.raw,a.opt)
