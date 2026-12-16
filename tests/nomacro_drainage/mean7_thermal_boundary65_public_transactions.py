"""Actual public rollback, exact replay, accept and disk recovery; no full replay."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
POLICY='original-tspack-v1'
from daily_coupling import CoupledDailyColumn
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','build','reference-work','profile','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--day',type=int,required=True);p.add_argument('--soil-table-policy',default=POLICY);p.add_argument('--water-polish-policy');a=p.parse_args()
 project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy,water_polish_policy=a.water_polish_policy)
 meta,_=m.validate_bundle(a.build,a.reference_work,project);original_build=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes())
 assert prior['actual_BUILD_sha256']==H(original_build) and prior['status']=='NEW_THERMAL_BOUNDARY65_MEAN7_FOURDAY_DAILY_PREFIX_CONSTITUENT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_ADDITIONAL_INTERFACE_SCIENCE_PENDING'
 rows=[json.loads(line) for line in (a.profile/'trajectory/daily.jsonl').read_bytes().splitlines()];assert len(rows)==(prior['days'] if 'days' in prior else prior['new_primary_days']) and len(prior['own_cold'])==1; rows={row['day']:row for row in rows}; assert a.day+1 in rows and a.day+2 in rows
 origin=a.profile/'trajectory'/f'accepted-column-1-day-{a.day}.zip';original_origin=origin.read_bytes();a.output.mkdir()
 q=dict(actual_model_producer=prior['actual_source'],status='RUNNING_CURRENT_THERMAL_BOUNDARY65_PUBLIC_INTERFACE_TRANSACTIONS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),method_sha256=H(Path(__file__).read_bytes()),actual_BUILD_sha256=H(original_build),actual_original_profile_result_sha256=H((a.profile/'RESULT.json').read_bytes()),actual_origin_sha256=H(original_origin),actual_public_window=[a.day,a.day+2],full_qualified_periods_reexecuted=0,execution_role='FOUR_SEPARATE_NEW_PUBLIC_INTERFACE_ONE_DAY_TRIALS_NOT_PRIMARY_COHORT',physical_Fortran_compiler_executions=0,support_C_compiler_commands=[],original_BUILD_or_native_bytes_rebound=False,water_polish_policy=project.water_polish_policy)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def compare(trial,index):
  actual={k:v for k,v in trial.budget.items() if k not in ('candidate_only','committed','revision','active_tillage_state','coupling')}
  expected={k:rows[index][k] for k in actual};assert actual==expected,[k for k in actual if actual[k]!=expected[k]]
 original_run=subprocess.run
 def observed_run(command,*args,**kwargs):
  compiler=Path(str(command[0])).stem.lower() if isinstance(command,(list,tuple)) and command else ''
  if compiler not in ('gcc','cc','clang','gfortran'):return original_run(command,*args,**kwargs)
  started=time.perf_counter();item=dict(command=list(map(str,command)),cwd=str(kwargs.get('cwd',Path.cwd())))
  if compiler=='gfortran':q['physical_Fortran_compiler_executions']+=1
  else:q['support_C_compiler_commands'].append(item)
  try:
   result=original_run(command,*args,**kwargs);item['returncode']=result.returncode;return result
  finally:item['seconds']=time.perf_counter()-started;save()
 subprocess.run=observed_run
 try:
  c=CoupledDailyColumn(a.build,a.reference_work,a.output/'public',project,'mean7-thermal-boundary65',origin=origin,day=a.day,adopt_native=True)
  trial=c.prepare();compare(trial,a.day+1);budget=trial.budget;assert c.day==a.day;c.discard(trial);assert c.day==a.day and origin.read_bytes()==original_origin
  replay=c.prepare();assert replay.budget==budget;c.accept(replay);assert c.day==a.day+1 and c.revision==1
  recovered=CoupledDailyColumn(a.build,a.reference_work,a.output/'recovered',project,'mean7-thermal-boundary65',origin=c.checkpoint,day=a.day+1)
  endpoint=recovered.prepare();compare(endpoint,a.day+2);state=endpoint.budget;recovered.discard(endpoint);assert recovered.day==a.day+1 and recovered.revision==1
  repeated=recovered.prepare();assert repeated.budget==state;recovered.accept(repeated);assert recovered.day==a.day+2 and recovered.revision==2
  with zipfile.ZipFile(recovered.checkpoint) as z,zipfile.ZipFile(a.profile/'trajectory'/f'accepted-column-1-day-{a.day+2}.zip') as reference:
   for name in ['result.end','macro.bin']:assert z.read(name)==reference.read(name),name
  assert origin.read_bytes()==original_origin and (a.build/'BUILD.json').read_bytes()==original_build
  assert q['physical_Fortran_compiler_executions']==0
  q.update(status='PUBLIC_THERMAL_BOUNDARY65_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS',public_endpoints=8,one_day_physical_trials=4,accepted_public_days=2,discard_no_state_advance=True,replay_exact=True,disk_recovery_following_day_exact=True,complete_native_endpoint_exact=True,actual_public_checkpoint=str(recovered.checkpoint))
 except Exception as error:q.update(status='FAILED_PUBLIC_MEAN7_TRANSACTIONS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:
  subprocess.run=original_run;q['support_C_compiler_executions']=len(q['support_C_compiler_commands']);save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
