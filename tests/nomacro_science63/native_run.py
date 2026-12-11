"""One real12-unit thermal composition build, four shapes and complete own cold."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
UNITS=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_atmosphere_phase_soil39.f90','src/process/mod_soil_phase_inventory_binding56.f90','src/process/mod_closed_soil_freezing57.f90','src/process/mod_profile_gas_soil_energy62.f90','src/process/mod_surface_gas_energy63.f90']
FLAGS=['-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all']

def prepare(folder,contract,case,contract_hash):
 n=case['cells'];p=case['material'][0];at=contract['atmosphere_parameters'];init=case['initial_soil'];surface=contract['initial_surface']
 durations=[(t-b)*contract['time_unit_seconds']for t,b in zip(contract['times'],[init['time'],*contract['times'][:-1]])];assert durations==[10.]*5
 properties=dict(surface_conductance=contract['surface_conductance_W_m2_K'],retention=contract['retention'],albedo=at['albedo'],emissivity=at['emissivity'],sigma=at['sigma_W_m2_K4'],air_contact_W_m2_K=at['air_contact_J_m2_K']/10.,seconds_per_time_unit=contract['time_unit_seconds'],interior_conductance=case['interior_conductance_W_m2_K'])
 payload=dict(model='SG63_COMPLETE_SURFACE_ATMOSPHERE_WATER_ICE_GAS_V1',contract_sha256=contract_hash,case=case,properties=properties,initial_surface=surface,gas_model=contract['gas_model'])
 digest=lambda v:H(json.dumps(v,sort_keys=True,separators=(',',':')).encode());identity=digest(payload);soil_id=digest(dict(parent=identity,role='actual_profile_gas62'))
 binding=dict(context=identity,soil_context=soil_id,**payload);folder.mkdir();(folder/'BINDING.json').write_text(json.dumps(binding,indent=2))
 lines=[payload['model'],str(n),identity,soil_id,'T '+' '.join(repr(properties[k])for k in ['surface_conductance','retention','albedo','emissivity','sigma','air_contact_W_m2_K','seconds_per_time_unit']),' '.join(map(repr,properties['interior_conductance']))]
 for pp in case['material']:
  vals=[pp[k]for k in ['theta_r','theta_s','alpha','n','m']]+[0.]+[pp[k]for k in ['rho','dz','tm','g','latent','water_cp','ice_cp','background_capacity','tmin','tmax','rho_g','gas_cp']]
  lines+=[' '.join(map(repr,vals))+' T '+repr(pp['saturated_reference_psi_m'])]
 theta=[init['total_water_kg_m2'][j]/(case['material'][j]['rho']*case['material'][j]['dz'])for j in range(n)]
 lines+=['T '+' '.join(repr(p[k])for k in ['ice_cp','tmin','tmax']),repr(init['time']),' '.join(map(repr,init['temperature_C'])),' '.join(map(repr,init['total_water_kg_m2'])),' '.join(map(repr,theta)),'T '+' '.join(repr(surface[k])for k in ['liquid','ice','temperature_C']),'64 128 1.0 64 1.0']
 (folder/'parameters.txt').write_text('\n'.join(lines)+'\n');text=' '.join(map(repr,contract['times']))+'\n'
 for soil,f in zip(case['soil_forcing'],contract['surface_forcing']):
  row=soil['face'][1:]+soil['source_in']+soil['source_out']+soil['heat']+soil['source_T']+[contract['gas_model']['reservoir_temperature_C']]*n+[soil['bottom_T'],0.]+[f[k]for k in ['shortwave','longwave_down','air_T','rain','snow','rain_T','snow_T','sublimation','evaporation']]
  assert len(row)==6*n+11;text+=' '.join(map(repr,row))+'\n'
 (folder/'forcing.txt').write_text(text);(folder/'FORCING.json').write_text(json.dumps(dict(times=contract['times'],soil=case['soil_forcing'],surface=contract['surface_forcing'],gas_reservoir_temperature_C=contract['gas_model']['reservoir_temperature_C'],actual_top_water='Actual E33 heated liquid export or actual bare evaporation; prospective fixture top face ignored',gas_mass_model=contract['gas_model']['local_ventilation'],all_initial_donor_availability=True,known_bottom_conduction=[0.]*5),indent=2));return binding

def run(output,opt,provider=None):
 git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip();assert output.is_dir()and not list(output.iterdir())
 start=time.monotonic();compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
 contract_bytes=git('show','HEAD:integration/nomacro-science63/CONTRACT.json');contract=json.loads(contract_bytes);assert[c['cells']for c in contract['cases']]==[1,2,4,34]
 folder=output/'source';folder.mkdir();units=[]
 for name in UNITS+['tests/nomacro_science63/driver63.f90']:
  p=folder/Path(name).name;p.write_bytes(git('show','HEAD:'+name));units.append(p)
 temp=output/'compiler-temp';temp.mkdir();environment={**os.environ,'TMPDIR':str(temp),'TMP':str(temp),'TEMP':str(temp)};flags=['-'+opt,*FLAGS];commands=[];objects=[output/(p.stem+'.o')for p in units]
 build=dict(actual_source=actual,compiler_sha256=H(compiler.read_bytes()),optimization=opt,flags=flags,actual_compile_units=len(units),source_sha256={str(p.relative_to(output)):H(p.read_bytes())for p in units},contract_sha256=H(contract_bytes),commands=commands,original_model_periods=0,implementation_qualified=False)
 if provider is not None:
  assert opt=='O0';old=json.loads((provider/'BUILD.json').read_bytes());assert old['compiler_sha256']==build['compiler_sha256']and old['optimization']=='O0'and old['flags']==flags
  source_pins={key.replace('\\','/'):value for key,value in old['source_sha256'].items()};assert len(source_pins)==len(old['source_sha256'])
  for p in units[:-1]:assert source_pins['source/'+p.name]==H(p.read_bytes())and(provider/'source'/p.name).read_bytes()==p.read_bytes()
  retained=[]
  for p in [provider/(q.stem+'.o')for q in units[:-1]]+sorted(provider.glob('*.mod')):
   b=p.read_bytes();dest=output/p.name;dest.write_bytes(b);assert dest.read_bytes()==b;retained.append(dict(source_path=str(p),copy_path=str(dest),bytes=len(b),sha256=H(b)))
  build['actual_module_object_provider']=dict(path=str(provider),actual_provider_source=old['actual_source'],original_build=old,exact_actual_object_and_module_copies=retained,inherited_test_PASS=False,fresh_real_driver_required=True)
  compile_units=[units[-1]]
 else:compile_units=units
 command=[str(compiler),*flags,'-c',*map(str,compile_units)];t=time.monotonic();proc=subprocess.run(command,cwd=output,env=environment,capture_output=True,timeout=120);(output/'compile.stdout').write_bytes(proc.stdout);(output/'compile.stderr').write_bytes(proc.stderr);commands.append(dict(command=command,returncode=proc.returncode,wall_seconds=time.monotonic()-t));(output/'BUILD.json').write_text(json.dumps(build,indent=2));assert proc.returncode==0,proc.stderr.decode(errors='replace')
 assert all(p.is_file()for p in objects);exe=output/'surface-gas63.exe';command=[str(compiler),*flags,*map(str,objects),'-o',str(exe)];t=time.monotonic();proc=subprocess.run(command,cwd=output,env=environment,capture_output=True,timeout=60);(output/'link.stdout').write_bytes(proc.stdout);(output/'link.stderr').write_bytes(proc.stderr);commands.append(dict(command=command,returncode=proc.returncode,wall_seconds=time.monotonic()-t));(output/'BUILD.json').write_text(json.dumps(build,indent=2));assert proc.returncode==0,proc.stderr.decode(errors='replace')
 executions=[];cases=[]
 for case in contract['cases']:
  folder=output/('N'+str(case['cells']));binding=prepare(folder,contract,case,H(contract_bytes));expected=8*(52+9*case['cells'])
  for mode in ['hot','cold']:
   runfolder=folder/mode;runfolder.mkdir();command=[str(exe),str(folder/'parameters.txt'),str(folder/'forcing.txt'),mode,str(folder/'hot/checkpoint.bin')];t=time.monotonic()
   try:proc=subprocess.run(command,cwd=runfolder,env=environment,capture_output=True,timeout=300)
   except subprocess.TimeoutExpired as error:
    (runfolder/'stdout').write_bytes(error.stdout or b'');(runfolder/'stderr').write_bytes(error.stderr or b'');executions.append(dict(cells=case['cells'],mode=mode,command=command,status='CENSORED_TIMEOUT',returncode=None,wall_seconds=time.monotonic()-t));(output/'EXECUTION.json').write_text(json.dumps(executions,indent=2));raise
   (runfolder/'stdout').write_bytes(proc.stdout);(runfolder/'stderr').write_bytes(proc.stderr);executions.append(dict(cells=case['cells'],mode=mode,command=command,returncode=proc.returncode,wall_seconds=time.monotonic()-t));(output/'EXECUTION.json').write_text(json.dumps(executions,indent=2));assert proc.returncode==0,(case['cells'],mode,proc.stderr.decode(errors='replace'))
  assert(folder/'hot/final.bin').read_bytes()==(folder/'cold/final.bin').read_bytes()and len((folder/'hot/final.bin').read_bytes())==expected
  for step in [3,4,5]:
   for p in (folder/'hot').glob('step-'+str(step)+'-*'):
    q=folder/'cold'/p.name;assert q.is_file()and q.read_bytes()==p.read_bytes(),('Own cold output differs',case['cells'],p.name)
  committed=[p for mode in ['hot','cold']for p in (folder/mode).glob('step-*-committed.bin')];assert len(committed)==8
  cases.append(dict(cells=case['cells'],context=binding['context'],accepted_coupled_intervals=len(committed),full_native_bytes=expected,own_cold_all_output_members_exact=True));print('ACTUAL_REAL_COMPOSITION_OBSERVED',opt,case['cells'],'cells',flush=True)
 result=dict(status='REAL_FULL_SURFACE_ATMOSPHERE_WATER_ICE_GAS_AND_OWN_ATOMIC_STATE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,cases=cases,component_processes=len(executions),compiler_link_commands=len(commands),actual_compiled_source_units_this_execution=len(compile_units),actual_complete_source_closure=len(units),accepted_coupled_intervals=sum(c['accepted_coupled_intervals']for c in cases),implementation_qualified=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_model_periods=0,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--opt',choices=['O0','O2'],required=True);parser.add_argument('--provider',type=Path);args=parser.parse_args();run(args.output,args.opt,args.provider)
