"""Fresh current-reader compiled/public controls of exact original CI artifacts."""
from pathlib import Path
from datetime import date
import argparse,hashlib,json,os,shutil,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
import user_prepare
from frost_boundary_git_archive import GitArchiveSource
from active_tillage48_transactions import controls as transactions
from active_tillage48_public_refusals import controls as refusals
from active_tillage48_compiled_refusals import controls as compiled
from active_tillage48_current_reader import exact_program
from active_tillage43 import table
SHA=lambda b:hashlib.sha256(b).hexdigest()
DATA='52f586c9f45346f7dfbc627fa43c451cdf2dd5dd'
PRODUCER='958f63f1c907ccae6bae355660db63856ee4a7c4'

def targets(seed,lookup):
 if seed=='model1-redist1-calendar-depths5':return [(1,8,6),(0,7,32)]
 if seed=='model1-redist2-calendar-depths5':return [(0,2,32),(0,3,9),(0,4,19),(0,5,6)]
 if seed=='model2-redist1-calendar-depths5':return [(1,5,6),(0,3,9)]
 if seed=='model2-redist2-calendar-depths5':return [(0,2,32)]
 if seed=='model3-redist1-calendar-depths5':return [(0,3,day) for day in (10,16,31)]+[(1,2,day) for day in (10,16,31)]
 if seed=='model3-redist2-calendar-depths5':return [(1,4,19),(1,7,32)]
 assert seed=='model3-redist2-calendar-depths5-future'
 row=lookup[(0,3)];profile=Path(row['profiles'][-1]['actual_profile']);q=json.loads((profile/'RESULT.json').read_bytes());text=(Path(q['input_root'])/'swap.swp').read_text(encoding='cp1252')
 from explicit_bottom9_runtime import m
 project=m.e.load(q['input_root'],original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference='tillage-saturated-redistribution-reference48-v1',water_polish_policy=row['selection']['water_polish_policy'])
 first=min((date.fromisoformat(v['DATE_TILLAGE'].strip("'\""))-date.fromisoformat(project.start_date)).days+1 for v in table(text,'DATE_TILLAGE'));assert 1<first<31
 return [(drain,bottom,day) for drain,bottom in ((0,3),(1,8)) for day in (first-1,first+2)]

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--seed',required=True)
 for name in ('observed','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();a.output.mkdir()
 q=dict(status='RUNNING_CURRENT48_PORTABLE_COMPILED_AND_PUBLIC_CONTROLS',actual_observer_source=head,original_producer=PRODUCER,original_data=DATA,optimization=a.optimization,seed=a.seed,contexts=[],builds=[],full_qualified_periods_reexecuted=0,original_SOURCE_BUILD_or_native_rebound=False)
 def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 try:
  assert not subprocess.check_output(['git','diff','--name-only',PRODUCER,head,'--','app','src','tools','reference'],cwd=R)
  index=json.loads((R/'integration/f-ci/nomacro-complete01/TILLAGE48_UBUNTU_ORIGINAL_ARTIFACT_INDEX_V1.json').read_bytes());item=next(v for v in index['artifacts'] if v['optimization']==a.optimization and v['seed']==a.seed);manifest=json.loads((GitArchiveSource(R,DATA)/(item['stem']+'.json')).read_bytes());assert manifest['sha256']==item['sha256'] and manifest['artifact_id']==item['artifact_id']
  expected={n for n in manifest['members'] if not n.endswith('/')};actual={p.relative_to(a.observed).as_posix() for p in a.observed.rglob('*') if p.is_file()};assert expected==actual,('Changed extracted original artifact inventory',len(expected),len(actual))
  for name in expected:
   raw=(a.observed/name).read_bytes();record=manifest['members'][name];assert len(raw)==record['bytes'] and SHA(raw)==record['sha256'],name
  assert (a.observed/'actual-source.txt').read_text().strip()==PRODUCER
  assert a.observed==Path(os.environ['RUNNER_TEMP'])/'tillage48','Restore actual original absolute paths, preserving original metadata; no path rebinding'
  q['exact_original_artifact_inventory_verified']=True;q['artifact']=item;save()
  for name in ('day_donor','day_kernel'):
   for path in (a.observed/'builds').rglob(name):path.chmod(0o700)
  q['executable_mode_restored_after_artifact_extraction']=True
  sdk=Path(os.environ['RUNNER_TEMP'])/'tillage48-original-provider';assert not sdk.exists();prepared=user_prepare.prepare(sdk);assert prepared['original_model_executions']==0;user_prepare.validate(sdk);shutil.copytree(sdk,a.output/'current-provider')
  q['fresh_source_only_provider_preparation']=prepared;q['fresh_source_only_provider_model_executions']=0;q['actual_current_PREPARED_sha256']=SHA((sdk/'PREPARED.json').read_bytes());q['original_PREPARED_sha256']=SHA((a.observed/'original-provider/PREPARED.json').read_bytes());save()
  (a.output/'source').mkdir();subprocess.run(['git','archive','--format=zip','-o',str(a.output/'source/actual-control-source.zip'),'HEAD','app','src','tools','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','.github/workflows/nomacro-tillage48-controls.yml'],cwd=R,check=True)
  (a.output/'actual-source.txt').write_text(head+'\n');(a.output/'actual-tree.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=R));(a.output/'actual-workflow.yml').write_bytes((R/'.github/workflows/nomacro-tillage48-controls.yml').read_bytes())
  batch=json.loads((a.observed/'observations/RESULT.json').read_bytes());assert batch['passed']==15 and batch['refused_or_censored']==0
  lookup={(c['selection']['drainage'],c['selection']['bottom']):c for c in batch['contexts']};selected=targets(a.seed,lookup);readers={}
  for drain,bottom,day in selected:
   original=lookup[(drain,bottom)];profile=Path(original['profiles'][-1]['actual_profile']);prior=json.loads((profile/'RESULT.json').read_bytes());inputs=Path(prior['input_root']);case=original['case'];water=original['selection']['water_polish_policy']
   assert profile.is_relative_to(a.observed) and inputs.is_relative_to(a.observed) and Path(prior['build_root']).is_relative_to(a.observed)
   if case not in readers:
    target=a.output/'current-readers'/case;target.mkdir(parents=True);bundle=target/'bundle';command=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER','--experimental-project',str(inputs),'--original-output','--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1','--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--experimental-water-polish-policy',water,'--reference-work',str(sdk),'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',str(bundle)];start=time.perf_counter()
    with (target/'build.stdout').open('xb') as stdout,(target/'build.stderr').open('xb') as stderr:child=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=300)
    q['builds'].append(dict(case=case,command=command,actual_producer=head,returncode=child.returncode,seconds=time.perf_counter()-start));save();child.check_returncode();readers[case]=bundle
   bundle=readers[case];bridge=exact_program(Path(prior['build_root']),bundle,PRODUCER);label=f'{len(q["contexts"]):02d}-b{bottom}-d{day}'
   native=compiled(inputs,bundle,sdk,profile,a.output/(label+'-native'),day,water)
   public=transactions(inputs,bundle,sdk,profile,a.output/(label+'-public'),day,water)
   preflight=refusals(inputs,bundle,sdk,Path(public['actual_current_reader_checkpoint']),a.output/(label+'-preflight'),False,day+1,water)
   q['contexts'].append(dict(case=case,drainage=drain,bottom=bottom,origin_day=day,water_polish_policy=water,actual_original_runtime_producer=prior['actual_binary_producer_source'],actual_current_reader_producer=head,exact_original_current_program_bridge=bridge,compiled=native,public=public,preflight=preflight));save();print('GENUINE_CURRENT48_COMPILED_PUBLIC_AND_EARLY_PREFLIGHT_PASS',a.optimization,case,day,flush=True)
  q.update(status='CURRENT48_PORTABLE_COMPILED_PUBLIC_AND_EARLY_PREFLIGHT_CONTEXTS_PASS',reader_build_driver_executions=len(q['builds']),compiled_native_refusals=sum(not v['ready'] for c in q['contexts'] for v in c['compiled']['controls']),compiled_genuine_controls=sum(v['ready'] for c in q['contexts'] for v in c['compiled']['controls']),public_interface_endpoints=sum(c['public']['public_endpoints'] for c in q['contexts']),early_whole_public_refusals=sum(len(c['preflight']['controls']) for c in q['contexts']));save()
 except Exception as error:q.update(status='FAILED_CURRENT48_PORTABLE_CONTROLS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());save();raise

if __name__=='__main__':main()
