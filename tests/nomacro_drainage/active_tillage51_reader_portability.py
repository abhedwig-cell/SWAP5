"""Read existing Windows/Ubuntu bytes on this host; never compile or run a model."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from active_tillage51_windows_archive_science import audit as windows
from active_tillage51_portable_archive_science import audit as ubuntu
from active_tillage51_original_science import audit as original
from active_tillage51_ci_custody import audit as ci
from frost_boundary_git_archive import GitArchiveSource
C1='bc307ba9b57098faf7a010fecfff002dd380b9d6'
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();before=git('status','--porcelain=v1','--untracked-files=all','--ignored')
    assert not before and not git('diff','--name-only',C1,head,'--','app','src','tools','reference')
    a.output.mkdir();attempts=[];real_popen=subprocess.Popen
    def only_git(command,*args,**kwargs):
        assert isinstance(command,(list,tuple)) and Path(str(command[0])).name in ('git','git.exe'),('Non-Git process forbidden in data-only reader',command)
        attempts.append(list(map(str,command)))
        return real_popen(command,*args,**kwargs)
    q=dict(status='RUNNING_READ_ONLY_PORTABILITY_NOT_ADMITTED',actual_observer_source=head,unchanged_program_source=C1,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),compiler_executions=0,model_executions=0,old_qualified_full_periods_reexecuted=0,canonical_admission=False)
    start=time.perf_counter();subprocess.Popen=only_git
    try:
        q.update(Windows=windows(),Ubuntu=ubuntu(),original=original(GitArchiveSource(R,head)),CI=ci())
        assert len(q['Windows']['contexts'])==len(q['Ubuntu']['contexts'])==16
        q['status']='ALL_THIRTY_TWO_EXISTING_WINDOWS_UBUNTU_NATIVE_PUBLIC_THERMAL_STREAMS_READ_BACK_WITH_UNCHANGED_LIMITS_PASS_NOT_ADMITTED'
    except Exception as error:q.update(status='FAILED_DATA_ONLY_READER_PORTABILITY_NOT_ADMITTED',error=repr(error),traceback=traceback.format_exc());raise
    finally:
        subprocess.Popen=real_popen;q.update(seconds=time.perf_counter()-start,only_Git_subprocesses=attempts,actual_method_sha256=H(Path(__file__).read_bytes()))
        (a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    assert git('rev-parse','HEAD').decode().strip()==head and git('status','--porcelain=v1','--untracked-files=all','--ignored')==before
    (a.output/'actual-source.txt').write_text(head+'\n')
    print(q['status'],head,q['seconds'],flush=True)

if __name__=='__main__':main()
