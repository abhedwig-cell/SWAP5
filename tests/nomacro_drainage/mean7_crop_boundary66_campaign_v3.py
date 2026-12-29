"""Selected crop/boundary66 C with ten exact Windows-O0 B inheritances and no primary replay."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
from contextlib import ExitStack
from mean7_crop_boundary66_closed_C2 import Closed
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build-root','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--source-A-report',type=Path);p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--reuse-prototypes',type=Path);a=p.parse_args();assert a.build_root.is_dir() and not list(a.build_root.iterdir()) and not a.output.exists();a.output.mkdir();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN66_BROAD_C_RUNTIME_SELECTION_V1.json').read_bytes());assert selection['execute_C'] is True;assert not subprocess.check_output(['git','diff','--name-only',selection['actual_reviewed_production_source'],head,'--','app','src','tools','reference'],cwd=R)
 raw=(a.inputs/'INPUTS.json').read_bytes();manifest=json.loads(raw);assert len(manifest['cases'])==120 and H(raw)==selection['input_manifest_sha256'];q=dict(status='RUNNING_SELECTED_CROP_BOUNDARY66_C',actual_source=head,optimization=a.optimization,actual_input_manifest_sha256=H(raw),contexts=[],commands=[],new_primary_days=0,inherited_primary_days=0,new_own_cold_windows=0,old_qualified_periods_reexecuted=0,canonical_admission=False);save=lambda:(a.output/'CAMPAIGN.json').write_text(json.dumps(q,indent=2)+'\n');save()
 reuse={}
 if a.reuse_prototypes:
  assert sys.platform=='win32' and a.optimization=='O0';E=a.reuse_prototypes
  for n,pin in selection['before_C_reports'].items():assert H((E/n).read_bytes())==pin
  reuse={v['name']:v for v in json.loads((E/'SWKMEAN66_TEN_TARGETED_B_ACTUAL_SOURCE_OBJECT_INPUT_NATIVE_SCIENCE_AND_NO_REPLAY_INDEX_V1.json').read_bytes())['actual_contexts']};assert len(reuse)==10
 closed_stack=ExitStack();continuation=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN66_C3_ORIGINAL_PARTIAL_C2_NO_REPLAY_SELECTION_V1.json').read_bytes());host=('Windows' if sys.platform=='win32' else 'Ubuntu')+'-'+a.optimization;closed=Closed(R,continuation['resume_records'][host],closed_stack);assert not(set(reuse)&set(closed.passed));q.update(inherited_own_cold_windows=0,original_partial_C2_archive=closed.record,observer_failed_original_primary_recovered_without_replay=0);save()
 def run(script,args,role,cap):
  cmd=list(map(str,[sys.executable,'-B',R/'tests/nomacro_drainage'/script,*args]));row=dict(role=role,command=cmd);q['commands'].append(row);save();tick=time.perf_counter()
  try:
   with (a.output/(role+'.stdout')).open('xb') as out,(a.output/(role+'.stderr')).open('xb') as err:cp=subprocess.run(cmd,cwd=R,stdout=out,stderr=err,timeout=cap)
   row['returncode']=cp.returncode;cp.check_returncode()
  except subprocess.TimeoutExpired:row.update(returncode=None,wall_censored=True);raise
  finally:row['seconds']=time.perf_counter()-tick;save()
 try:
  for item in manifest['cases']:
   name=item['name'];inputs=a.inputs/name;assert {n:H((inputs/n).read_bytes()) for n in item['input_inventory']}==item['input_inventory']
   if name in closed.passed:
    old=closed.passed[name];assert old['original_input_inventory']==item['input_inventory'];q['contexts'].append(old);q['inherited_primary_days']+=4;q['inherited_own_cold_windows']+=1;save();print('CROP_BOUNDARY66_INHERITED_ORIGINAL_C2_NO_REPLAY',a.optimization,name,flush=True);continue
   if name in reuse:
    old=reuse[name];profile=Path(old['profile']);prior_raw=(profile/'RESULT.json').read_bytes();prior=json.loads(prior_raw);br=(Path(old['build'])/'BUILD.json').read_bytes();native_raw=(Path(old['native_witness'])/'RESULT.json').read_bytes();native=json.loads(native_raw);science_raw=Path(old['independent_science']).read_bytes();science=json.loads(science_raw)
    assert H(prior_raw)==old['original_profile_result_sha256'] and H(native_raw)==old['original_native_result_sha256'] and H(science_raw)==old['independent_science_result_sha256']
    assert prior['actual_BUILD_sha256']==old['actual_BUILD_sha256']==native['actual_BUILD_sha256']==science['actual_BUILD_sha256']==H(br) and prior['input_inventory']==item['input_inventory'];assert prior['actual_source']==old['actual_model_producer']==native['actual_model_producer']==science['actual_model_producer'];assert not subprocess.check_output(['git','diff','--name-only',prior['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
    q['contexts'].append(dict(old,role='INHERITED_GENUINE_WINDOWS_O0_TARGETED_B_WITHOUT_REPLAY',original_profile_sha256=H(prior_raw),original_native_result_sha256=H(native_raw),qualified_raw_B=selection['raw_B']));q['inherited_primary_days']+=4;q['inherited_own_cold_windows']+=1;save();print('CROP_BOUNDARY66_INHERITED_B_WITHOUT_REPLAY',name,flush=True);continue
   assert a.source_A_report is not None,'Current exact public-profile source A is required before any new primary'
   label='c'+str(len(q['contexts'])).zfill(3);build=a.build_root/label;build.mkdir();profile=a.output/(label+'p');extra=['--source-A-report',a.source_A_report];recovered=name==closed.failed_name
   if recovered:
    old_profile,old_bundle=closed.restore_failed(a.build_root/(label+'o'));extra+=['--reuse-primary',old_profile,'--reuse-build',old_bundle]
   run('mean7_crop_boundary66_feedback_v3.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--output',profile,'--optimization',a.optimization,*extra],label+'p',600)
   result_raw=(profile/'RESULT.json').read_bytes();result=json.loads(result_raw);active_build=Path(result['bundle']);assert result['new_primary_model_days']==(0 if recovered else 4)
   if recovered:q['inherited_primary_days']+=4;q['observer_failed_original_primary_recovered_without_replay']+=1;assert result['actual_source']==closed.record['actual_original_source'] and result['actual_current_observer']==head
   else:q['new_primary_days']+=4;assert result['actual_source']==head
   q['new_own_cold_windows']+=1;save();work=a.build_root/(label+'r');work.mkdir();witness=a.output/(label+'n');science_path=a.output/(label+'s.json')
   run('mean7_crop_boundary66_native_probe.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',active_build,'--profile',profile,'--work',work,'--output',witness],label+'n',180);run('mean7_crop_boundary66_native_science_v3.py',['--inputs',inputs,'--build',active_build,'--profile',profile,'--witness',witness,'--output',science_path],label+'s',90)
   native_raw=(witness/'RESULT.json').read_bytes();science_raw=science_path.read_bytes();q['contexts'].append(dict(name=name,role='SEPARATE_OBSERVER_RECOVERY_ORIGINAL_PRIMARY_NO_REPLAY_FIRST_COLD_NATIVE' if recovered else 'NEW_SELECTED_C_PRIMARY_COLD_NATIVE_AND_INDEPENDENT_LAWS',actual_model_producer=result['actual_source'],actual_BUILD_sha256=result['actual_BUILD_sha256'],build=str(active_build),profile=str(profile),native_witness=str(witness),probe_build=str(work),independent_science=str(science_path),original_profile_result_sha256=H(result_raw),original_native_result_sha256=H(native_raw),independent_science_result_sha256=H(science_raw),original_partial_C2_archive=closed.record if recovered else None));save();print('CROP_BOUNDARY66_C3_CONTEXT_PASS',a.optimization,name,'RECOVERED_NO_PRIMARY_REPLAY' if recovered else 'NEW_PRIMARY',flush=True)
  assert len(q['contexts'])==120 and q['new_primary_days']+q['inherited_primary_days']==480;q['status']='ONE_HUNDRED_TWENTY_SELECTED_CROP_BOUNDARY66_C_CONTEXTS_LEDGER_NATIVE_POINT_LAWS_AND_EXACT_COLD_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_OR_CENSORED_CROP_BOUNDARY66_C_ACTUAL_ROLES_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save();closed_stack.close()
 print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
