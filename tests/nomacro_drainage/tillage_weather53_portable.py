"""Fresh original provider and eight selected full thermal tillage compositions."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
import user_prepare
from tillage_weather53_materialize import materialize
from tillage_weather53_source_snapshot import capture


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert os.name=='posix';a.output.mkdir();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider)
 (a.output/'actual-source.txt').write_text(head+'\n');(a.output/'actual-tree.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=R))
 workflow='.github/workflows/nomacro-tillage-hourly53.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF']
 (a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-workflow-path.txt').write_text(workflow+'\n')
 source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json')
 inputs=a.output/'inputs';inputs.mkdir();material=materialize(R,inputs,calendar_start='2002-05-01',root_drought=True);commands=[];status='RUNNING_HOURLY_TILLAGE53_PORTABLE_NOT_QUALIFIED'
 try:
  for family,controller in [('thermal','tillage_weather53_cohort.py')]:
   build=a.output/(family+'-builds');build.mkdir();observed=a.output/(family+'-observations')
   command=[sys.executable,'-B',R/'tests/nomacro_drainage'/controller,'--inputs',inputs,'--reference-work',provider,'--build',build,'--output',observed,'--optimization',a.optimization,'--expected-head',head];start=time.perf_counter()
   with (a.output/(family+'.stdout')).open('xb') as stdout,(a.output/(family+'.stderr')).open('xb') as stderr:child=subprocess.run(list(map(str,command)),cwd=R,stdout=stdout,stderr=stderr,timeout=3300)
   commands.append(dict(family=family,command=list(map(str,command)),returncode=child.returncode,seconds=time.perf_counter()-start));child.check_returncode()
  status='THREE_ACTUAL_PORTABLE_HOURLY_TILLAGE53_FULL35DAY_CONTEXTS_PHYSICAL_NATIVE_PUBLIC_AND_EARLY_PASS_NOT_ADMITTED'
 finally:
  report=dict(status=status,actual_producer=head,optimization=a.optimization,commands=commands,actual_PREPARED_sha256=hashlib.sha256((provider/'PREPARED.json').read_bytes()).hexdigest(),source_only_provider_model_executions=0,materialization=material,old_qualified_full_periods_reexecuted=0,new_full35day_periods_selected=3,canonical_admission=False)
  (a.output/'PORTABLE.json').write_text(json.dumps(report,indent=2)+'\n')
 print(status,a.optimization,head,flush=True)


if __name__=='__main__':main()
