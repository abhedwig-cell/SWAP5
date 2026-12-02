"""Fresh actual original source provider; no old SDK or BUILD identity adoption."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,shutil
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water')]
import user_prepare

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();temp=Path(os.environ['RUNNER_TEMP']);provider=temp/'tillage44-original-provider';q=user_prepare.prepare(provider);assert q['original_model_executions']==0;user_prepare.validate(provider)
 shutil.copytree(provider,a.output/'original-provider');(a.output/'source').mkdir();subprocess.run(['git','archive','--format=zip','-o',str(a.output/'source/actual-producer-source.zip'),'HEAD','app','src','tools','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','.github/workflows/nomacro-active-tillage44-portable.yml'],cwd=R,check=True)
 (a.output/'actual-source.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD'],cwd=R));(a.output/'actual-tree.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=R));(a.output/'actual-workflow.yml').write_bytes((R/'.github/workflows/nomacro-active-tillage44-portable.yml').read_bytes())
 print('FRESH_ACTUAL_ORIGINAL_SOURCE_PROVIDER_ZERO_MODELS',a.optimization,hashlib.sha256((provider/'PREPARED.json').read_bytes()).hexdigest())

if __name__=='__main__':main()
