"""Run new one-day original CLI controls; preserve refusals and actual process counts."""
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def run(bundle,cases,out):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 b=json.loads((bundle/'BUILD95.json').read_bytes());p=json.loads((cases/'PREPARED95.json').read_bytes());c=json.loads((R/'tests/nomacro_science95/PROSPECTIVE_ORIGINAL_WATER_HEAT95_V1.json').read_bytes());assert b['stage']=='FRESH_ORIGINAL95_FULL_BUILD_COMPLETE_NO_MODEL_EXECUTED' and b['actual_model_processes']==0
 assert b['observer_sha256']==H((R/'tests/nomacro_science95/original_heat_observer95.f90').read_bytes()) and b['original63_manifest_sha256']==c['source63_manifest_sha256']
 assert all(H((bundle/name).read_bytes())==sha for name,sha in b['compiled_objects'].items());exe=Path(b['observed_executable']);assert H(exe.read_bytes())==b['observed_executable_sha256']
 assert out.is_dir() and not any(out.iterdir());r=dict(status='BEFORE_ORIGINAL95_TWO_CALENDAR_DAY_MODELS',actual_execution_source=head,actual_build_source=b['actual_source'],build_manifest_sha256=H((bundle/'BUILD95.json').read_bytes()),optimization=b['effective_optimization'],new_model_processes=0,new_original_project_days=0,old_original_periods_reexecuted=0,new_compiler_executions=0,cases={},events=[],whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def persist():(out/'EXECUTION95.json').write_text(json.dumps(r,indent=2)+'\n')
 persist()
 for case in range(3):
  case_key=str(case);source=cases/('case'+case_key);expected=p['cases'][case_key];assert expected['current_public_input_preflight']['status']=='CURRENT_INPUT_PREFLIGHT_ACCEPTED_NOT_SCIENTIFIC_QUALIFICATION'
  assert {v.name:H(v.read_bytes()) for v in source.iterdir()}==expected['input_inventory'];assert expected['selectors']['SWTILL']==expected['selectors']['SWMACRO']==0 and expected['selectors']['SWBOTB']==6
  endpoints=[];modes=[]
  for mode in [0,1]:
   target=out/('case'+case_key+'-trace'+str(mode));target.mkdir()
   for name in expected['input_inventory']:shutil.copyfile(source/name,target/name)
   r['new_model_processes']+=1;r['status']='ORIGINAL95_MODEL_RUNNING';persist();start=time.monotonic();event=dict(case=case,trace_mode=mode,argv=[str(exe),'./swap.swp'],cwd=str(target),input_inventory=expected['input_inventory'])
   try:q=subprocess.run(event['argv'],cwd=target,env={**os.environ,'SWAP5_SCIENCE95_TRACE':str(mode)},capture_output=True,timeout=c['runtime_timeout_seconds_per_process']);stdout,stderr=q.stdout,q.stderr;event.update(returncode=q.returncode,censored=False)
   except subprocess.TimeoutExpired as e:
    stdout,stderr=e.stdout or b'',e.stderr or b'';event.update(returncode=None,censored=True)
   (target/'PROCESS.stdout').write_bytes(stdout);(target/'PROCESS.stderr').write_bytes(stderr);event.update(seconds=time.monotonic()-start,swap_ok=(target/'swap.ok').is_file(),swap_error_bytes=(target/'swap.err').stat().st_size if (target/'swap.err').exists() else 0);r['events'].append(event);persist()
   if event['returncode']!=100 or not event['swap_ok'] or event['swap_error_bytes']:
    r.update(status='ORIGINAL95_MODEL_REFUSAL_PRESERVED_NOT_QUALIFIED',failure=event);persist();raise AssertionError(('Original95 CLI refused; preserve raw logs',event))
   body=(target/'selected-endpoint95.bin').read_bytes();magic,n,steps=struct.unpack_from('<3q',body);assert magic==9502 and n>=2 and steps>=1 and len(body)==48+8*(7*n+1)
   assert mode==1 or not (target/'accepted-water-heat95.bin').exists()
   if mode==1:
    trace=(target/'accepted-water-heat95.bin').read_bytes();assert len(trace)==steps*(144+136*n)
   endpoints.append(body);modes.append(dict(mode=mode,accepted_heat_calls=steps,nodes=n,selected_endpoint_sha256=H(body),seconds=event['seconds']));r['new_original_project_days']+=c['original_project_period_days_per_process'];persist()
  exact=endpoints[0]==endpoints[1];r['cases'][case_key]=dict(modes=modes,selected_public_numerical_endpoint_trace_on_off_exact=exact,full_uninstrumented_or_private_state_equivalence_claimed=False)
  if not exact:r['status']='ORIGINAL95_OBSERVATION_SELECTED_ENDPOINT_DIFFERENCE_PRESERVED';persist();raise AssertionError(('Original95 selected endpoint differs on/off',case))
 assert r['new_model_processes']==6 and head==subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 r['status']='ACTUAL_ORIGINAL95_CLI_INPUT_ACCEPTED_AND_SELECTED_ENDPOINT_TRACE_ON_OFF_EXACT_PENDING_INDEPENDENT_BALANCE_READ';persist();print(json.dumps({k:r[k] for k in ['status','actual_execution_source','actual_build_source','optimization','new_model_processes','new_original_project_days']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--cases',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.bundle,a.cases,a.output)
