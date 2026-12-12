"""One actual13-unit profile compile/link, three selected shapes and full own cold."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science61.driver61 import source
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='4fbb67ab986fefae575e744a61038f453ee41bc2'
UNITS=('src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_atmosphere_phase_soil39.f90','src/process/mod_soil_phase_inventory_binding56.f90','src/process/mod_closed_soil_freezing57.f90','src/process/mod_open_soil_energy58.f90','src/process/mod_profile_soil_energy61.f90','src/process/mod_surface_profile_energy61.f90')

def prepare(folder,contract,case,contract_hash):
 n=case['cells'];at=contract['atmosphere_parameters'];init=case['initial_soil'];surface=contract['initial_surface'];times=contract['times'];durations=[(t-b)*contract['time_unit_seconds']for t,b in zip(times,[init['time'],*times[:-1]])];assert durations==[10.]*5
 properties=dict(surface_conductance=contract['surface_conductance_W_m2_K'],retention=contract['retention'],albedo=at['albedo'],emissivity=at['emissivity'],sigma=at['sigma_W_m2_K4'],air_contact_W_m2_K=at['air_contact_J_m2_K']/durations[0],soil_conductance=case['interior_conductance_W_m2_K'],seconds_per_time_unit=contract['time_unit_seconds'])
 payload=dict(model='SP61_EXPLICIT_STAGED_SURFACE_ATMOSPHERE_FROZEN_PROFILE_V1',contract_sha256=contract_hash,case=case,initial_surface=surface,properties=properties)
 digest=lambda v:H(json.dumps(v,sort_keys=True,separators=(',',':')).encode());identity=digest(payload);soil_id=digest(dict(parent=identity,role='profile61'));ids=[digest(dict(parent=identity,role='soil58',cell=j+1))for j in range(n)]
 binding=dict(context=identity,soil_context=soil_id,cell_contexts=ids,**payload);folder.mkdir();(folder/'BINDING.json').write_text(json.dumps(binding,indent=2))
 lines=[payload['model'],str(n),'T '+' '.join(repr(properties[k])for k in('surface_conductance','retention','albedo','emissivity','sigma','air_contact_W_m2_K')),'MANUFACTURED_STAGED_SURFACE_AND_RIGID_PROFILE61',identity,soil_id,*ids,'T '+' '.join(map(repr,[*properties['soil_conductance'],properties['seconds_per_time_unit']])),'MANUFACTURED_PRESCRIBED_LIQUID_FULL_THERMAL_PROFILE61']
 for p in case['material']:
  vals=[p[k]for k in('theta_r','theta_s','alpha','n','m')]+[0.]+[p[k]for k in('rho','dz','tm','g','latent','water_cp','ice_cp','background_capacity','tmin','tmax')]
  lines+=['T F F F','MANUFACTURED_RIGID_PUBLISHED_PHASE_MATERIAL61',' '.join(map(repr,vals))]
 p=case['material'][0];lines+=['T '+' '.join(repr(p[k])for k in('ice_cp','tmin','tmax')),'MANUFACTURED_EXPLICIT_PURE_WATER_SURFACE61','T T '+repr(init['time'])+' '+' '.join(map(repr,init['temperature_C']+init['total_water_kg_m2'])),'EXPLICIT_PROFILE_INITIAL61','T '+' '.join(repr(surface[k])for k in('liquid','ice','temperature_C')),'EXPLICIT_SURFACE_PROFILE_INITIAL61','64 128 1.0 64 1.0']
 (folder/'parameters.txt').write_text('\n'.join(lines)+'\n');text=' '.join(map(repr,times))+'\n'
 for soil,f in zip(case['soil_forcing'],contract['surface_forcing']):
  row=soil['face'][1:]+soil['source_in']+soil['source_out']+soil['heat']+soil['source_T']+[soil['bottom_T'],0.]+[f[k]for k in('shortwave','longwave_down','air_T','rain','snow','rain_T','snow_T','sublimation','evaporation')]
  assert len(row)==5*n+11;text+=' '.join(map(repr,row))+'\n'
 (folder/'forcing.txt').write_text(text);(folder/'FORCING.json').write_text(json.dumps(dict(times=times,soil=case['soil_forcing'],surface=contract['surface_forcing'],actual_soil_top_face='True E33 heated liquid export or prescribed bare evaporation; prospective fixture top face ignored',known_bottom_conduction=[0.]*5),indent=2))
 return binding

def run(output,opt):
 start=time.monotonic();git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip()
 assert output.is_dir()and not list(output.iterdir())
 for unit in UNITS[:10]:assert git('show',actual+':'+unit)==git('show',BASE+':'+unit),('Changed inherited physical body',unit)
 compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
 path='integration/nomacro-science61/CONTRACT.json';contract_bytes=git('show',actual+':'+path);contract=json.loads(contract_bytes);assert[c['cells']for c in contract['cases']]==[1,2,4]
 policy=dict(max_iterations=64,max_bare_iterations=128,relaxation=1.,soil_max_iterations=64,soil_relaxation=1.,interface_physical_gate_J_m2=1e-5/64,internal_soil_interface_target_J_m2=1e-5/1024,internal_surface_interface_target_J_m2=1e-5/1024,internal_bare_scalar_target_J_m2=1e-5/16384)
 (output/'NUMERICAL_POLICY.json').write_text(json.dumps(policy,indent=2));driver=output/'driver61.f90';driver.write_text(source());exe=output/'surface-profile61.exe';units=[ROOT/n for n in UNITS]+[driver]
 temporary=output/'compiler-temp';temporary.mkdir();environment={**os.environ,'TMPDIR':str(temporary),'TMP':str(temporary),'TEMP':str(temporary)}
 command=list(map(str,[compiler,'-'+opt,'-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all',*units,'-o',exe]));t=time.monotonic();proc=subprocess.run(command,cwd=output,env=environment,capture_output=True,timeout=90)
 (output/'compile.stdout').write_bytes(proc.stdout);(output/'compile.stderr').write_bytes(proc.stderr);(output/'source').mkdir()
 for unit in units:(output/'source'/unit.name).write_bytes(unit.read_bytes())
 build=dict(actual_source=actual,compiler_sha256=H(compiler.read_bytes()),optimization=opt,command=command,exit_code=proc.returncode,source_sha256={str(x):H(x.read_bytes())for x in units},driver_generator_sha256=H((ROOT/'tests/nomacro_science61/driver61.py').read_bytes()),contract_canonical_Git_blob_sha256=H(contract_bytes),compiler_link_commands=1,compiler_source_units=len(units),compiler_temporary_directory=str(temporary),compile_wall_seconds=time.monotonic()-t,old_E08_compiled_as_literal_E39_link_dependency_but_not_executed=True,original_model_periods=0,all_inherited_physics_bodies_literal=True)
 (output/'BUILD.json').write_text(json.dumps(build,indent=2));assert proc.returncode==0,proc.stderr.decode(errors='replace')
 executions=[];cases=[]
 for case in contract['cases']:
  folder=output/('N'+str(case['cells']));binding=prepare(folder,contract,case,H(contract_bytes));expected_words=42+22*case['cells']
  for mode in('hot','cold'):
   runfolder=folder/mode;runfolder.mkdir();cmd=[str(exe),str(folder/'parameters.txt'),str(folder/'forcing.txt'),mode,str(folder/'hot/checkpoint.bin')];t=time.monotonic()
   proc=subprocess.run(cmd,cwd=runfolder,env=environment,capture_output=True,timeout=90);(runfolder/'stdout').write_bytes(proc.stdout);(runfolder/'stderr').write_bytes(proc.stderr);executions.append(dict(cells=case['cells'],mode=mode,command=cmd,exit_code=proc.returncode,wall_seconds=time.monotonic()-t));(output/'EXECUTION.json').write_text(json.dumps(executions,indent=2));assert proc.returncode==0,(case['cells'],mode,proc.stderr.decode(errors='replace'))
  assert(folder/'hot/final.bin').read_bytes()==(folder/'cold/final.bin').read_bytes()and len((folder/'hot/final.bin').read_bytes())==expected_words*8
  for i in(3,4,5):
   for suffix in('before.bin','after-trial.bin','direct.bin','candidate.bin','committed.bin','observation.txt','direct-observation.txt'):
    assert(folder/'hot'/f'step-{i}-{suffix}').read_bytes()==(folder/'cold'/f'step-{i}-{suffix}').read_bytes()
  observations=[p for mode in('hot','cold')for p in(folder/mode).glob('*-observation.txt')]
  cases.append(dict(cells=case['cells'],context=binding['context'],accepted_coupled_intervals=8,parent_trials_with_original_observation_files=len(observations),full_native_bytes=expected_words*8,own_cold_full_words_exact=True))
 result=dict(status='DYNAMIC_PROFILE_AND_ATOMIC_STATE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,executable_sha256=H(exe.read_bytes()),cases=cases,component_processes=len(executions),compiler_link_commands=1,accepted_coupled_intervals=sum(c['accepted_coupled_intervals']for c in cases),parent_trials_with_original_observation_files=sum(c['parent_trials_with_original_observation_files']for c in cases),actual_trial_operation_counts='Read actual direct and retry original observations independently; no inferred direct counters',original_model_periods=0,implementation_qualified=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output,a.opt)
