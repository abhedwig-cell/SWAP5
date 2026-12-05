"""Selected thermal65 C with ten exact Windows-O0 B inheritances and no primary replay."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build-root','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--reuse-prototypes',type=Path);a=p.parse_args();assert a.build_root.is_dir() and not list(a.build_root.iterdir()) and not a.output.exists();a.output.mkdir();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN65_BROAD_C_RUNTIME_SELECTION_V1.json').read_bytes());assert selection['execute_C'] is True;assert not subprocess.check_output(['git','diff','--name-only',selection['actual_reviewed_production_source'],head,'--','app','src','tools','reference'],cwd=R)
 raw=(a.inputs/'INPUTS.json').read_bytes();manifest=json.loads(raw);assert len(manifest['cases'])==80 and H(raw)==selection['input_manifest_sha256'];q=dict(status='RUNNING_SELECTED_THERMAL_BOUNDARY65_C',actual_source=head,optimization=a.optimization,actual_input_manifest_sha256=H(raw),contexts=[],commands=[],new_primary_days=0,inherited_primary_days=0,new_own_cold_windows=0,old_qualified_periods_reexecuted=0,canonical_admission=False);save=lambda:(a.output/'CAMPAIGN.json').write_text(json.dumps(q,indent=2)+'\n');save()
 reuse={}
 if a.reuse_prototypes:
  assert sys.platform=='win32' and a.optimization=='O0';E=a.reuse_prototypes
  for n,pin in selection['before_C_reports'].items():assert H((E/n).read_bytes())==pin
  reuse={v['name']:v for v in json.loads((E/'mean65-targeted-B-Windows-O0-v2/CAMPAIGN.json').read_bytes())['contexts']};assert len(reuse)==10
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
   if name in reuse:
    old=reuse[name];profile=Path(old['profile']);prior_raw=(profile/'RESULT.json').read_bytes();prior=json.loads(prior_raw);br=(a.reuse_prototypes.parent/'m65-targeted-B-O0-v1'/name/'bundle/BUILD.json').read_bytes();native_raw=(a.reuse_prototypes/'mean65-targeted-B-Windows-O0-v2'/(name+'-independent-native.json')).read_bytes();native=json.loads(native_raw)
    assert prior['actual_BUILD_sha256']==old['actual_BUILD_sha256']==native['actual_BUILD_sha256']==H(br) and prior['input_inventory']==item['input_inventory'];assert prior['actual_source']==old['actual_model_producer']==native['actual_model_producer'];assert not subprocess.check_output(['git','diff','--name-only',prior['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
    q['contexts'].append(dict(name=name,role='INHERITED_GENUINE_WINDOWS_O0_TARGETED_B_WITHOUT_REPLAY',actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(br),original_profile=str(profile),original_profile_sha256=H(prior_raw),original_native_result_sha256=H(native_raw),qualified_raw_B=selection['raw_B']));q['inherited_primary_days']+=4;save();print('THERMAL65_INHERITED_B_WITHOUT_REPLAY',name,flush=True);continue
   build=a.build_root/name;build.mkdir();profile=a.output/(name+'-primary');run('mean7_thermal_boundary65_feedback.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--output',profile,'--optimization',a.optimization],name+'-primary-and-cold',600);q['new_primary_days']+=4;q['new_own_cold_windows']+=1;save()
   work=a.build_root/(name+'-readonly');work.mkdir();witness=a.output/(name+'-native');run('mean7_thermal_boundary65_native_probe.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build/'bundle','--profile',profile,'--work',work,'--output',witness],name+'-zero-day-native',180);run('mean7_thermal_boundary65_native_science.py',['--inputs',inputs,'--build',build/'bundle','--profile',profile,'--witness',witness,'--output',a.output/(name+'-independent-native.json')],name+'-independent-native',90)
   result=json.loads((profile/'RESULT.json').read_bytes());assert result['actual_source']==head;q['contexts'].append(dict(name=name,role='NEW_SELECTED_C_PRIMARY_COLD_NATIVE_AND_INDEPENDENT_LAWS',actual_model_producer=head,actual_BUILD_sha256=result['actual_BUILD_sha256'],profile=str(profile)));save();print('THERMAL65_C_CONTEXT_PASS',a.optimization,name,flush=True)
  assert len(q['contexts'])==80 and q['new_primary_days']+q['inherited_primary_days']==320;q['status']='EIGHTY_SELECTED_THERMAL_BOUNDARY65_C_CONTEXTS_LEDGER_NATIVE_POINT_LAWS_AND_EXACT_COLD_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_OR_CENSORED_THERMAL_BOUNDARY65_C_ACTUAL_ROLES_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
