"""Fresh original provider and fifteen new Ubuntu boundary compositions."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import user_prepare
from active_tillage48_materialize import materialize

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--seed',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 a.output.mkdir();source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R)
 (a.output/'actual-source.txt').write_bytes(source);(a.output/'actual-tree.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=R));(a.output/'actual-workflow.yml').write_bytes((R/'.github/workflows/nomacro-tillage48-portable.yml').read_bytes())
 (a.output/'source').mkdir();subprocess.run(['git','archive','--format=zip','-o',str(a.output/'source/actual-producer-source.zip'),'HEAD','app','src','tools','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','.github/workflows/nomacro-tillage48-portable.yml'],cwd=R,check=True)
 provider=Path(os.environ['RUNNER_TEMP'])/'tillage48-original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider);shutil.copytree(provider,a.output/'original-provider')
 inputs=a.output/'inputs';inputs.mkdir();materialize(R,inputs)
 builds=a.output/'builds';builds.mkdir();command=[sys.executable,'-B',str(R/'tests/nomacro_drainage/active_tillage48_coherent_cohort.py'),'--inputs',str(inputs),'--reference-work',str(provider),'--build',str(builds),'--output',str(a.output/'observations'),'--seed',a.seed,'--optimization',a.optimization]
 (a.output/'COMMAND.json').write_text(json.dumps(dict(command=command,actual_source=source.decode().strip(),optimization=a.optimization,seed=a.seed,expected_seconds=2400,fresh_source_only_provider_model_executions=0,original_provider_PREPARED_sha256=hashlib.sha256((provider/'PREPARED.json').read_bytes()).hexdigest()),indent=2)+'\n')
 with (a.output/'cohort.stdout').open('xb') as stdout,(a.output/'cohort.stderr').open('xb') as stderr:
  child=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr)
 child.check_returncode();q=json.loads((a.output/'observations/RESULT.json').read_bytes());assert q['passed']==15 and q['refused_or_censored']==0,'Individual refused/censored contexts remain not qualified; retain full artifact'

if __name__=='__main__':main()
