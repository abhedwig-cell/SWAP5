"""Only the two existing canonical root contracts affected by the result type."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
from run import ROOT,FC,sha
sys.path.insert(0,str(ROOT/'tests/modularity'))
import run_modular_tests as existing

class BoundedSession(existing.Session):
 def command(self,args,cwd,label,input_bytes=None):
  limit=60 if label=='compile'and any('mod_fmr_serialized_reference_backend.f90'in str(x)or'mod_fmr_production_application_bootstrap.f90'in str(x)for x in args)else 20
  start=time.perf_counter();event=dict(command=list(map(str,args)),limit_seconds=limit)
  index=len(self.events);prefix=self.out/f'{index:05d}-{label}'
  if input_bytes is not None:prefix.with_suffix('.stdin').write_bytes(input_bytes);event['stdin_sha256']=hashlib.sha256(input_bytes).hexdigest()
  try:c=subprocess.run(args,cwd=cwd,capture_output=True,input=input_bytes,timeout=limit)
  except subprocess.TimeoutExpired as e:
   event.update(wall_seconds=time.perf_counter()-start,returncode=None,censored=True)
   prefix.with_suffix('.stdout').write_bytes(e.stdout or b'');prefix.with_suffix('.stderr').write_bytes(e.stderr or b'');self.events.append(event);existing.write(self.out/'FAILED.json',self.events);raise
  event.update(wall_seconds=time.perf_counter()-start,returncode=c.returncode)
  prefix.with_suffix('.stdout').write_bytes(c.stdout);prefix.with_suffix('.stderr').write_bytes(c.stderr)
  event['stdout_sha256']=hashlib.sha256(c.stdout).hexdigest();self.events.append(event)
  if c.returncode:existing.write(self.out/'FAILED.json',self.events);raise RuntimeError('Existing contract/compiler failed: '+str(prefix))
  return c.stdout,event

def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=('O0','O2'),required=True)
 for key in ('build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 assert ROOT not in out.parents and ROOT not in a.build_dir.resolve().parents
 os.environ['PATH']=str(FC.parent)+os.pathsep+os.environ.get('PATH','')
 s=BoundedSession(a.build_dir);assert sha(s.compiler)==sha(FC)
 r=dict(scope='Unchanged existing canonical root_contract/root_oxygen drivers and oracles, selected by exact source closure intersection with the changed solver result type. Focused physical/interface evidence only, not whole canonical admission.',optimization=a.opt,source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),harness_sha256=sha(__file__),compiler_sha256=sha(FC),records=[],complete=False)
 def persist():
  r['events']=s.events;(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
  for f in s.out.glob('*-science.*'):
   if f.is_file():(out/f.name).write_bytes(f.read_bytes())
  for record in r['records']:
   for name,expected in record['inputs'].items():
    source=ROOT/name;assert sha(source)==expected
    (out/(expected+'-'+source.name)).write_bytes(source.read_bytes())
 try:
  for case in ('root_contract','root_oxygen'):
   r['records'].append(s.execute(case,int(a.opt[1:])));persist()
 except Exception as e:r.update(outcome='CENSORED'if isinstance(e,subprocess.TimeoutExpired)else'CONTRACT_OR_BUILD_REFUSAL',error=str(e));persist();raise
 r.update(complete=True,outcome='COMPLETED',canonical_admitted=False,full_macro_goal_achieved=False);persist();print(a.opt,'EXISTING_AFFECTED_CANONICAL_ROOT_CONTRACTS_PASS')

if __name__=='__main__':main()
