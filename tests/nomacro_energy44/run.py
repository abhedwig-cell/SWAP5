"""Actual labelled typed small-step controls, not historical application periods."""
import argparse,hashlib,json,os,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def run(bundle,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);meta=json.loads((bundle/'BUILD.json').read_bytes());exe=bundle/('typed-rollback44.exe' if sys.platform=='win32' else 'typed-rollback44');assert H(exe.read_bytes())==meta['executable_sha256']
 for name,sha in meta['objects'].items():assert H((bundle/name).read_bytes())==sha
 fixture=dict(schema='SWAP5_ENERGY44_EXPLICIT_TEST_SMALL_STEP_V1',soil_nodes_cm=[1,1,1],soil_water=[.2,.2,.2],porosity=[.45,.45,.45],soil_T_C=[10,10,10],clock_day=1.5,dt_day=.01,initial_ice_kg_m2=100,initial_phase_T_C=-40,ice_cp_J_kg_K=2100,retention=.1,normal_contact_J_cm2_K_day=.01,one_shot_TEST_contact_J_cm2_K=1000,original_thermal_top=1,original_thermal_bottom=2,original_bottom_table=[8,9,10,11,12],all_water_flows=0,all_water_and_daily_stage_heat=0,daily_shortwave_J_m2=14000000,daily_longwave_J_m2=25920000,albedo=.8,emissivity=.98,sigma=5.67e-8,air_contact_J_m2_K_day=432000,air_T_C=15,accepted_radiative_warmup_intervals=1,actual_original_PEVA_cm_day=.025,interval_sublimation_kg_m2=(10*.025)*.01,day_seconds=86400,manufactured_not_historical=True,original_application_BUILD_sha256=meta['original_application_BUILD_sha256'],instrumented_TEST_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),actual_execution_method_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),SWTILL1_SWBOTB9_selected=False)
 forcing=output/'TEST_FORCING.dat';forcing.write_bytes(b'ENERGY43_RADIATIVE_OPEN_PHASE_SOIL_V1\n0\n0 15 15 15 15 15\n15 15\n0.01\n2100 -50 50\nEXPLICIT_E44_TEST_ICE_CP_NOT_HISTORICAL\n-40 0.1\n1\n1 0 0 0 1 1 1 0\n14000000 25920000 0.8 0.98 5.67e-8 432000\nEXPLICIT_E44_OPTICAL_CONTROL_NOT_HISTORICAL\n');fixture['forcing_sha256']=H(forcing.read_bytes())
 binding=H(json.dumps(fixture,sort_keys=True,separators=(',',':')).encode());(output/'FIXTURE.json').write_text(json.dumps(dict(fixture,binding_sha256=binding),indent=2)+'\n')
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SWAP5_ENERGY08='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(forcing),SWAP5_ENERGY43_CONFIG=str(forcing),SWAP5_ENERGY43_BINDING=binding,SWAP5_ENERGY43_PROBE_LATE_DAY='',SWAP5_ENERGY43_PROBE_PENDING_DAY='',SWAP5_ENERGY43_PROBE_EMPTY_HEAT_DAY='')
 results={}
 for mode in ('direct','retry'):
  folder=output/mode;folder.mkdir();q=subprocess.run([exe,mode],cwd=folder,env=env,capture_output=True,timeout=60);(folder/'stdout.txt').write_bytes(q.stdout);(folder/'stderr.txt').write_bytes(q.stderr)
  role=dict(returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr),actual_build_source=meta['actual_source']);(folder/'EXECUTION.json').write_text(json.dumps(role,indent=2)+'\n');results[mode]=role
  assert q.returncode==0,(mode,q.returncode,q.stderr.decode(errors='replace'))
 assert H(forcing.read_bytes())==fixture['forcing_sha256']
 (output/'EXECUTED.json').write_text(json.dumps(dict(status='ACTUAL_TYPED_TEST_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING',modes=results,model_periods_executed=0,typed_small_step_processes=2,excluded_pair_actual_selections=0),indent=2)+'\n');print(json.dumps(results));return results
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(a.bundle,a.output)
