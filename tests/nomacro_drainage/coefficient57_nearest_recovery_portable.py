"""Reuse actual completed Linux120; execute only missing public/unstarted case."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient57_source_snapshot import capture,SCOPES
DATA='e63239b819b8a428114579ae780d8ac74534d5cd'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 a.output.mkdir();q=dict(status='RUNNING_OBSERVER_ONLY_NEAREST57_PORTABLE_RECOVERY',actual_observer=head,optimization=a.optimization,actual_original_data=DATA,original_completed_model_producer='d63b6355e4a21b8355dd734d2e775a9a03083d43',completed_full120_periods_reexecuted=0,original_BUILD_SOURCE_or_native_rebound=False,commands=[],canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  workflow='.github/workflows/nomacro-nearest57-recovery.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF'];(a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n',encoding='utf8');source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=(*SCOPES,workflow))
  original=a.output/'retained-original-artifact';original.mkdir()
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),'COEFFICIENT57_NEAREST_V4_UBUNTU_'+a.optimization+'_ORIGINAL_ARTIFACT_V1',stack);q['actual_original_archive_sha256']=archive.record['sha256'];save()
   for name in archive.names:
    dest=original/name
    if name.endswith('/'):dest.mkdir(parents=True,exist_ok=True);continue
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archive.get(name))
    if name.endswith('/day_donor') or name.endswith('/day_kernel'):dest.chmod(0o755)
  name='groundwater-implicit-numerical-mean2-reactive-cde';prior=original/'qualification';row=dict(build=str(original/'builds'/name/'bundle'),profile=str(prior/'c0-full120'),native=str(prior/'c0-native'),constitutive=str(prior/'c0-constitutive'))
  old=json.loads((prior/'RESULT.json').read_bytes());assert old['status']=='FAILED_NEAREST57_HOST_QUALIFICATION_NOT_QUALIFIED';full=json.loads((Path(row['profile'])/'RESULT.json').read_bytes());assert full['status']=='BOUNDED_EXTERNAL_PROCESS57_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED' and full['days']==120
  mapping=a.output/'actual-existing-map.json';mapping.write_text(json.dumps({name:row},indent=2)+'\n',encoding='utf8');builds=a.output/'new-builds';builds.mkdir()
  cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/coefficient57_nearest_qualification.py','--inputs',original/'inputs','--reference-work',original/'original-provider','--build',builds,'--output',a.output/'qualification','--optimization',a.optimization,'--existing-map',mapping];started=time.perf_counter()
  with (a.output/'qualification.stdout').open('xb') as out,(a.output/'qualification.stderr').open('xb') as err:v=subprocess.run(list(map(str,cmd)),cwd=R,stdout=out,stderr=err,timeout=3600)
  q['commands'].append(dict(command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H((a.output/'qualification.stdout').read_bytes()),stderr_sha256=H((a.output/'qualification.stderr').read_bytes())));save();v.check_returncode()
  result=json.loads((a.output/'qualification/RESULT.json').read_bytes());assert result['new_primary_executions']==1 and result['retained_original_native_reports']==result['retained_original_constitutive_reports']==1
  q.update(status='OBSERVER_ONLY_PORTABLE_RECOVERY_RETAINED_IMPLICIT120_NEW_EXPLICIT120_AND_PUBLIC_NATIVE_QUALIFICATION_PASS_NOT_ADMITTED',new_primary_executions=1,retained_primary_executions=1,original_failure_or_success_roles_rewritten=False)
 except Exception as error:q.update(status='FAILED_OBSERVER_ONLY_NEAREST57_PORTABLE_RECOVERY_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
