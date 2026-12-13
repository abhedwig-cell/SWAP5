"""Reuse a completed actual root trajectory; select only missing own cold and outer transactions."""
import argparse,json,pathlib,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science102.application import native
from tests.nomacro_science103.read_application import physical
from app.soil_energy08 import original_project as public
from app.soil_energy08.protocol import frames
from app.soil_energy08.transactions import EnergyColumn
def follow(bundle,case,forcing,first,qualified,out,reused_cold=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and out.is_dir() and not any(out.iterdir());q=json.loads(qualified.read_bytes());f=json.loads((first/'FIRST103.json').read_bytes());full=first/'full';trace=full/'original/energy08-trace.txt'
 assert q['status']=='ROOT103_FIRST_APPLICATION_INDEPENDENT_PHYSICAL_AND_FULL_NATIVE_CROP_READ_PASS_COLD_PENDING' and H(trace.read_bytes())==q['physical']['energy']['trace_sha256']==f['independent_sensible_energy']['trace_sha256'] and f['positive_actual_root_export_observed'] and public.identity(bundle,case,forcing)==f['binding']
 r=dict(status='BEFORE_ROOT103_MISSING_COLD_AND_OUTER_TRANSACTIONS',actual_execution_source=actor,reused_first_actual_execution_source=f['actual_execution_source'],reused_first_trace_sha256=H(trace.read_bytes()),reused_first_independent_report_sha256=H(qualified.read_bytes()),completed_first_trajectory_reexecuted=False,logical_public_model_calls=0,actual_model_child_processes=0,compiler_executions=0,children=[],whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,whole_coupled_water_step_rollback_qualified=False,universal_private_rollback_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'FOLLOW103.json').write_text(json.dumps(r,indent=2)+'\n')
 old=subprocess.Popen
 def observed(*args,**kwargs):
  cmd=args[0] if args else kwargs['args'];cmd=list(map(str,cmd)) if not isinstance(cmd,str) else [cmd];name=pathlib.Path(cmd[0]).stem.lower();row=dict(argv=cmd,status='BEFORE_CHILD');r['children'].append(row);save()
  try:p=old(*args,**kwargs)
  except Exception as e:row.update(status='LAUNCH_FAILURE_NO_PROCESS',exception=type(e).__name__);save();raise
  if name in ['energy08-donor','day_kernel']:r['actual_model_child_processes']+=1
  if name in ['gcc','gfortran','ar']:r['compiler_executions']+=1
  row.update(status='STARTED',pid=p.pid);save();return p
 save();subprocess.Popen=observed
 try:
  origin=full/'accepted-column-1-day-1.zip';origin_sha=H(origin.read_bytes());cold_dir=out/'cold'
  if reused_cold is None:
   r['logical_public_model_calls']+=1;save();public.run(bundle,case,forcing,cold_dir,2,restart=origin,restart_day=1)
  else:
   prior=json.loads((reused_cold/'FOLLOW103.json').read_bytes());assert prior['status']=='ROOT103_ORIGINAL_FOLLOWUP_REFUSAL_NOT_QUALIFIED' and prior['logical_public_model_calls']==1 and prior['actual_model_child_processes']==2 and prior['reused_first_trace_sha256']==H(trace.read_bytes());cold_dir=reused_cold/'cold';assert json.loads((cold_dir/'BINDING.json').read_bytes())==f['binding'];r['reused_original_completed_cold']=dict(path=str(cold_dir),actual_execution_source=prior['actual_execution_source'],original_refused_followup_report_sha256=H((reused_cold/'FOLLOW103.json').read_bytes()),actual_original_child_processes=2,completed_cold_reexecuted=False)
  hot=list(frames(trace));start=hot[0][0];cold=list(frames(cold_dir/'original/energy08-trace.txt'));tail=[v for v in hot if v[0]>=start+1-1e-8];assert tail==cold and native(full/'accepted-column-1-day-2.zip')==native(cold_dir/'accepted-column-1-day-2.zip') and H(origin.read_bytes())==origin_sha
  full_daily=[json.loads(line) for line in (full/'daily.jsonl').read_text().splitlines()];cold_daily=[json.loads(line) for line in (cold_dir/'daily.jsonl').read_text().splitlines()];assert len(cold_daily)==1 and cold_daily[0]['revision']==1 and full_daily[1]['revision']==2;full_fields=dict(full_daily[1]);cold_fields=dict(cold_daily[0]);full_fields.pop('revision');cold_fields.pop('revision');assert cold_fields==full_fields;r['original_daily_physical_fields_exact']=True;r['daily_revision_role']=dict(full=2,cold=1,meaning='Fresh worker transaction lineage; raw rows preserved and only revision excluded from physical field comparison')
  lines=trace.read_text().splitlines(keepends=True);cut=next(i for i,l in enumerate(lines) if l.startswith('ENERGY08_STEP') and float(l.split()[1])>=start+1-1e-8);combined=out/'HOT_COLD_FIXED_ORIGINAL_TRACE.txt';combined.write_text(''.join(lines[:cut])+(cold_dir/'original/energy08-trace.txt').read_text());r['whole_native_every_request_and_result_cold_exact']=True;r['fixed_origin_cold_books']=physical(combined,case,full/'daily.jsonl');save()
  column=EnergyColumn(bundle,case,forcing,out/'transaction',origin=origin,day=1);r['logical_public_model_calls']+=1;save();proposal=column.prepare();payload=native(column.pending[1]);pending_trace=list(frames(column.pending[1].parent/'original/energy08-trace.txt'));assert column.day==1 and H(origin.read_bytes())==origin_sha;column.discard(proposal)
  try:column.accept(proposal)
  except ValueError:pass
  else:raise AssertionError('Consumed proposal accepted')
  r['logical_public_model_calls']+=1;save();retry=column.prepare();assert native(column.pending[1])==payload and list(frames(column.pending[1].parent/'original/energy08-trace.txt'))==pending_trace;accepted=column.accept(retry);assert native(accepted)==native(full/'accepted-column-1-day-2.zip') and column.day==2 and H(origin.read_bytes())==origin_sha
  r.update(status='ROOT103_MISSING_OWN_FULL_NATIVE_COLD_AND_ACCEPTED_ORIGIN_DISCARD_DIRECT_RETRY_PASS',outer_transaction_discard_direct_retry_and_durable_accept_exact=True,existing102_internal_thermal_callback_proof_reused_only_no_private_root_state_promotion=True);save()
 except BaseException as e:r.update(status='ROOT103_ORIGINAL_FOLLOWUP_REFUSAL_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=old
 assert r['compiler_executions']==0 and git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');print(json.dumps({k:r[k] for k in ['status','logical_public_model_calls','actual_model_child_processes','completed_first_trajectory_reexecuted']}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--first',type=pathlib.Path,required=True);p.add_argument('--qualified',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--reuse-completed-cold',type=pathlib.Path);a=p.parse_args();follow(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.first.resolve(),a.qualified.resolve(),a.output.resolve(),a.reuse_completed_cold.resolve() if a.reuse_completed_cold else None)
