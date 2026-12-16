"""Fresh host-native provider, bounded changed-physics application tests only."""
from pathlib import Path
import argparse,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from app.soil_energy08 import original_project as model
from application import qualification
from internal import qualify as internal_qualify

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False)
 def call(script,*args):subprocess.run([sys.executable,'-B',str(ROOT/script),*map(str,args)],cwd=ROOT,check=True,timeout=900)
 call('tests/nomacro_energy08/run.py','--opt',a.opt,'--output',out/'core')
 internal_qualify(out/'internal',a.opt)
 call('tools/solute/run_water.py','--no-macro-release','--prepare-sources','--reference-work',out/'provider')
 case=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook';forcing=ROOT/'tests/nomacro_energy08/fixtures/warm_reservoir.dat'
 call('tools/solute/run_original_project.py','--project',case,'--reference-work',out/'provider','--build-only','--kernel-opt',a.opt,'--donor-opt',a.opt,'--output',out/'parent')
 model.build(out/'parent',out/'provider/build',out/'energy',a.opt,case)
 qualification(out/'energy',case,forcing,out/'application')
if __name__=='__main__':main()
