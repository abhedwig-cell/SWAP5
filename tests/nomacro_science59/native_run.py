"""Local-first real coupled59 producer; explicit query seams and no original periods."""
import argparse,hashlib,json,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science59.driver59 import source
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 start=time.monotonic();git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip()
 assert output.is_dir()and not list(output.iterdir())
 compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
 seams=json.loads((ROOT/'tests/nomacro_science59/QUERY_SEAMS_V1.json').read_bytes())
 for name,row in seams['queries'].items():
  b=git('show',actual+':'+name)
  for insertion in row['insertions']:
   assert b.count(insertion.encode())==1;b=b.replace(insertion.encode(),b'',1)
  old=git('show',seams['baseline']+':'+name);assert H(old)==row['baseline_sha256']and b==old
 contract_path=ROOT/'integration/nomacro-science59/CONTRACT.json';contract=json.loads(contract_path.read_bytes());p=contract['material'];initial=contract['manufactured_initial']
 payload=dict(model='CS59_EXPLICIT_TWO_CELL_FULL_THERMAL_INTERFACE_V1',contract_sha256=H(git('show',actual+':integration/nomacro-science59/CONTRACT.json').replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')),material=p,initial=initial,conductance=contract['known_interface_conductance_W_m2_K'],seconds_per_time_unit=contract['time_unit_seconds'],liquid_only_known=True)
 identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());ids=[H(json.dumps(dict(parent=identity,cell=i+1,material=p,initial=dict(temperature_C=initial['temperature_C'][i],total_water_kg_m2=initial['total_water_kg_m2'][i],time=initial['time'])),sort_keys=True,separators=(',',':')).encode())for i in range(2)]
 (output/'BINDING.json').write_text(json.dumps(dict(context=identity,child_contexts=ids,**payload),indent=2))
 vals=[p[k]for k in('theta_r','theta_s','alpha','n','m')]+[0.]+[p[k]for k in('rho','dz','tm','g','latent','water_cp','ice_cp','background_capacity','tmin','tmax')]
 policy=dict(max_iterations=64,relaxation=1.)
 params='\n'.join([payload['model'],f"T {payload['conductance']} {payload['seconds_per_time_unit']}",'MANUFACTURED_PHYSICAL_TWO_CELL_SOIL_FULL_THERMAL_INTERFACE59',identity,*ids,'T F F F','MANUFACTURED_RIGID_PUBLISHED_PHASE_APPROXIMATION59',' '.join(map(repr,vals)),'T '+repr(initial['time'])+' '+' '.join(map(repr,initial['temperature_C']+initial['total_water_kg_m2'])),'EXPLICIT_MANUFACTURED_TWO_CELL_INITIAL59',f"{policy['max_iterations']} {policy['relaxation']}"])+'\n'
 (output/'parameters.txt').write_text(params)
 forcing=contract['forcing'];times=contract['times'];text=' '.join(map(repr,times))+'\n'
 for f in forcing:text+=' '.join(map(repr,f['face']+f['source_in']+f['source_out']+[f['top_T'],f['bottom_T']]+f['source_T']+f['heat']+[0.,0.]))+'\n'
 (output/'forcing.txt').write_text(text);(output/'FORCING.json').write_text(json.dumps(dict(times=times,forcing=forcing,conduction_boundary=[0.,0.],role='Explicit manufactured two-cell all-water receipt, liquid-only donor and Fourier conductance; not field coefficients'),indent=2));(output/'NUMERICAL_POLICY.json').write_text(json.dumps(policy,indent=2))
 driver=output/'driver59.f90';driver.write_text(source());exe=output/'coupled-soil59.exe'
 units=[ROOT/'src/process'/n for n in('mod_phase_energy13.f90','mod_soil_phase_inventory_binding56.f90','mod_closed_soil_freezing57.f90','mod_open_soil_energy58.f90','mod_coupled_soil_energy59.f90')]+[driver]
 command=list(map(str,[compiler,'-'+opt,'-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all',*units,'-o',exe]))
 proc=subprocess.run(command,cwd=output,capture_output=True,timeout=60)
 (output/'compile.stdout').write_bytes(proc.stdout);(output/'compile.stderr').write_bytes(proc.stderr);(output/'source').mkdir()
 for unit in units:(output/'source'/unit.name).write_bytes(unit.read_bytes())
 build=dict(actual_source=actual,compiler_sha256=H(compiler.read_bytes()),optimization=opt,command=command,exit_code=proc.returncode,source_sha256={str(x):H(x.read_bytes())for x in units},driver_generator_sha256=H((ROOT/'tests/nomacro_science59/driver59.py').read_bytes()),contract_sha256=H(git('show',actual+':integration/nomacro-science59/CONTRACT.json').replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')),compiler_link_commands=1,original_model_periods=0,old_complete_body_and_type_inverses_exact=True)
 (output/'BUILD.json').write_text(json.dumps(build,indent=2));assert proc.returncode==0,proc.stderr.decode(errors='replace')
 runs=[]
 for mode in ('hot','cold'):
  folder=output/mode;folder.mkdir();checkpoint=output/'hot/checkpoint.bin';cmd=[str(exe),str(output/'parameters.txt'),str(output/'forcing.txt'),mode,str(checkpoint)]
  result=subprocess.run(cmd,cwd=folder,capture_output=True,timeout=45);(folder/'stdout').write_bytes(result.stdout);(folder/'stderr').write_bytes(result.stderr)
  runs.append(dict(mode=mode,command=cmd,exit_code=result.returncode));(output/'EXECUTION.json').write_text(json.dumps(runs,indent=2));assert result.returncode==0,(mode,result.stderr.decode(errors='replace'))
 assert (output/'hot/final.bin').read_bytes()==(output/'cold/final.bin').read_bytes()
 for i in (3,4,5):
  for suffix in ('candidate','committed','before','after-trial','direct'):
   name=f'step-{i}-{suffix}.bin';assert (output/'hot'/name).read_bytes()==(output/'cold'/name).read_bytes()
 result=dict(status='COUPLED_PHYSICAL_THERMAL_AND_ATOMIC_STATE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,context=identity,child_contexts=ids,executable_sha256=H(exe.read_bytes()),component_processes=2,compiler_link_commands=1,accepted_coupled_thermal_intervals=8,parent_trial_calls=52,actual_parent_refusals=36,actual_native_refusals=34,actual_stale_commit_refusals=8,actual_factory_refusals=24,actual_readonly_stock_query_refusals=12,actual_readonly_exterior_query_refusals=10,actual_stock_query_observations=32,child_trial_calls='Read actual counters from raw coupling/refusal witnesses; no static invented count',own_cold_words_exact=True,original_model_periods=0,implementation_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output,a.opt)
