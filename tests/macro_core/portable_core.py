"""One fixed portable module/interface/application gate, no Andelst campaign."""
import argparse,json,os,subprocess,sys
from pathlib import Path
from run import ROOT,FC,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 out=a.output.resolve();assert ROOT not in out.parents and out!=ROOT;out.mkdir(parents=True,exist_ok=False)
 r=dict(scope='Bounded hydraulic-potential-wall-v5 optional core and independent manufactured production application; excludes original multi-table ordinary-drainage/thermal equivalence and canonical admission.',physical_operator='hydraulic-potential-wall-v5',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),compiler=str(FC),compiler_sha256=sha(FC),native_limit_seconds=20,routes={},complete=False,canonical_admitted=False,full_macro_goal_achieved=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 for opt in ('O0','O2'):
  base=out/opt;base.mkdir()
  stages=[('default','run.py',['--opt',opt,'--common-arithmetic']),('representative','representative_core.py',['--wet-wall','--matrix-phase','--hydraulic-wall','--cache',base/'default/result.json']),('independent','independent_application.py',['--matrix-phase','--hydraulic-wall','--cache',base/'default/result.json']),('canonical-root','canonical_feedback.py',['--opt',opt]),('canonical-bootstrap','canonical_bootstrap.py',['--opt',opt,'--caller-no-inline'])]
  for name,script,extra in stages:
   args=[sys.executable,'-B',ROOT/'tests/macro_core'/script,*extra,'--build-dir',base/(name+'-build'),'--result-dir',base/name]
   # Each producer owns explicit20s native and20/60s compiler caps. No model
   # subprocess is hidden behind an uncapped shell command here.
   completed=subprocess.run([str(x)for x in args],cwd=ROOT,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
   (base/(name+'.stdout')).write_text(completed.stdout);(base/(name+'.stderr')).write_text(completed.stderr)
   r['routes'][opt+'-'+name]=dict(argv=[str(x)for x in args],returncode=completed.returncode);persist()
   assert completed.returncode==0,(opt,name,completed.stderr[-3000:])
   d=json.loads((base/name/'result.json').read_text());assert d['complete']
   if name in('representative','independent'):assert d['consistent_matrix_phase']and d['hydraulic_potential_wall']
   r['routes'][opt+'-'+name]['receipt_sha256']=sha(base/name/'result.json');persist()
 for name in ('default','representative','independent'):
  x=json.loads((out/'O0'/name/'result.json').read_text());y=json.loads((out/'O2'/name/'result.json').read_text())
  assert x['files']==y['files'],name
 x=json.loads((out/'O0/canonical-root/result.json').read_text());y=json.loads((out/'O2/canonical-root/result.json').read_text())
 assert {r['case']:r['stdout_sha256']for r in x['records']}=={r['case']:r['stdout_sha256']for r in y['records']}
 x=json.loads((out/'O0/canonical-bootstrap/result.json').read_text());y=json.loads((out/'O2/canonical-bootstrap/result.json').read_text());assert x['stable_lines']==y['stable_lines']
 r['affected_canonical_owner_gates_complete']=True
 r.update(complete=True,own_cold_and_O0_O2_native_exact=True);persist();print('PORTABLE_OPTIONAL_MACRO_CORE_BOUNDED_PASS')
if __name__=='__main__':main()
