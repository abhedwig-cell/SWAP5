"""Selected fresh coherent core build, same-worker isolation and v5 own cold."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve()
 assert out!=ROOT and ROOT not in out.parents;out.mkdir(parents=True,exist_ok=False)
 r=dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),commands=[],complete=False,native_limit_seconds=20,ordinary_compile_limit_seconds=20,known_large_backend_compile_limit_seconds=60,canonical_admitted=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 def execute(label,args):
  start=time.monotonic();c=[sys.executable,'-B',*map(str,args)];env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
  # This is orchestration, not a single model route. Every child model and
  # compiler has its own existing 20/60s cap; missing/censored children fail.
  p=subprocess.run(c,cwd=ROOT,capture_output=True,env=env)
  (out/(label+'.stdout')).write_bytes(p.stdout);(out/(label+'.stderr')).write_bytes(p.stderr)
  r['commands'].append(dict(label=label,argv=c,returncode=p.returncode,orchestration_seconds=time.monotonic()-start));persist();assert p.returncode==0,p.stderr.decode(errors='replace')
 for opt in ('O0','O2'):
  execute(opt+'-default',['tests/macro_core/run.py','--opt',opt,'--common-arithmetic','--build-dir',out/(opt+'-build-default'),'--result-dir',out/(opt+'-default')])
  execute(opt+'-composition',['tests/macro_integration05/composition.py','--cache',out/(opt+'-default/result.json'),'--build-dir',out/(opt+'-build-composition'),'--output',out/(opt+'-composition')])
  execute(opt+'-cold',['tests/macro_integration05/cold.py','--cache',out/(opt+'-composition/result.json'),'--output',out/(opt+'-cold')])
 for name in ('composition','cold'):
  before=json.loads((out/('O0-'+name)/'result.json').read_bytes());after=json.loads((out/('O2-'+name)/'result.json').read_bytes());assert before['complete']and after['complete']and before['files']==after['files']
 r.update(complete=True,coherent_fresh_O0_O2_build=True,one_backend_independent_off_on_off_owners_exact=True,v5_own_cold_exact=True,O0_O2_complete_images_exact=True);persist();print(json.dumps(r,indent=2))
if __name__=='__main__':main()
