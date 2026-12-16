"""Current paired-unit public transactions and authentic foreign-binding refusal."""
from pathlib import Path
import hashlib,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from daily_coupling import CoupledDailyColumn
H=lambda raw:hashlib.sha256(raw).hexdigest()


def controls(profile,foreign_profile,reference,out):
 profile,foreign_profile,out=map(Path,(profile,foreign_profile,out));prior=json.loads((profile/'RESULT.json').read_bytes())
 assert prior['status']=='BOUNDARY_UNIT50_THREE_DAY_PHYSICAL_DECIMAL_BUDGET_EXACT_NATIVE_OWN_COLD_AND_USER_OUTPUT_PASS_NOT_ADMITTED'
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','diff','--name-only',prior['actual_binary_producer_source'],head,'--','app','src','tools','reference'],cwd=R)
 inputs=Path(prior['input_root']);bundle=Path(prior['build_root']);project=m.e.load(inputs,original_output=True,time_step_policy='original-adaptive-day-seed-v1');meta,_=m.validate_bundle(bundle,reference,project)
 full=Path(prior['reused_actual_warm_profile']['path'])/'trajectory' if prior.get('reused_actual_warm_profile') else profile/'trajectory';rows=m.rows(full);origin=full/'accepted-column-1-day-1.zip';digest=H(origin.read_bytes());out.mkdir()
 def compare(trial,index):
  actual={k:v for k,v in trial.budget.items() if k not in ('candidate_only','committed','revision','active_tillage_state','coupling')}
  assert actual=={k:rows[index][k] for k in actual},[k for k in actual if actual[k]!=rows[index][k]]
 column=CoupledDailyColumn(bundle,reference,out/'external',project,'paired50-input-unit',origin=origin,day=1,adopt_native=True)
 trial=column.prepare();compare(trial,1);value=trial.budget;assert column.day==1;column.discard(trial);assert column.day==1 and H(origin.read_bytes())==digest
 replay=column.prepare();assert replay.budget==value;column.accept(replay);assert column.day==2 and column.revision==1
 with zipfile.ZipFile(column.checkpoint) as z:assert json.loads(z.read('checkpoint.json'))['binding']==column.binding
 recovered=CoupledDailyColumn(bundle,reference,out/'recovered',project,'paired50-input-unit',origin=column.checkpoint,day=2)
 endpoint=recovered.prepare();compare(endpoint,2);recovered.discard(endpoint);assert recovered.day==2 and recovered.revision==1
 other=json.loads((foreign_profile/'RESULT.json').read_bytes());other_full=Path(other['reused_actual_warm_profile']['path'])/'trajectory' if other.get('reused_actual_warm_profile') else foreign_profile/'trajectory';foreign=other_full/'accepted-column-1-day-1.zip';foreign_sha=H(foreign.read_bytes())
 popen=subprocess.Popen;attempts=[];refused=False;reason=None
 def no_model(command,*args,**kwargs):
  if Path(str(command[0])).stem in ('day_donor','day_kernel'):
   attempts.append(list(map(str,command)));raise AssertionError('Model launch before foreign input-binding refusal')
  return popen(command,*args,**kwargs)
 try:
  subprocess.Popen=no_model
  try:CoupledDailyColumn(bundle,reference,out/'foreign-input',project,'paired50-input-unit',origin=foreign,day=1)
  except ValueError as error:refused=True;reason=str(error)
 finally:subprocess.Popen=popen
 assert refused and not attempts and H(foreign.read_bytes())==foreign_sha and H(origin.read_bytes())==digest
 q=dict(status='CURRENT_PAIRED_UNIT50_PUBLIC_TRANSACTIONS_AND_FOREIGN_BINDING_REFUSAL_PASS_NOT_ADMITTED',actual_observer_source=head,actual_binary_producer=prior['actual_binary_producer_source'],actual_BUILD_sha256=prior['actual_BUILD_sha256'],exact_discard_replay_accept_disk_recovery=True,public_endpoints=4,foreign_actual_input_binding_refused_before_model=True,foreign_refusal=reason,model_launch_attempts_before_refusal=0,original_checkpoint_rewritten=False)
 (out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');return q
