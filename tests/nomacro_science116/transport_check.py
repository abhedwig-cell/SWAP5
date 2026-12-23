"""Exercise the explicit Python transport against both actual kernel binaries."""
import argparse,json,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science116.inspect_protocol import expected
from app.coupled_recovery116.transport import AbortableDayPipe116


class Wire:
    def __init__(self,stream,record):self.stream=stream;self.record=record
    def write(self,text):self.record.write(text);self.record.flush();return self.stream.write(text)
    def flush(self):return self.stream.flush()


def run(work,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    raw=work/'science116-protocol-raw-v1';obs=json.loads((raw/'PROTOCOL116.json').read_bytes())
    results=[]
    for opt in ['O0','O2']:
        build=work/('science116-abort-kernel-'+opt+'-v1');exe=build/'day-abort116.exe'
        assert H(exe.read_bytes())==obs['observations'][opt]['executable_sha256']
        directory=output.parent/('transport-bound-'+opt);directory.mkdir()
        log=(directory/'kernel.stdout').open('w',encoding='utf8');err=(directory/'kernel.stderr').open('w');wire=(directory/'kernel.stdin').open('w')
        p=subprocess.Popen([str(exe),'HYBRID_NOMACRO_WATER','explicit-project'],cwd=directory,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True)
        p.stdin=Wire(p.stdin,wire);pipe=AbortableDayPipe116(p,log);refused=[]
        try:
            pipe.receive({'DAILY_MODEL'});pipe.write('1');pipe.write('3 1000');pipe.write('0 6 1 2 3 0 0 0 -10 -20 -30')
            before=pipe.snapshot(1);assert before['words']==expected(1,0)
            pipe.write('1 1');pipe.receive({'DAILY_REQUEST'})
            def must_refuse(label,call):
                try:call()
                except ValueError:refused.append(label)
                else:raise AssertionError(('Invalid client command accepted',label))
            for label,args in [('foreign-column',(2,1,0,1000.)),('foreign-day',(1,2,0,1000.)),('foreign-clock',(1,1,0,999.)),('Boolean-column',(True,1,0,1000.)),('Boolean-revision',(1,1,False,1000.))]:
                must_refuse(label,lambda args=args:pipe.abort(*args))
            valid=[1,7.,1.,0.,0.,0.,-11.,-21.,-31.,2.,2.,3.,0.,0.,0.]
            for label,values in [('short-proposal',valid[:-1]),('foreign-proposal-day',[2,*valid[1:]]),('Boolean-proposal',[True,*valid[1:]]),('nonfinite-proposal',[1,float('nan'),*valid[2:]])]:
                must_refuse(label,lambda values=values:pipe.submit(values))
            abort=pipe.abort(1,1,0,1000.);after=pipe.snapshot(1)
            assert before==after and abort['kernel_pid']==p.pid and p.poll() is None
            pipe.write('1 1');pipe.receive({'DAILY_REQUEST'});pipe.submit(valid)
            must_refuse('abort-after-proposal',lambda:pipe.abort(1,1,0,1000.))
            disposition,_=pipe.receive({'DAILY_ACCEPTED','DAILY_REFUSED'});assert disposition=='DAILY_ACCEPTED'
            must_refuse('abort-after-commit',lambda:pipe.abort(1,1,0,1000.))
            final=pipe.snapshot(1);assert final['words']==expected(1,1) and final['ticket']==final['revision']==1
            pipe.write('0 0');assert pipe.wait(timeout=10)==0
            results.append(dict(opt=opt,actual_kernel_sha256=H(exe.read_bytes()),kernel_pid=p.pid,before=before,after_abort=after,after_retry=final,abort=abort,
                invalid_client_commands_refused=refused,same_actual_kernel_process=True,
                raw_transcript={n:dict(path=str(directory/n),bytes=(directory/n).stat().st_size,sha256=H((directory/n).read_bytes())) for n in ['kernel.stdin','kernel.stdout','kernel.stderr']}))
        finally:
            if p.poll() is None:p.terminate();p.wait(timeout=10)
            log.close();err.close();wire.close()
    q=dict(status='ACTUAL_BOUND_TYPED_TRANSPORT_O0_O2_SAME_KERNEL_ABORT_AND_DIRECT_RETRY_PASS',actual_reader_source=actor,
      controller_source_sha256=H((Path(__file__).resolve().parents[2]/'app/coupled_recovery116/transport.py').read_bytes()),rows=results,
      real_worker_replacement_qualified=False,whole_coupled_private_rollback_qualified=False,SWAP_model_executions=0,
      compiler_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0,root_task_active=True)
    output.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(dict(status=q['status'],profiles=2,invalid_client_commands_refused=sum(len(x['invalid_client_commands_refused']) for x in results),SWAP_model_executions=0)))
    return q


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.work,a.output)
