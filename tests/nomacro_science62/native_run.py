"""Selected new water/gas/ice profile executions; never replay an original period."""
import argparse,hashlib,io,json,os,shutil,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science62.driver62 import source
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='346776ea9d813b3acec3ddaa285e0a045b2b72ba';PATH='integration/nomacro-science62/PROSPECTIVE/SCIENCE62_EXPLICIT_WATER_GAS_PHASE_V2.zip';SHA='b29acc2b44f729660e9a1616cfa3269a430c52b355600396578476ba2de530da'
UNITS=['src/process/mod_phase_energy13.f90','src/process/mod_soil_phase_inventory_binding56.f90','src/process/mod_closed_soil_freezing57.f90','src/process/mod_profile_gas_soil_energy62.f90']
def line(values):return ' '.join('T'if x is True else'F'if x is False else repr(x)for x in values)
def prepare(folder,case,contract_hash):
 n=case['cells'];init=case['initial'];identity=H(json.dumps(dict(contract=contract_hash,case=case),sort_keys=True,separators=(',',':'),allow_nan=False).encode());folder.mkdir();binding=dict(context=identity,contract_sha256=contract_hash,case=case,prospective_data=DATA,original_or_synthetic_roles_preserved=True);(folder/'BINDING.json').write_text(json.dumps(binding,indent=2));rows=['PG62_EXPLICIT_WATER_GAS_PHASE_V2',str(n),identity,repr(init['time']),line(init['temperature']),line(init['water']),line(init['theta'])]
 for p in case['material']:
  vals=[p[k]for k in ['theta_r','theta_s','alpha','n','m']]+[0.]+[p[k]for k in ['rho','dz','tm','g','latent','water_cp','ice_cp','background_capacity','tmin','tmax','rho_g','gas_cp','saturated_reference_known','saturated_reference_psi_m']];rows.append(line(vals))
 rows.append('64 1.0');(folder/'parameters.txt').write_text('\n'.join(rows)+'\n');rows=[]
 for f in case['forcing']:
  rows+=[repr(f['time']),line(f['water0']),line(f['water1']),line(f['theta0']),line(f['theta1'])]
  for key in ['face','in','out']:
   rows.append(line([x for pair in zip(f['water_'+key],f['gas_'+key])for x in pair]))
  rows.append(line([x for pair in zip(f['water_source_T'],f['gas_source_T'])for x in pair]));rows.append(line([x for pair in zip(f['water_source_known'],f['gas_source_known'])for x in pair]))
  rows.append(line([x for pair in zip(f['water_boundary_T'],f['gas_boundary_T'])for x in pair]));rows.append(line([x for pair in zip(f['water_boundary_known'],f['gas_boundary_known'])for x in pair]))
  rows+=[line(f['integrated_conductance']),line(f['heat']),line([True]*n),line(f['boundary_heat']),line(f['boundary_contact']),line(f['boundary_contact_T']),line(f['boundary_heat_known']),line(f['boundary_contact_known'])]
 (folder/'forcing.txt').write_text('\n'.join(rows)+'\n');return binding
def run(output,opt,reuse=None):
 git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT);assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();assert output.is_dir()and not list(output.iterdir());compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
 raw=git('show',DATA+':'+PATH);assert H(raw)==SHA
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
  for name,pin in mf['files'].items():
   b=z.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  fixture=json.loads(z.read('PROSPECTIVE_CASES_V2.json'))
 assert [c['cells']for c in fixture['cases']]==[1,2,34];contract=git('show',actor+':integration/nomacro-science62/CONTRACT.json');(output/'CONTRACT.json').write_bytes(contract)
 for name in UNITS[:-1]:assert git('show',actor+':'+name)==git('show','45b71f7f7ffe7f12920e04806c07364903d6f6bd:'+name)
 snapshots=output/'source';snapshots.mkdir()
 for name in UNITS:(snapshots/Path(name).name).write_bytes((ROOT/name).read_bytes())
 driver=output/'driver62.f90';driver.write_text(source());exe=output/'profile-gas62.exe';temporary=output/'compiler-temp';temporary.mkdir();environment={**os.environ,'TMPDIR':str(temporary),'TMP':str(temporary),'TEMP':str(temporary)};flags=['-'+opt,'-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all'];commands=[];reused=None
 if reuse is not None:
  assert opt=='O0';old=json.loads((reuse/'BUILD.json').read_bytes());assert old['returncode']==0 and old['optimization']==opt and old['compiler_sha256']==H(compiler.read_bytes())and old['link_executions']==old['model_executions']==0
  for name in UNITS:assert old['source_sha256'][name]==H((ROOT/name).read_bytes())
  for name,pin in {**old['objects'],**old['modules']}.items():assert H((reuse/name).read_bytes())==pin
  commands=[[str(compiler),*flags,'-I'+str(reuse),'-c',str(driver),'-o',str(output/'driver62.o')],[str(compiler),*flags,*[str(reuse/(Path(n).stem+'.o'))for n in UNITS],str(output/'driver62.o'),'-o',str(exe)]];reused=dict(resource=str(reuse),actual_module_compilation_source=old['actual_source'],objects=old['objects'],interfaces=old['modules'],unchanged_module_sources_exact=True)
 else:commands=[[str(compiler),*flags,'-c',*[str(snapshots/Path(n).name)for n in UNITS],str(driver)],[str(compiler),*flags,*[str(output/(Path(n).stem+'.o'))for n in UNITS],str(output/'driver62.o'),'-o',str(exe)]]
 invocations=[];start=time.monotonic();build=dict(actual_source=actor,optimization=opt,compiler_sha256=H(compiler.read_bytes()),source_sha256={n:H((ROOT/n).read_bytes())for n in UNITS},driver_generator_sha256=H((ROOT/'tests/nomacro_science62/driver62.py').read_bytes()),driver_sha256=H(driver.read_bytes()),contract_canonical_sha256=H(contract),prospective_data=DATA,reused_module_products=reused,invocations=invocations,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False)
 for i,command in enumerate(commands):
  p=subprocess.run(command,cwd=output,env=environment,capture_output=True,timeout=120);(output/f'compile-{i}.stdout').write_bytes(p.stdout);(output/f'compile-{i}.stderr').write_bytes(p.stderr);invocations.append(dict(argv=command,returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr)));(output/'BUILD.json').write_text(json.dumps(build,indent=2));assert p.returncode==0,p.stderr.decode(errors='replace')
 build['produced_objects']={p.name:H(p.read_bytes())for p in output.glob('*.o')};build['produced_interfaces']={p.name:H(p.read_bytes())for p in output.glob('*.mod')};(output/'BUILD.json').write_text(json.dumps(build,indent=2));executions=[];cases=[]
 for case in fixture['cases']:
  folder=output/('N'+str(case['cells']));binding=prepare(folder,case,H(contract))
  for mode in ['hot','cold']:
   runfolder=folder/mode;runfolder.mkdir();command=[str(exe),str(folder),mode,str(folder/'hot/checkpoint.bin')];before=time.monotonic();p=subprocess.run(command,cwd=runfolder,env=environment,capture_output=True,timeout=300);(runfolder/'stdout').write_bytes(p.stdout);(runfolder/'stderr').write_bytes(p.stderr);executions.append(dict(cells=case['cells'],mode=mode,argv=command,returncode=p.returncode,wall_seconds=time.monotonic()-before));(output/'EXECUTION.json').write_text(json.dumps(executions,indent=2));assert p.returncode==0,(case['cells'],mode,p.stdout.decode(errors='replace'),p.stderr.decode(errors='replace'))
  assert (folder/'hot/final.bin').read_bytes()==(folder/'cold/final.bin').read_bytes();assert len((folder/'hot/final.bin').read_bytes())==8*(25+9*case['cells'])
  hot={p.name:p.read_bytes()for p in (folder/'hot').glob('step-2-*')};cold={p.name:p.read_bytes()for p in (folder/'cold').glob('step-2-*')};assert all(hot[n]==b for n,b in cold.items());cases.append(dict(cells=case['cells'],accepted_profile_intervals=3,original_hot_cold_full_state_exact=True,all_cold_actual_direct_retry_packets_equal_hot=True,full_native_bytes=8*(25+9*case['cells'])))
 interval_files=[p for case in fixture['cases']for mode in ['hot','cold']for p in (output/('N'+str(case['cells']))/mode).glob('step-*-committed.bin')]
 leaf_files=[p for case in fixture['cases']for mode in ['hot','cold']for p in (output/('N'+str(case['cells']))/mode).glob('step-*-leaf-*-request.txt')]
 observation_files=[p for case in fixture['cases']for mode in ['hot','cold']for p in (output/('N'+str(case['cells']))/mode).glob('step-*-observation.txt')]
 assert len(interval_files)==9 and len(leaf_files)==222
 result=dict(status='SELECTED_WATER_GAS_ICE_PROFILE_AND_ATOMIC_STATE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actor,compiler_sha256=H(compiler.read_bytes()),optimization=opt,executable_sha256=H(exe.read_bytes()),cases=cases,component_processes=len(executions),actual_new_compiler_commands=len(commands),actual_original_periods_reexecuted=0,accepted_profile_intervals=len(interval_files),actual_direct_retry_leaf_packets=len(leaf_files),actual_parent_observation_files=len(observation_files),private_intermediate_root_evaluations_not_claimed_archived=True,root_counts_are_actual_residual_helper_invocations_not_claimed_E13_or_partition_call_counts=True,qualified=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start);(output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--variant',choices=['O0','O2'],required=True);p.add_argument('--reuse-interface',type=Path);a=p.parse_args();run(a.output,a.variant,a.reuse_interface)
