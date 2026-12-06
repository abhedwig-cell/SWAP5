"""Same-build public transactions across two active original fixed gifts."""
from pathlib import Path
import argparse,hashlib,json,math,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_irrigation70_complementary_native_controls import positions
from mean7_dispatch61 import validate_candidate
from daily_coupling import CoupledDailyColumn
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','build','reference-work','profile','output','selection'):p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 sr=a.selection.read_bytes();s=json.loads(sr);pr=(a.profile/'RESULT.json').read_bytes();prior=json.loads(pr);br=(a.build/'BUILD.json').read_bytes()
 assert H(pr)==s['actual_profile_sha256'] and H(br)==prior['actual_BUILD_sha256']==s['actual_BUILD_sha256'] and a.inputs.name==s['selected_case']
 assert not subprocess.check_output(['git','diff','--name-only',prior['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
 project=m.e.load(a.inputs,original_output=True,water_polish_policy=s['water_polish_policy']);meta,case=m.validate_bundle(a.build,a.reference_work,project)
 a.output.mkdir();q=dict(status='RUNNING_SAME_BUILD_PUBLIC_FIXED_IRRIGATION_TRANSACTIONS',actual_observer=head,actual_compiled_source=prior['actual_source'],actual_BUILD_sha256=H(br),actual_profile_sha256=H(pr),selection_sha256=H(sr),physical_Fortran_compiler_executions=0,support_C_compiler_commands=[],actual_interface_trials=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save();original_run=subprocess.run
 def observed_run(cmd,*args,**kwargs):
  stem=Path(str(cmd[0])).stem.lower() if isinstance(cmd,(list,tuple)) and cmd else ''
  if stem=='gfortran':q['physical_Fortran_compiler_executions']+=1;raise AssertionError('Physical model rebuild forbidden')
  if stem not in ('gcc','cc','clang'):return original_run(cmd,*args,**kwargs)
  item=dict(command=list(map(str,cmd)));q['support_C_compiler_commands'].append(item);tick=time.perf_counter()
  try:v=original_run(cmd,*args,**kwargs);item['returncode']=v.returncode;return v
  finally:item['seconds']=time.perf_counter()-tick;save()
 subprocess.run=observed_run
 try:
  rows={r['day']:r for r in m.rows(a.profile/'trajectory')};origin=a.profile/'trajectory/accepted-column-1-day-1.zip';original=origin.read_bytes();m.h.verify_checkpoint(origin,1,meta['binding'],a.output/'verified-origin')
  def prepare(c,role,day):
   trial,seconds=m.bounded(s['one_day_trial_wall_cap_seconds'],c.prepare);q['actual_interface_trials'].append(dict(role=role,day=day,seconds=seconds));save()
   actual={k:v for k,v in trial.budget.items() if k not in ('candidate_only','committed','revision','active_tillage_state','coupling')};assert actual=={k:rows[day][k] for k in actual}
   expected=dict(zip(s.get('active_gift_days',[2,3]),[2.4,1.2])).get(day,0.)
   assert abs(trial.budget['external_flux_cm'][3]+trial.budget['external_flux_cm'][5]-expected)<=1e-10
   if project.solute and expected>0:assert trial.budget['solute_ledger_mg_cm2'][3]>0
   return trial
  c=CoupledDailyColumn(a.build,a.reference_work,a.output/'public',project,'mean7-irrigation70',origin=origin,day=1,adopt_native=True)
  trial=prepare(c,'first-active-gift-discarded',2);budget=trial.budget;c.discard(trial);assert c.day==1 and c.revision==0 and origin.read_bytes()==original
  replay=prepare(c,'first-active-gift-replayed-accepted',2);assert replay.budget==budget;c.accept(replay);assert c.day==2 and c.revision==1
  recovered=CoupledDailyColumn(a.build,a.reference_work,a.output/'recovered',project,'mean7-irrigation70',origin=c.checkpoint,day=2)
  trial=prepare(recovered,'recovered-day3-discarded',3);budget=trial.budget;recovered.discard(trial);assert recovered.day==2 and recovered.revision==1
  replay=prepare(recovered,'day3-replayed-accepted',3);assert replay.budget==budget;recovered.accept(replay);assert recovered.day==3 and recovered.revision==2
  with zipfile.ZipFile(recovered.checkpoint) as x,zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-3.zip') as y:
   for n in ('result.end','macro.bin'):assert x.read(n)==y.read(n)
  with zipfile.ZipFile(origin) as z:files={n:z.read(n) for n in z.namelist()}
  at,_=positions(files['macro.bin'],(a.build/'irrigation.f90').read_text(encoding='cp1252'),s['original_event_dates'],s['irtype']);bad=bytearray(files['macro.bin']);pos=at['IRRATE']+8;struct.pack_into('<d',bad,pos,math.nextafter(struct.unpack_from('<d',bad,pos)[0],math.inf));files['macro.bin']=bytes(bad)
  manifest=json.loads(files['checkpoint.json']);manifest['files']['macro.bin']=H(files['macro.bin']);files['checkpoint.json']=(json.dumps(manifest,indent=2)+'\n').encode();target=a.output/'coherent-future-IRRATE-refusal';target.mkdir();forged=target/'coherent-forgery.zip'
  with zipfile.ZipFile(forged,'x',zipfile.ZIP_DEFLATED) as z:
   for n,b in files.items():z.writestr(n,b)
  verified=m.h.verify_checkpoint(forged,1,meta['binding'],target/'outer-integrity-verified');validate_candidate(files['macro.bin'],verified,project);column=None;stage='constructor'
  try:column=CoupledDailyColumn(a.build,a.reference_work,target/'public',project,'mean7-irrigation70-forged',origin=forged,day=1,adopt_native=True);stage='prepare-native-initialization';m.bounded(s['native_refusal_wall_cap_seconds'],column.prepare)
  except (ValueError,RuntimeError,EOFError) as error:reason=str(error)
  else:raise AssertionError('Coherent forged future irrigation input reached public proposal')
  logs=[p.read_bytes() for p in target.rglob('donor.stdout')];assert logs and all(b'HYBRID_READY' not in b and b'HYBRID_DAY_RETURN' not in b for b in logs)
  diagnostics=logs+[p.read_bytes() for p in target.rglob('donor.stderr')];assert any(b'Foreign fixed irrigation70 native' in b for b in diagnostics)
  if column is not None:assert column.day==1 and column.revision==0
  assert not list(target.rglob('accepted-column-*.zip')) and origin.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==br
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head
  q.update(status='SAME_BUILD_PUBLIC_ACTIVE_GIFT_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_NATIVE_ENDPOINT_AND_COHERENT_REFUSAL_PASS',public_endpoints=8,one_day_physical_trials=4,accepted_public_days=2,active_public_gift_days=[d for d in (2,3) if d in s.get('active_gift_days',[2,3])],complete_native_endpoint_exact=True,coherent_refusal=dict(stage=stage,reason=reason,forged_zip_sha256=H(forged.read_bytes()),outer_integrity_and_mean7_footer_valid=True,actual_native_initializations=len(logs),model_days=0,committed_state_unchanged=True),old_primary_periods_reexecuted=0)
 except Exception as error:q.update(status='FAILED_SAME_BUILD_PUBLIC_FIXED_IRRIGATION_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:subprocess.run=original_run;q['support_C_compiler_executions']=len(q['support_C_compiler_commands']);save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
