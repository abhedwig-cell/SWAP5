"""Relink actual prior callers to the newer delivery state, never recompile them."""
import argparse,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,old,current):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 prior=json.loads((old/'RESULT.json').read_bytes());new=json.loads((current/'RESULT.json').read_bytes());assert prior['actual_source']=='6ca587d2331c1c1864789235b1f955deef3ef483' and new['actual_source']=='0bcae88c556846ecd7fb95077670e623e869cdfe'
 output.mkdir(exist_ok=False);compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==prior['compiler_sha256']==new['compiler_sha256'];body=subprocess.check_output(['git','cat-file','blob',new['actual_source']+':app/soil_energy26/canopy_state.f90'],cwd=ROOT);assert (ROOT/'app/soil_energy26/canopy_state.f90').read_bytes().replace(b'\r\n',b'\n')==body
 module=current/'canopy_state.o';caller=old/'event_state_driver.o';legacy=old/'original_state_driver.o';pins={str(p):H(p.read_bytes()) for p in (module,caller,legacy)};commands=[];env=dict(os.environ,TMPDIR=str(output),TMP=str(output),TEMP=str(output))
 def command(cmd,label,cwd=output):
  commands.append(cmd);q=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,timeout=60);(cwd/(label+'.stdout')).write_bytes(q.stdout);(cwd/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr);return q.stdout
 binary=output/'relinked-event.exe';command([str(compiler),str(module),str(caller),'-o',str(binary)],'link-event')
 for mode in prior['observations']:
  directory=output/mode;directory.mkdir();stdout=command([str(binary),mode],'run',directory);assert stdout==(old/mode/'run.stdout').read_bytes()
  for name in ('INITIAL_OWNER.bin','FINAL_OWNER.bin','FINAL_TEMPERATURE.bin','BEFORE_RESTORE.bin'):
   if (old/mode/name).exists():assert (directory/name).read_bytes()==(old/mode/name).read_bytes()
 old_binary=output/'relinked-original-state.exe';command([str(compiler),str(module),str(legacy),'-o',str(old_binary)],'link-original');directory=output/'old-client';directory.mkdir();assert command([str(old_binary)],'run',directory)==(old/'old-client/run.stdout').read_bytes();assert (directory/'state.bin').read_bytes()==(old/'old-client/state.bin').read_bytes()
 assert all(H(Path(p).read_bytes())==v for p,v in pins.items());r=dict(status='ACTUAL_COMPILED_PRIOR_EVENT_AND_ORIGINAL_STATE_CALLERS_EXACT_ON_NEW_DELIVERY_STATE',actual_link_method_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_new_module_producer=new['actual_source'],actual_prior_event_caller_producer=prior['actual_source'],actual_original_state_caller_producer=prior['old_compiled_state_client_source'],compiler_sha256=pin,input_object_sha256=pins,event_caller_cases=len(prior['observations']),all_complete_old_stdout_and_semantic_owner_native_bytes_exact=True,new_Fortran_compiles=0,original_legacy_compiles=0,actual_B1_steps_executed=0,original_project_periods_executed=0,full_original_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--old-component',type=Path,required=True);p.add_argument('--new-delivery',type=Path,required=True);a=p.parse_args();run(a.output.resolve(),a.old_component.resolve(),a.new_delivery.resolve())
