"""Genuine current-binding origin and public future-event transactions; no primary replay."""
from pathlib import Path
import argparse,hashlib,json,math,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from mean7_irrigation70_native_bridge import m,compatibility,positions,OLD_SOURCE,OLD_BUILD
from mean7_constituents61_stock_bridge import changed_cml
from mean7_dispatch61 import validate_candidate
from daily_coupling import CoupledDailyColumn
from original_output_files import compare as compare_outputs
from groundwater_water_output import metadata as output_metadata
H=lambda b:hashlib.sha256(b).hexdigest()
g=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','old-build','build','reference-work','profile','output','build-observer'):p.add_argument('--'+name,required=True,type=Path)
 p.add_argument('--phase',choices=('origin','transactions'),required=True);p.add_argument('--selection',type=Path,default=R/'integration/f-ci/nomacro-complete01/SWKMEAN70_PUBLIC_FUTURE_EVENT_B_SELECTION_V2.json');a=p.parse_args()
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 selected_raw=a.selection.read_bytes();selected=json.loads(selected_raw)
 cold_raw=(a.build_observer.parent/'cold/RESULT.json').read_bytes();cold=json.loads(cold_raw);assert H(cold_raw)==selected['actual_new_readonly_cold_record_sha256'] and cold['exact_physical_and_complete_native']
 observer=json.loads(a.build_observer.read_bytes());assert not g('diff','--name-only',observer['actual_source'],head,'--','app','src','tools','reference')
 project=m.e.load(a.inputs,original_output=True,water_polish_policy=selected['water_polish_policy']);meta,case=m.validate_bundle(a.build,a.reference_work,project);old,current,proof=compatibility(a.old_build,a.build,project,observer)
 assert proof==cold['compatibility'] and a.inputs.name==selected['selected_case']
 a.output.mkdir(exist_ok=True);out=a.output/a.phase;out.mkdir();br=(a.build/'BUILD.json').read_bytes()
 q=dict(status='RUNNING_PUBLIC_IRRIGATION70_'+a.phase.upper(),actual_observer=head,actual_compiled_model_source=observer['actual_source'],actual_primary_reference_source=OLD_SOURCE,actual_BUILD_sha256=H(br),selection_sha256=H(selected_raw),compatibility=proof,new_primary_days=0,commands=[],physical_Fortran_compiler_executions=0,support_C_compiler_commands=[],canonical_admission=False)
 save=lambda:(out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 original_run=subprocess.run
 def observed_run(cmd,*args,**kwargs):
  stem=Path(str(cmd[0])).stem.lower() if isinstance(cmd,(list,tuple)) and cmd else ''
  if stem not in ('gcc','cc','clang','gfortran'):return original_run(cmd,*args,**kwargs)
  item=dict(command=list(map(str,cmd)),cwd=str(kwargs.get('cwd',Path.cwd())));started=time.perf_counter()
  if stem=='gfortran':q['physical_Fortran_compiler_executions']+=1;raise AssertionError('Physical Fortran rebuild forbidden in public interface tests')
  q['support_C_compiler_commands'].append(item)
  try:run=original_run(cmd,*args,**kwargs);item['returncode']=run.returncode;return run
  finally:item['seconds']=time.perf_counter()-started;save()
 subprocess.run=observed_run
 try:
  data=m.rows(a.profile/'trajectory')
  if a.phase=='origin':
   source=a.profile/'trajectory/accepted-column-1-day-3.zip';original=source.read_bytes();origin=out/'origin';receipt=m.h.verify_checkpoint(source,3,old['binding'],origin);trajectory=out/'trajectory';trajectory.mkdir()
   result,seconds=m.bounded(selected['origin_wall_cap_seconds'],lambda:m.h.run(m.h.executable(a.build,'day_donor'),m.h.executable(a.build,'day_kernel'),case,trajectory,4,checkpoint_day=3,origin=origin,origin_receipt=receipt,runtime=True,publish_day=4,checkpoint_binding=meta['binding'],model=project.model,project=project))
   q.update(actual_origin_publication_result=result,actual_origin_publication_seconds=seconds);save();assert result['first_refusal'] is None
   actual=m.rows(trajectory);m.check(actual);assert m.physical(actual)==m.physical(data[3:4])
   with zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-4.zip') as x,zipfile.ZipFile(trajectory/'accepted-column-1-day-4.zip') as y:
    for name in ('result.end','macro.bin'):assert x.read(name)==y.read(name),name
    assert json.loads(y.read('checkpoint.json'))['binding']==meta['binding']
   q['exact_original_outputs']=compare_outputs(a.profile/'trajectory/original',trajectory/'original',output_metadata(project),3,4,project.start_date)
   assert source.read_bytes()==original
   q.update(status='GENUINE_CURRENT_BINDING_PUBLIC_ORIGIN_DAY3_TO4_EXACT_NATIVE_OLD_ORIGIN_READONLY_GUARD_PASS',one_day_interface_origin_production=1,original_source_BUILD_and_native_not_rebound=True)
  else:
   origin_record=json.loads((a.output/'origin/RESULT.json').read_bytes());assert origin_record['status']=='GENUINE_CURRENT_BINDING_PUBLIC_ORIGIN_DAY3_TO4_EXACT_NATIVE_OLD_ORIGIN_READONLY_GUARD_PASS'
   origin=a.output/'origin/trajectory/accepted-column-1-day-4.zip';original_origin=origin.read_bytes();rows={row['day']:row for row in data}
   def compare(trial,day):
    actual={k:v for k,v in trial.budget.items() if k not in ('candidate_only','committed','revision','active_tillage_state','coupling')};assert actual=={k:rows[day][k] for k in actual}
   def prepare(column,role):
    trial,seconds=m.bounded(selected['one_day_trial_wall_cap_seconds'],column.prepare)
    q.setdefault('actual_interface_trial_costs',[]).append(dict(role=role,seconds=seconds,wall_cap_seconds=selected['one_day_trial_wall_cap_seconds']));save();return trial
   c=CoupledDailyColumn(a.build,a.reference_work,out/'public',project,'mean7-irrigation70',origin=origin,day=4,adopt_native=True)
   trial=prepare(c,'active-day5-discarded');compare(trial,5);assert trial.budget['solute_ledger_mg_cm2'][3]>0;budget=trial.budget;c.discard(trial);assert c.day==4 and c.revision==0 and origin.read_bytes()==original_origin
   replay=prepare(c,'active-day5-exact-replay-accepted');assert replay.budget==budget;c.accept(replay);assert c.day==5 and c.revision==1
   recovered=CoupledDailyColumn(a.build,a.reference_work,out/'recovered',project,'mean7-irrigation70',origin=c.checkpoint,day=5)
   endpoint=prepare(recovered,'recovered-day6-discarded');compare(endpoint,6);budget=endpoint.budget;recovered.discard(endpoint);assert recovered.day==5 and recovered.revision==1
   repeated=prepare(recovered,'recovered-day6-exact-replay-accepted');assert repeated.budget==budget;recovered.accept(repeated);assert recovered.day==6 and recovered.revision==2
   with zipfile.ZipFile(recovered.checkpoint) as x,zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-6.zip') as y:
    for name in ('result.end','macro.bin'):assert x.read(name)==y.read(name),name
   with zipfile.ZipFile(origin) as z:files={name:z.read(name) for name in z.namelist()}
   manifest=json.loads(files['checkpoint.json']);at,_=positions(files['macro.bin'],(a.old_build/'irrigation.f90').read_text(encoding='cp1252'));bad_macro=bytearray(files['macro.bin']);pos=at['IRRATE']+8;value=struct.unpack_from('<d',bad_macro,pos)[0];struct.pack_into('<d',bad_macro,pos,math.nextafter(value,math.inf));bad_end,cml=changed_cml(files['result.end'],project)
   q['coherent_public_refusals']=[]
   for role,name,body in [('future-IRRATE-one-ULP','macro.bin',bytes(bad_macro)),('finite-CML-only-inconsistent-CMSY','result.end',bad_end)]:
    target=out/role;target.mkdir();parts=dict(files);changed=json.loads(files['checkpoint.json']);changed['files'][name]=H(body);parts[name]=body;parts['checkpoint.json']=(json.dumps(changed,indent=2)+'\n').encode();forged=target/'coherent-forgery.zip'
    with zipfile.ZipFile(forged,'x',zipfile.ZIP_DEFLATED) as z:
     for member,b in parts.items():z.writestr(member,b)
    verified=m.h.verify_checkpoint(forged,4,meta['binding'],target/'outer-integrity-verified');validate_candidate(parts['macro.bin'],verified,project)
    column=None;stage='constructor'
    try:
     column=CoupledDailyColumn(a.build,a.reference_work,target/'public',project,'mean7-irrigation70-forged',origin=forged,day=4,adopt_native=True);stage='prepare-native-initialization';m.bounded(selected['native_refusal_wall_cap_seconds'],column.prepare)
    except (ValueError,RuntimeError,EOFError) as error:reason=str(error)
    else:raise AssertionError('Coherent forged native source reached a public proposal')
    logs=[path.read_bytes() for path in target.rglob('donor.stdout')];assert all(b'HYBRID_READY' not in b and b'HYBRID_DAY_RETURN' not in b for b in logs)
    diagnostics=logs+[path.read_bytes() for path in target.rglob('donor.stderr')]
    if logs:assert any((b'Foreign fixed irrigation70 native' if name=='macro.bin' else b'Foreign mean7 constituent61 CDE constitutive state') in b for b in diagnostics)
    if column is not None:assert column.day==4 and column.revision==0
    assert not list(target.rglob('accepted-column-*.zip'))
    q['coherent_public_refusals'].append(dict(role=role,changed_native_member=name,forged_zip_sha256=H(forged.read_bytes()),outer_integrity_and_mean7_footer_valid=True,stage=stage,reason=reason,actual_native_initializations=len(logs),model_days=0,committed_state_unchanged=True));save()
   assert origin.read_bytes()==original_origin
   q.update(status='PUBLIC_IRRIGATION70_ACTIVE_GIFT_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_NATIVE_IDENTITY_AND_TWO_COHERENT_REFUSALS_PASS',public_endpoints=8,one_day_physical_trials=4,accepted_public_days=2,active_irrigation_public_day=5,exact_native_endpoint=True,actual_public_checkpoint=str(recovered.checkpoint),CML_native_change=cml,original_origin_unchanged=True)
  assert q['physical_Fortran_compiler_executions']==0 and (a.build/'BUILD.json').read_bytes()==br and H((a.old_build/'BUILD.json').read_bytes())==OLD_BUILD
  assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 except (TimeoutError,subprocess.TimeoutExpired) as error:q.update(status='CENSORED_PUBLIC_IRRIGATION70_INTERFACE_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_PUBLIC_IRRIGATION70_INTERFACE_ORIGINAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:subprocess.run=original_run;q['support_C_compiler_executions']=len(q['support_C_compiler_commands']);save()
 print(q['status'],flush=True)

if __name__=='__main__':main()
