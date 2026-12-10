"""Selected local real60 producer, actual staged ledgers and exact full cold state."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science60.driver60 import source
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 start=time.monotonic();git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip()
 assert output.is_dir()and not list(output.iterdir())
 compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
 seams=json.loads((ROOT/'tests/nomacro_science60/QUERY_SEAMS_V1.json').read_bytes())
 for name,row in seams['queries'].items():
  b=git('show',actual+':'+name)
  for insertion in row['insertions']:
   raw=insertion.encode();assert b.count(raw)==1;b=b.replace(raw,b'',1)
  assert b==git('show',seams['baseline']+':'+name)and H(b)==row['baseline_sha256']
 path=ROOT/'integration/nomacro-science60/CONTRACT.json';contract=json.loads(path.read_bytes());p=contract['material'];init=contract['initial_soil'];surface=contract['initial_surface'];at=contract['atmosphere_parameters'];times=contract['times']
 durations=[(t-b)*contract['time_unit_seconds']for t,b in zip(times,[init['time'],*times[:-1]])];assert durations==[10.]*5
 properties=dict(surface_conductance=contract['surface_contact_W_m2_K'],retention=contract['retention'],albedo=at['albedo'],emissivity=at['emissivity'],sigma=at['sigma_W_m2_K4'],air_contact_W_m2_K=at['air_contact_J_m2_K']/durations[0],soil_conductance=contract['soil_interface_W_m2_K'],seconds_per_time_unit=contract['time_unit_seconds'])
 payload=dict(model='SF60_EXPLICIT_STAGED_SURFACE_ATMOSPHERE_FROZEN_COLUMN_V1',contract_sha256=H(git('show',actual+':integration/nomacro-science60/CONTRACT.json').replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')),material=p,initial_soil=init,initial_surface=surface,properties=properties)
 identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());soil_id=H(json.dumps(dict(parent=identity,role='soil59'),sort_keys=True,separators=(',',':')).encode());ids=[H(json.dumps(dict(parent=identity,role='soil58',cell=j+1),sort_keys=True,separators=(',',':')).encode())for j in range(2)]
 binding=dict(context=identity,soil_context=soil_id,cell_contexts=ids,**payload);(output/'BINDING.json').write_text(json.dumps(binding,indent=2))
 vals=[p[k]for k in('theta_r','theta_s','alpha','n','m')]+[0.]+[p[k]for k in('rho','dz','tm','g','latent','water_cp','ice_cp','background_capacity','tmin','tmax')]
 policy=dict(max_iterations=64,max_bare_iterations=128,relaxation=1.,soil_max_iterations=64,soil_relaxation=1.,interface_physical_gate_J_m2=1e-5/64,internal_interface_target_J_m2=1e-5/1024,internal_bare_scalar_target_J_m2=1e-5/16384)
 lines=[payload['model'],'T '+' '.join(repr(properties[k])for k in('surface_conductance','retention','albedo','emissivity','sigma','air_contact_W_m2_K')),'MANUFACTURED_STAGED_SURFACE_AND_RIGID_SOIL60',identity,soil_id,*ids,'T '+repr(properties['soil_conductance'])+' '+repr(properties['seconds_per_time_unit']),'MANUFACTURED_PRESCRIBED_LIQUID_FULL_THERMAL_CHILD59','T F F F','MANUFACTURED_RIGID_PUBLISHED_PHASE_APPROXIMATION60',' '.join(map(repr,vals)),'T '+' '.join(repr(p[k])for k in('ice_cp','tmin','tmax')),'MANUFACTURED_EXPLICIT_PURE_WATER_SURFACE60','T T '+repr(init['time'])+' '+' '.join(map(repr,init['temperature_C']+init['total_water_kg_m2'])),'EXPLICIT_TWO_CELL_INITIAL60','T '+' '.join(repr(surface[k])for k in('liquid','ice','temperature_C')),'EXPLICIT_SURFACE_COLUMN_INITIAL60','64 128 1.0 64 1.0']
 (output/'parameters.txt').write_text('\n'.join(lines)+'\n');text=' '.join(map(repr,times))+'\n'
 for soil,f in zip(contract['soil_forcing'],contract['surface_forcing']):
  row=soil['face'][1:]+soil['source_in']+soil['source_out']+soil['heat']+soil['source_T']+[soil['bottom_T'],0.]+[f[k]for k in('shortwave','longwave_down','air_T','rain','snow','rain_T','snow_T','sublimation','evaporation')]
  assert len(row)==21;text+=' '.join(map(repr,row))+'\n'
 (output/'forcing.txt').write_text(text);(output/'FORCING.json').write_text(json.dumps(dict(times=times,soil=contract['soil_forcing'],surface=contract['surface_forcing'],actual_soil_top_face='Produced by real E33 export or actual prescribed bare evaporation; old59 fixture top face ignored',known_bottom_conduction=[0.]*5),indent=2));(output/'NUMERICAL_POLICY.json').write_text(json.dumps(policy,indent=2))
 driver=output/'driver60.f90';driver.write_text(source());exe=output/'surface-frozen60.exe'
 units=[ROOT/n for n in('src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_atmosphere_phase_soil39.f90','src/process/mod_soil_phase_inventory_binding56.f90','src/process/mod_closed_soil_freezing57.f90','src/process/mod_open_soil_energy58.f90','src/process/mod_coupled_soil_energy59.f90','src/process/mod_surface_frozen_energy60.f90')]+[driver]
 temporary=output/'compiler-temp';temporary.mkdir();environment={**os.environ,'TMPDIR':str(temporary),'TMP':str(temporary),'TEMP':str(temporary)}
 command=list(map(str,[compiler,'-'+opt,'-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all',*units,'-o',exe]))
 proc=subprocess.run(command,cwd=output,env=environment,capture_output=True,timeout=90)
 (output/'compile.stdout').write_bytes(proc.stdout);(output/'compile.stderr').write_bytes(proc.stderr);(output/'source').mkdir()
 for unit in units:(output/'source'/unit.name).write_bytes(unit.read_bytes())
 build=dict(actual_source=actual,compiler_sha256=H(compiler.read_bytes()),optimization=opt,command=command,exit_code=proc.returncode,source_sha256={str(x):H(x.read_bytes())for x in units},driver_generator_sha256=H((ROOT/'tests/nomacro_science60/driver60.py').read_bytes()),contract_sha256=H(git('show',actual+':integration/nomacro-science60/CONTRACT.json').replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')),compiler_link_commands=1,compiler_source_units=len(units),compiler_temporary_directory=str(temporary),old_E08_compiled_as_literal_E39_link_dependency_but_not_executed=True,original_model_periods=0,old_complete_body_and_type_inverses_exact=True)
 (output/'BUILD.json').write_text(json.dumps(build,indent=2));assert proc.returncode==0,proc.stderr.decode(errors='replace')
 executions=[]
 for mode in('hot','cold'):
  folder=output/mode;folder.mkdir();cmd=[str(exe),str(output/'parameters.txt'),str(output/'forcing.txt'),mode,str(output/'hot/checkpoint.bin')]
  proc=subprocess.run(cmd,cwd=folder,env=environment,capture_output=True,timeout=90);(folder/'stdout').write_bytes(proc.stdout);(folder/'stderr').write_bytes(proc.stderr);executions.append(dict(mode=mode,command=cmd,exit_code=proc.returncode));(output/'EXECUTION.json').write_text(json.dumps(executions,indent=2));assert proc.returncode==0,(mode,proc.stderr.decode(errors='replace'))
 assert(output/'hot/final.bin').read_bytes()==(output/'cold/final.bin').read_bytes()
 for i in(3,4,5):
  for suffix in('before.bin','after-trial.bin','direct.bin','candidate.bin','committed.bin','observation.txt','direct-observation.txt'):
   assert(output/'hot'/f'step-{i}-{suffix}').read_bytes()==(output/'cold'/f'step-{i}-{suffix}').read_bytes()
 observations=[]
 for mode in('hot','cold'):
  observations += [p for p in(output/mode).glob('*-observation.txt')]
 result=dict(status='SURFACE_ATMOSPHERE_FROZEN_COLUMN_AND_ATOMIC_STATE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,context=identity,executable_sha256=H(exe.read_bytes()),component_processes=2,compiler_link_commands=1,accepted_coupled_intervals=8,parent_trials_with_original_observation_files=len(observations),actual_trial_operation_counts='Read both direct and retry original observations; no doubled or inferred direct counters',own_cold_full_688byte_words_exact=True,original_model_periods=0,implementation_qualified=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output,a.opt)
