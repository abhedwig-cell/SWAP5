"""Current-build public transaction on an actually published new day3 checkpoint."""
from pathlib import Path
import argparse,contextlib,json,subprocess,time,traceback,zipfile
from mean7_constituents61_stock_bridge import R,H,m,compatibility,OLD_BUILD,OLD_SOURCE
from daily_coupling import CoupledDailyColumn


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','old-build','build','reference-work','profile','bridge-profile','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 project=m.e.load(a.inputs,original_output=True,soil_table_policy='original-tspack-v1')
 meta,case=m.validate_bundle(a.build,a.reference_work,project);old,proof=compatibility(a.old_build,a.build)
 source=a.profile/'trajectory/accepted-column-1-day-2.zip';original=source.read_bytes()
 prior=json.loads((a.bridge_profile/'RESULT.json').read_bytes())
 assert prior['status']=='EXPLICIT_OLD_ORIGIN_NEW_READONLY_GUARD_NATIVE_REFUSAL_AND_DAY2_TO4_EXACT_PASS_NOT_ADMITTED'
 assert prior['actual_new_BUILD_sha256']==H((a.build/'BUILD.json').read_bytes()) and prior['original_day2_sha256']==H(original)
 a.output.mkdir();q=dict(status='RUNNING_CURRENT_BUILD_PUBLIC_BRIDGE_NOT_ADMITTED',actual_observer=head,
  actual_original_model_source=OLD_SOURCE,actual_original_BUILD_sha256=OLD_BUILD,actual_BUILD_sha256=prior['actual_new_BUILD_sha256'],
  actual_native_origin_sha256=H(original),actual_bridge_receipt_sha256=H((a.bridge_profile/'RESULT.json').read_bytes()),
  original_manifest_or_BUILD_rebound=False,old_prefix_days_reexecuted=0,Fortran_compiler_executions=0,
  setup_physical_days=0,public_one_day_trials=0,support_C_compiler_commands=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 original_run=subprocess.run
 def observed_run(command,*args,**kwargs):
  stem=Path(str(command[0])).stem.lower() if isinstance(command,(list,tuple)) and command else ''
  if stem=='gfortran':q['Fortran_compiler_executions']+=1;save();raise AssertionError('No Fortran build selected')
  if stem in ('gcc','cc','clang'):q['support_C_compiler_commands'].append(list(map(str,command)));save()
  return original_run(command,*args,**kwargs)
 subprocess.run=observed_run
 try:
  # A new current-build checkpoint must come from an actual accepted new step.
  # No original checkpoint manifest is edited or declared to be a new producer.
  origin=a.output/'old-origin';receipt=m.h.verify_checkpoint(source,2,old['binding'],origin)
  out=a.output/'trajectory';out.mkdir();data=m.rows(a.bridge_profile/'trajectory');actual=[]
  started=time.perf_counter()
  with contextlib.ExitStack() as stack:
   host=m.h.DailyHost(stack,m.h.executable(a.build,'day_donor'),m.h.executable(a.build,'day_kernel'),case,out,
    [m.h.ColumnStart('original',2,origin,receipt)],checkpoint_enabled=True,runtime=True,binding=meta['binding'],model=project.model,project=project)
   with (out/'daily.jsonl').open('x',encoding='utf8') as f:
    for day in (3,4):
     row=host.step(1,checkpoint=True);actual.append(row);f.write(json.dumps(row)+'\n');f.flush()
     q['setup_physical_days']+=1;save();assert row['committed'] and row['day']==day
   host.close()
  q['setup_seconds']=time.perf_counter()-started
  m.check(actual);assert m.physical(actual)==m.physical(data)
  def native_equal(left,right):
   with zipfile.ZipFile(left) as x,zipfile.ZipFile(right) as y:
    for name in ('result.end','macro.bin'):assert x.read(name)==y.read(name),name
  native_equal(out/'accepted-column-1-day-4.zip',a.bridge_profile/'trajectory/accepted-column-1-day-4.zip')
  day3=out/'accepted-column-1-day-3.zip';day3raw=day3.read_bytes()
  with zipfile.ZipFile(day3) as z:assert json.loads(z.read('checkpoint.json'))['binding']==meta['binding']
  q['actual_new_day3_checkpoint_sha256']=H(day3raw);q['new_checkpoint_producer']=head;save()
  c=CoupledDailyColumn(a.build,a.reference_work,a.output/'public',project,'mean7-constituents61',origin=day3,day=3,adopt_native=True)
  def compare(trial):
   actual={k:v for k,v in trial.budget.items() if k not in ('candidate_only','committed','revision','active_tillage_state','coupling')}
   expected={k:data[1][k] for k in actual};assert actual==expected,[k for k in actual if actual[k]!=expected[k]]
  trial=c.prepare();q['public_one_day_trials']+=1;save();compare(trial);first=trial.budget
  assert c.day==3;c.discard(trial);assert c.day==3 and day3.read_bytes()==day3raw
  replay=c.prepare();q['public_one_day_trials']+=1;save();assert replay.budget==first;compare(replay)
  c.accept(replay);assert c.day==4 and c.revision==1
  native_equal(c.checkpoint,out/'accepted-column-1-day-4.zip')
  recovered=CoupledDailyColumn(a.build,a.reference_work,a.output/'recovered',project,'mean7-constituents61',origin=c.checkpoint,day=4)
  assert recovered.day==4 and recovered.revision==1
  assert source.read_bytes()==original and day3.read_bytes()==day3raw and H((a.old_build/'BUILD.json').read_bytes())==OLD_BUILD
  assert H((a.build/'BUILD.json').read_bytes())==q['actual_BUILD_sha256'] and q['Fortran_compiler_executions']==0
  q.update(status='CURRENT_BUILD_PUBLIC_DAY3_TO4_DISCARD_REPLAY_ACCEPT_AND_DISK_REOPEN_EXACT_PASS_NOT_ADMITTED',
   public_calls=['constructor-day3','prepare','discard','prepare','accept','constructor-disk-day4'],
   exact_complete_native_endpoint=True,original_origin_and_BUILD_unchanged=True,continuation_after_disk_reopen='NOT_SELECTED_IN_THIS_ONE_DAY_CONTROL')
 except Exception as error:q.update(status='FAILED_CURRENT_BUILD_PUBLIC_BRIDGE_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:subprocess.run=original_run;save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
