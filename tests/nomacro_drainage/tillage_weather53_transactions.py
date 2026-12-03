"""Fresh current-reader public transactions; no full qualified period replay."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from explicit_bottom9_runtime import m
from daily_coupling import CoupledDailyColumn
from active_tillage43 import SATURATED_POLICY as POLICY
SHA=lambda b:hashlib.sha256(b).hexdigest()

def controls(inputs,build,reference,prior_profile,out,origin_day=14,water_polish_policy='strict-water-always-polish-v1'):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();prior=json.loads((prior_profile/'RESULT.json').read_bytes())
 from tillage_weather53_host_science import observe
 qualified=observe(prior_profile,Path(prior['build_root']),inputs)
 from tillage_weather53_root_science import observe as observe_root
 qualified_root=observe_root(prior_profile,inputs,Path(prior['build_root']))
 assert 1<=origin_day<=prior['days']-2
 project=m.e.load(inputs,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=POLICY,water_polish_policy=water_polish_policy);meta,_=m.validate_bundle(build,reference,project)
 full=Path(prior['reused_actual_warm_profile']['path'])/'trajectory' if prior.get('reused_actual_warm_profile') else prior_profile/'trajectory';rows=[json.loads(line) for line in (full/'daily.jsonl').read_bytes().splitlines()]
 out.mkdir();q=dict(status='RUNNING_CURRENT_GENERAL_CALENDAR_TILLAGE_PUBLIC_TRANSACTIONS',actual_observer=head,actual_current_reader_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),actual_original_comparison_BUILD_sha256=prior['actual_BUILD_sha256'],actual_original_comparison_producer=prior['actual_binary_producer_source'],actual_input_inventory=meta['inputs'],full_qualified_periods_reexecuted=0,original_checkpoint_or_BUILD_rebound=False,compiler_executions=0,water_polish_policy=water_polish_policy,qualified_original_science=qualified,qualified_root_custody=qualified_root)
 save=lambda:(out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');save()
 def compare(trial,index):
  actual={k:v for k,v in trial.budget.items() if k not in ('candidate_only','committed','revision','active_tillage_state','coupling')};expected={k:rows[index][k] for k in actual};assert actual==expected,[k for k in actual if actual[k]!=expected[k]]
 try:
  origin=full/f'accepted-column-1-day-{origin_day}.zip';original_origin_sha256=SHA(origin.read_bytes())
  with zipfile.ZipFile(origin) as z:original_binding=json.loads(z.read('checkpoint.json'))['binding']
  if original_binding!=meta['binding']:
   from active_tillage48_current_reader import current_origin
   origin,seam=current_origin(inputs,build,reference,project,prior,full,origin_day,out/'current-reader-origin')
   q['actual_current_reader_origin']=seam
  actual_origin_sha256=SHA(origin.read_bytes())
  c=CoupledDailyColumn(build,reference,out/'external',project,'tillage48-original-output',origin=origin,day=origin_day,adopt_native=True)
  trial=c.prepare();compare(trial,origin_day);trial_raw=trial.budget;assert c.day==origin_day;c.discard(trial);assert c.day==origin_day and SHA(origin.read_bytes())==actual_origin_sha256
  replay=c.prepare();assert replay.budget==trial_raw;c.accept(replay);assert c.day==origin_day+1 and c.revision==1
  with zipfile.ZipFile(c.checkpoint) as z:first_macro=z.read('macro.bin');first_manifest=json.loads(z.read('checkpoint.json'))
  assert first_manifest['binding']==c.binding
  recovered=CoupledDailyColumn(build,reference,out/'recovered',project,'tillage48-original-output',origin=c.checkpoint,day=origin_day+1)
  endpoint=recovered.prepare();compare(endpoint,origin_day+1);recovered.discard(endpoint);assert recovered.day==origin_day+1 and recovered.revision==1
  assert SHA((full/f'accepted-column-1-day-{origin_day}.zip').read_bytes())==original_origin_sha256
  q.update(status='CURRENT_GENERAL_CALENDAR_TILLAGE_PUBLIC_DISCARD_EXACT_REPLAY_ACCEPT_AND_DISK_RECOVERY_PASS',discard_no_state_advance=True,replay_exact=True,accept_exact=True,recovered_following_day_exact=True,genuine_current_native_sha256=SHA(first_macro),physical_days_per_trial=[1,1,1],accepted_current_reader_days=1,public_endpoints=4,origin_day=origin_day,original_origin_sha256=original_origin_sha256,actual_public_origin_sha256=actual_origin_sha256,actual_current_reader_checkpoint=str(c.checkpoint))
 except Exception as error:q.update(status='FAILED_CURRENT_GENERAL_CALENDAR_TILLAGE_PUBLIC_TRANSACTIONS_NOT_QUALIFIED',error=repr(error));raise
 finally:save()
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head
 return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--origin-day',type=int,default=14);p.add_argument('--water-polish-policy',default='strict-water-always-polish-v1')
 for n in ('input','bundle','reference-work','prior-profile','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(controls(a.input,a.bundle,a.reference_work,a.prior_profile,a.output,a.origin_day,a.water_polish_policy)['status'])
