"""Actual public rollback, exact replay, accept and disk recovery; no full replay."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,traceback,zipfile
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
 assert prior['actual_BUILD_sha256']==H(original_build) and prior['status']=='BOUNDED_EXTERNAL_COEFFICIENT56_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED'
 rows=[json.loads(line) for line in (a.profile/'trajectory/daily.jsonl').read_bytes().splitlines()];assert len(rows)==prior['days']==35 and len(prior['own_cold'])==3
 origin=a.profile/'trajectory/accepted-column-1-day-7.zip';original_origin=origin.read_bytes();a.output.mkdir()
 q=dict(status='RUNNING_PUBLIC_COEFFICIENT56_TRANSACTIONS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),method_sha256=H(Path(__file__).read_bytes()),actual_BUILD_sha256=H(original_build),actual_full35_result_sha256=H((a.profile/'RESULT.json').read_bytes()),actual_origin_sha256=H(original_origin),full_qualified_periods_reexecuted=0,compiler_executions=0,original_BUILD_or_native_bytes_rebound=False,water_polish_policy=project.water_polish_policy)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def compare(trial,index):
  actual={k:v for k,v in trial.budget.items() if k not in ('candidate_only','committed','revision','active_tillage_state','coupling')}
  expected={k:rows[index][k] for k in actual};assert actual==expected,[k for k in actual if actual[k]!=expected[k]]
 try:
  c=CoupledDailyColumn(a.build,a.reference_work,a.output/'public',project,'coefficient56',origin=origin,day=7,adopt_native=True)
  trial=c.prepare();compare(trial,7);budget=trial.budget;assert c.day==7;c.discard(trial);assert c.day==7 and origin.read_bytes()==original_origin
  replay=c.prepare();assert replay.budget==budget;c.accept(replay);assert c.day==8 and c.revision==1
  recovered=CoupledDailyColumn(a.build,a.reference_work,a.output/'recovered',project,'coefficient56',origin=c.checkpoint,day=8)
  endpoint=recovered.prepare();compare(endpoint,8);state=endpoint.budget;recovered.discard(endpoint);assert recovered.day==8 and recovered.revision==1
  repeated=recovered.prepare();assert repeated.budget==state;recovered.accept(repeated);assert recovered.day==9 and recovered.revision==2
  with zipfile.ZipFile(recovered.checkpoint) as z,zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-9.zip') as reference:
   for name in ['result.end','macro.bin']:assert z.read(name)==reference.read(name),name
  assert origin.read_bytes()==original_origin and (a.build/'BUILD.json').read_bytes()==original_build
  q.update(status='PUBLIC_COEFFICIENT56_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS',public_endpoints=8,one_day_physical_trials=4,accepted_public_days=2,discard_no_state_advance=True,replay_exact=True,disk_recovery_following_day_exact=True,complete_native_endpoint_exact=True,actual_public_checkpoint=str(recovered.checkpoint))
 except Exception as error:q.update(status='FAILED_PUBLIC_COEFFICIENT56_TRANSACTIONS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
