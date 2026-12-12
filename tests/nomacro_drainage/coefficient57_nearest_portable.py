"""Fresh Linux qualification of the two changed numerical-policy regimes."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient57_source_snapshot import capture,SCOPES
from coefficient57_nearest_qualification import CASES
import user_prepare
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='6350ed702f2dd5828b6f4322364eb33c3e3db857'
STEM='COEFFICIENT57_ORIGINAL_INITIALIZER_SHORT_MODELS_NATIVE_CONTROLS_AND_FAILURES_RAW_V1'


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 a.output.mkdir();q=dict(status='RUNNING_FRESH_PORTABLE_NEAREST57_TWO_AFFECTED_CONTEXTS',actual_source=head,optimization=a.optimization,original_input_data=DATA,unrelated_water_or_AGE_periods_reexecuted=0,historical_field_data_claimed=False,commands=[],canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0 and prepared['active_macro_executions']==0;user_prepare.validate(provider);q['actual_PREPARED_sha256']=H((provider/'PREPARED.json').read_bytes());save()
  workflow='.github/workflows/nomacro-nearest-coefficient57.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF'];(a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n',encoding='utf8')
  source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=(*SCOPES,workflow))
  inputs=a.output/'inputs';inputs.mkdir();prefix='work/evidence/coefficient57-inputs-v3/'
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get(prefix+'SOURCE.json');manifest=json.loads(raw);(inputs/'SOURCE.json').write_bytes(raw);q['actual_original_input_manifest_sha256']=H(raw)
   for row in manifest['rows']:
    if row['name'] not in CASES:continue
    for name,digest in row['inventory'].items():
     raw=archive.get(prefix+row['name']+'/'+name);assert H(raw)==digest;path=inputs/row['name']/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
  builds=a.output/'builds';builds.mkdir();cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/coefficient57_nearest_qualification.py','--inputs',inputs,'--reference-work',provider,'--build',builds,'--output',a.output/'qualification','--optimization',a.optimization]
  started=time.perf_counter()
  with (a.output/'qualification.stdout').open('xb') as out,(a.output/'qualification.stderr').open('xb') as err:v=subprocess.run(list(map(str,cmd)),cwd=R,stdout=out,stderr=err,timeout=3600)
  q['commands'].append(dict(command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H((a.output/'qualification.stdout').read_bytes()),stderr_sha256=H((a.output/'qualification.stderr').read_bytes())));save();v.check_returncode()
  q['status']='FRESH_LINUX_NEAREST57_TWO_REACTIVE120_NATIVE_CONSTITUENT_PUBLIC_AND_COLD_QUALIFICATION_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_FRESH_PORTABLE_NEAREST57_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
