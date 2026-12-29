"""Targeted controls on literal retained portable hosts; no whole period replay."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from active_tillage47_transactions import controls as transactions
from active_tillage47_public_refusals import controls as refusals
SHA=lambda b:hashlib.sha256(b).hexdigest()

def build_readers(input_root,reference,optimization,root):
 root.mkdir();records=[]
 for h in (3,4,5):
  for model,redist,future in [(1,2,False),(3,1,False),(3,2,True)]:
   case=f'model{model}-redist{redist}-calendar-depths{h}'+('-future' if future else '')
   target=root/case;target.mkdir();command=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER','--experimental-project',str(input_root/case),'--original-output','--experimental-tillage-reference','tillage-density-hydraulic-reference38-v1','--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--reference-work',str(reference),'--build-only','--donor-opt',optimization,'--kernel-opt',optimization,'--output',str(target/'bundle')]
   with (target/'build.stdout').open('xb') as stdout,(target/'build.stderr').open('xb') as stderr:
    result=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=300)
   result.check_returncode();records.append(dict(case=case,command=command,actual_BUILD_sha256=SHA((target/'bundle/BUILD.json').read_bytes())))
   print('CURRENT_GENERAL_CALENDAR_READER_BUILD_COMPLETE',optimization,case,flush=True)
 (root/'BUILDS.json').write_text(json.dumps(dict(contexts=records,actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),build_driver_executions=len(records),full_qualified_periods_reexecuted=0),indent=2)+'\n')
 return records

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',required=True);p.add_argument('--fresh-provider',action='store_true')
 for n in ('observed','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir();sdk=Path(os.environ['RUNNER_TEMP'])/'tillage47-original-provider'
 assert not sdk.exists()
 provider_preparation=None
 if a.fresh_provider:
  sys.path.insert(0,str(R/'app/hybrid_water'));import user_prepare
  original=json.loads((a.observed/'original-provider/PREPARED.json').read_bytes())
  context=dict(original_provider_PREPARED_sha256=SHA((a.observed/'original-provider/PREPARED.json').read_bytes()),original_toolchain=original['toolchain'],actual_current_toolchain=user_prepare.toolchain(),original_provider_manifest_rewritten=False)
  (a.output/'TOOLCHAIN_CONTEXT.json').write_text(json.dumps(context,indent=2)+'\n')
  provider_preparation=user_prepare.prepare(sdk);assert provider_preparation['original_model_executions']==0
  user_prepare.validate(sdk);shutil.copytree(sdk,a.output/'current-provider')
 else:shutil.copytree(a.observed/'original-provider',sdk)
 # Artifact ZIP permissions are not executable; only restore the program mode.
 for name in ('day_donor','day_kernel'):
  for path in (a.observed/'builds').rglob(name):path.chmod(0o700)
 source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 (a.output/'actual-source.txt').write_text(source+'\n');(a.output/'source').mkdir()
 subprocess.run(['git','archive','--format=zip','-o',str(a.output/'source/actual-control-source.zip'),'HEAD','app','src','tools','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','.github/workflows/nomacro-active-tillage47-controls.yml','.github/workflows/nomacro-active-tillage47-controls-current-provider.yml'],cwd=R,check=True)
 readers=a.output/'current-readers';build_records=build_readers(a.observed/'inputs',sdk,a.optimization,readers)
 subprocess.run([sys.executable,'-B',str(R/'tests/nomacro_drainage/active_tillage47_portable_deep_reader.py'),'--optimization',a.optimization,'--batch',str(a.observed/'observations/BATCH.json'),'--reference-work',str(sdk),'--reader-build-root',str(readers),'--output',str(a.output/'deep')],cwd=R,check=True)
 batch=json.loads((a.observed/'observations/BATCH.json').read_bytes());records=[]
 for case,day in [(f'model{m}-redist{r}-calendar-depths{h}'+('-future' if future else ''),d) for h in (3,4,5) for m,r,future,d in [(1,2,False,4),(3,1,False,8),(3,1,False,14),(3,1,False,29),(3,2,True,5)]]:
  item=next(v for v in batch['contexts'] if v['case']==case);profile=Path(item['runtime']);build=readers/case/'bundle';inputs=a.observed/'inputs'/case
  assert profile.is_relative_to(a.observed) and Path(item['bundle']).is_relative_to(a.observed)
  before=SHA((build/'BUILD.json').read_bytes())
  trial=transactions(inputs,build,sdk,profile,a.output/f'{case}-day{day}-public',day)
  refused=refusals(inputs,build,sdk,Path(trial['actual_current_reader_checkpoint']),a.output/f'{case}-day{day+1}-preflight',False,day+1)
  assert SHA((build/'BUILD.json').read_bytes())==before
  records.append(dict(case=case,origin_day=day,public=trial,preflight=refused))
  print('GENUINE_PORTABLE_MULTITYPE_PUBLIC_TRANSITION_AND_PREFLIGHT_PASS',case,day,flush=True)
 (a.output/'RESULT.json').write_text(json.dumps(dict(contexts=records,actual_observer=source,current_reader_builds=build_records,build_driver_executions=len(build_records),fresh_source_only_provider_preparations=int(a.fresh_provider),actual_current_provider_preparation=provider_preparation,full_qualified_periods_reexecuted=0,original_source_BUILD_or_native_rebound=False),indent=2)+'\n')

if __name__=='__main__':main()
