"""One original failed Linux step, no full-period rerun or native rebinding."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient57_source_snapshot import capture,SCOPES
DATA='dc5f7cee8ef5efdcbba1706702f084815e923282'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 a.output.mkdir();q=dict(status='RUNNING_ORIGINAL_LINUX_NEAREST57_FAILED115_DIAGNOSTIC_NOT_QUALIFIED',actual_observer=head,optimization=a.optimization,actual_original_data=DATA,actual_original_producer='bc99d0dd1cd59047479eeeb8ffa5f4492ed6b2ca',full_model_periods_executed=0,accepted_primary_days_repeated=0,original_failed_step_selected=115,commands=[],canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def run(cmd,label,stdin=None):
  started=time.perf_counter();v=subprocess.run(list(map(str,cmd)),cwd=R,input=stdin,capture_output=True,timeout=240);(a.output/(label+'.stdout')).write_bytes(v.stdout);(a.output/(label+'.stderr')).write_bytes(v.stderr);q['commands'].append(dict(command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save();return v
 try:
  workflow='.github/workflows/nomacro-nearest57-diagnostic.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF'];(a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n',encoding='utf8');source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=(*SCOPES,workflow))
  original=a.output/'retained-original-artifact';original.mkdir()
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),'COEFFICIENT57_NEAREST_UBUNTU_'+a.optimization+'_ORIGINAL_ARTIFACT_V1',stack);q['actual_original_archive_sha256']=archive.record['sha256'];save()
   for name in archive.names:
    dest=original/name
    if name.endswith('/'):dest.mkdir(parents=True,exist_ok=True);continue
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archive.get(name))
    if name.endswith('/day_donor') or name.endswith('/day_kernel'):dest.chmod(0o755)
  build=a.output/'diagnostic-build';build.mkdir();inputs=original/'inputs/groundwater-implicit-numerical-mean2-reactive-cde';old_build=original/'builds/groundwater-implicit-numerical-mean2-reactive-cde/bundle';profile=original/'qualification/c0-full120';provider=original/'original-provider'
  cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/coefficient57_inverse_diagnostic.py','--inputs',inputs,'--original-build',old_build,'--reference-work',provider,'--failed-profile',profile,'--build',build,'--output',a.output/'actual-failed-step-diagnostic','--checkpoint-day','114','--failed-day','115','--soil-table-policy','original-external-affine-cde-nearest-stock-polish57-v3']
  run(cmd,'failed115').check_returncode();diagnostic=json.loads((a.output/'actual-failed-step-diagnostic/RESULT.json').read_bytes());assert diagnostic['original_accepted_days_reexecuted']==0;values=diagnostic['actual_exhausted_values']
  actual=(' '.join(repr(values[key]) for key in ('theta','cmsy','bdenskf','bdenskfcref','cref','frexp','cml','dz'))+'\n').encode();(a.output/'actual-failed-scalar-input.txt').write_bytes(actual)
  exe=a.output/'scalar-neighbour.exe';run(['gfortran','-'+a.optimization,'-fcheck=all','-ffp-contract=off','-ffree-line-length-none',R/'tests/nomacro_drainage/coefficient57_scalar_inverse_probe.f90','-o',exe],'scalar-compile').check_returncode();v=run([exe],'scalar-neighbours',actual)
  q.update(status='ORIGINAL_LINUX_FAILED115_DIAGNOSTIC_AND_ACTUAL_NATIVE_NEIGHBOUR_OBSERVATIONS_CAPTURED_NOT_QUALIFIED',actual_diagnostic=diagnostic,actual_scalar_component_returncode=v.returncode,actual_scalar_executable_sha256=H(exe.read_bytes()),original_source_BUILD_checkpoint_and_roles_unchanged=True)
 except Exception as error:q.update(status='FAILED_ORIGINAL_LINUX_DIAGNOSTIC_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
