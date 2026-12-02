"""Targeted controls on literal retained portable hosts; no whole period replay."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from active_tillage47_transactions import controls as transactions
from active_tillage47_public_refusals import controls as refusals
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',required=True)
 for n in ('observed','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir();sdk=Path(os.environ['RUNNER_TEMP'])/'tillage47-original-provider'
 assert not sdk.exists();shutil.copytree(a.observed/'original-provider',sdk)
 # Artifact ZIP permissions are not executable; only restore the program mode.
 for name in ('day_donor','day_kernel'):
  for path in (a.observed/'builds').rglob(name):path.chmod(0o700)
 source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 (a.output/'actual-source.txt').write_text(source+'\n');(a.output/'source').mkdir()
 subprocess.run(['git','archive','--format=zip','-o',str(a.output/'source/actual-control-source.zip'),'HEAD','app','src','tools','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','.github/workflows/nomacro-active-tillage47-controls.yml'],cwd=R,check=True)
 subprocess.run([sys.executable,'-B',str(R/'tests/nomacro_drainage/active_tillage47_portable_deep_reader.py'),'--optimization',a.optimization,'--batch',str(a.observed/'observations/BATCH.json'),'--reference-work',str(sdk),'--output',str(a.output/'deep')],cwd=R,check=True)
 batch=json.loads((a.observed/'observations/BATCH.json').read_bytes());records=[]
 for case,day in [(f'model{m}-redist{r}-calendar-depths{h}'+('-future' if future else ''),d) for h in (3,4,5) for m,r,future,d in [(1,2,False,4),(3,1,False,8),(3,1,False,14),(3,1,False,29),(3,2,True,5)]]:
  item=next(v for v in batch['contexts'] if v['case']==case);profile=Path(item['runtime']);build=Path(item['bundle']);inputs=a.observed/'inputs'/case
  assert profile.is_relative_to(a.observed) and build.is_relative_to(a.observed)
  before=SHA((build/'BUILD.json').read_bytes())
  trial=transactions(inputs,build,sdk,profile,a.output/f'{case}-day{day}-public',day)
  refused=refusals(inputs,build,sdk,profile/'trajectory'/f'accepted-column-1-day-{day+1}.zip',a.output/f'{case}-day{day+1}-preflight',True,day+1)
  assert SHA((build/'BUILD.json').read_bytes())==before
  records.append(dict(case=case,origin_day=day,public=trial,preflight=refused))
  print('GENUINE_PORTABLE_MULTITYPE_PUBLIC_TRANSITION_AND_PREFLIGHT_PASS',case,day,flush=True)
 (a.output/'RESULT.json').write_text(json.dumps(dict(contexts=records,actual_observer=source,compiler_executions=0,full_qualified_periods_reexecuted=0,original_source_BUILD_or_native_rebound=False),indent=2)+'\n')

if __name__=='__main__':main()
