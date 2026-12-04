"""New-policy120-day public discard/replay/recovery; no primary replay."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from external_coefficients55 import POLICY
from daily_coupling import CoupledDailyColumn
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','build','reference-work','profile','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--soil-table-policy',default=POLICY);p.add_argument('--water-polish-policy');a=p.parse_args()
 project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy,water_polish_policy=a.water_polish_policy)
 meta,_=m.validate_bundle(a.build,a.reference_work,project);original_build=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes())
 assert prior['actual_BUILD_sha256']==H(original_build) and prior['status']=='BOUNDED_EXTERNAL_PROCESS57_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED'
 rows=[json.loads(line) for line in (a.profile/'trajectory/daily.jsonl').read_bytes().splitlines()];assert len(rows)==prior['days']==120 and len(prior['own_cold'])==3
 origin=a.profile/'trajectory/accepted-column-1-day-114.zip';original_origin=origin.read_bytes();a.output.mkdir()
 q=dict(status='RUNNING_PUBLIC_PROCESS57_TRANSACTIONS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),method_sha256=H(Path(__file__).read_bytes()),actual_BUILD_sha256=H(original_build),actual_full120_result_sha256=H((a.profile/'RESULT.json').read_bytes()),actual_origin_sha256=H(original_origin),full_qualified_periods_reexecuted=0,physical_Fortran_compiler_executions=0,support_C_compiler_commands=[],original_BUILD_or_native_bytes_rebound=False,water_polish_policy=project.water_polish_policy)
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
  c=CoupledDailyColumn(a.build,a.reference_work,a.output/'public',project,'nearest57',origin=origin,day=114,adopt_native=True)
  trial=c.prepare();compare(trial,114);budget=trial.budget;assert c.day==114;c.discard(trial);assert c.day==114 and origin.read_bytes()==original_origin
  replay=c.prepare();assert replay.budget==budget;c.accept(replay);assert c.day==115 and c.revision==1
  with zipfile.ZipFile(c.checkpoint) as z,zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-115.zip') as reference:
   for name in ['result.end','macro.bin']:assert z.read(name)==reference.read(name),name
  recovered=CoupledDailyColumn(a.build,a.reference_work,a.output/'recovered',project,'nearest57',origin=c.checkpoint,day=115)
  endpoint=recovered.prepare();compare(endpoint,115);state=endpoint.budget;recovered.discard(endpoint);assert recovered.day==115 and recovered.revision==1
  repeated=recovered.prepare();assert repeated.budget==state;recovered.accept(repeated);assert recovered.day==116 and recovered.revision==2
  for day in (117,118):
   next_day=recovered.prepare();compare(next_day,day-1);recovered.accept(next_day);assert recovered.day==day and recovered.revision==day-114
  with zipfile.ZipFile(recovered.checkpoint) as z,zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-118.zip') as reference:
   for name in ['result.end','macro.bin']:assert z.read(name)==reference.read(name),name
  assert origin.read_bytes()==original_origin and (a.build/'BUILD.json').read_bytes()==original_build
  assert q['physical_Fortran_compiler_executions']==0
  q.update(status='PUBLIC_NEAREST57_120DAY_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS',public_endpoints=12,one_day_physical_trials=6,accepted_public_days=4,actual_public_window=[114,118],original_Linux115_and_Windows116_failure_interfaces_exercised=True,discard_no_state_advance=True,replay_exact=True,disk_recovery_following_day_exact=True,complete_native_endpoint_exact=True,actual_public_checkpoint=str(recovered.checkpoint))
 except Exception as error:q.update(status='FAILED_PUBLIC_PROCESS57_TRANSACTIONS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:
  subprocess.run=original_run;q['support_C_compiler_executions']=len(q['support_C_compiler_commands']);save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
