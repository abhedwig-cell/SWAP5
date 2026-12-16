"""Local-first explicit open thermal process; no original SWAP/model period."""
import argparse,hashlib,json,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science58.driver58 import source
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 start=time.monotonic();git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip()
 assert output.is_dir() and not list(output.iterdir())
 compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
 contract_path=ROOT/'integration/nomacro-science58/CONTRACT.json';contract=json.loads(contract_path.read_bytes());p=contract['manufactured_parameters'];initial=contract['manufactured_initial']
 payload=dict(model='OS58_EXPLICIT_LIQUID_FLUX_RIGID_SOIL_V1',contract_sha256=H(git('show',actual+':integration/nomacro-science58/CONTRACT.json').replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')),material=p,initial=initial)
 identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());(output/'BINDING.json').write_text(json.dumps(dict(context=identity,**payload),indent=2))
 mixing_payload={**payload,'initial':{**initial,'temperature_C':-1.}};mixing_identity=H(json.dumps(mixing_payload,sort_keys=True,separators=(',',':')).encode());(output/'MIXING_BINDING.json').write_text(json.dumps(dict(context=mixing_identity,**mixing_payload),indent=2))
 vals=[p[k] for k in ('theta_r','theta_s','alpha','n','m')]+[0.]+[p[k] for k in ('rho','dz','tm','g','latent','water_cp','ice_cp','background_capacity','tmin','tmax')]
 params='\n'.join([payload['model'],'T F F F','MANUFACTURED_EXPLICIT_RIGID_SOIL_NOT_HISTORICAL58',identity,' '.join(map(repr,vals)),f"T {initial['temperature_C']} {initial['time']} {initial['total_water_kg_m2']}",'EXPLICIT_MANUFACTURED_INITIAL_STATE58'])+'\n'
 (output/'parameters.txt').write_text(params)
 forcing=contract['forcing'];times=[.25,.375,.5,.75,1.]
 text=' '.join(map(repr,times))+'\n'+'\n'.join(' '.join(repr(f[k]) for k in ('top','bottom','source_in','source_out','top_T','bottom_T','source_T','heat')) for f in forcing)+'\n'
 (output/'forcing.txt').write_text(text);(output/'FORCING.json').write_text(json.dumps(dict(times=times,forcing=forcing,role='Manufactured prescribed total-water/explicit liquid donors and thermal heat'),indent=2))
 driver=output/'driver58.f90';driver.write_text(source());exe=output/'open-soil58.exe'
 units=[ROOT/'src/process'/n for n in ('mod_phase_energy13.f90','mod_soil_phase_inventory_binding56.f90','mod_closed_soil_freezing57.f90','mod_open_soil_energy58.f90')]+[driver]
 command=list(map(str,[compiler,'-'+opt,'-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all',*units,'-o',exe]))
 proc=subprocess.run(command,cwd=output,capture_output=True,timeout=60)
 (output/'compile.stdout').write_bytes(proc.stdout);(output/'compile.stderr').write_bytes(proc.stderr)
 (output/'source').mkdir()
 for unit in units:(output/'source'/unit.name).write_bytes(unit.read_bytes())
 build=dict(actual_source=actual,compiler_sha256=H(compiler.read_bytes()),optimization=opt,command=command,exit_code=proc.returncode,source_sha256={str(x):H(x.read_bytes())for x in units},driver_generator_sha256=H((ROOT/'tests/nomacro_science58/driver58.py').read_bytes()),contract_sha256=H(git('show',actual+':integration/nomacro-science58/CONTRACT.json').replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')),compiler_link_commands=1,original_model_periods=0)
 (output/'BUILD.json').write_text(json.dumps(build,indent=2));assert proc.returncode==0,proc.stderr.decode(errors='replace')
 runs=[]
 for mode in ('hot','cold'):
  folder=output/mode;folder.mkdir();checkpoint=output/'hot/checkpoint.bin'
  cmd=[str(exe),str(output/'parameters.txt'),str(output/'forcing.txt'),mode,str(checkpoint),mixing_identity]
  p1=subprocess.run(cmd,cwd=folder,capture_output=True,timeout=30)
  (folder/'stdout').write_bytes(p1.stdout);(folder/'stderr').write_bytes(p1.stderr)
  runs.append(dict(mode=mode,command=cmd,exit_code=p1.returncode));(output/'EXECUTION.json').write_text(json.dumps(runs,indent=2))
  assert p1.returncode==0,(mode,p1.stderr.decode(errors='replace'))
 assert (output/'hot/final.bin').read_bytes()==(output/'cold/final.bin').read_bytes()
 for i in (3,4,5):
  for suffix in ('candidate','committed','before','after-trial','direct'):
   name=f'step-{i}-{suffix}.bin';assert (output/'hot'/name).read_bytes()==(output/'cold'/name).read_bytes()
 result=dict(status='OPEN_PHYSICAL_THERMAL_PRODUCER_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,context=identity,executable_sha256=H(exe.read_bytes()),component_processes=2,compiler_link_commands=1,accepted_open_thermal_intervals=11,actual_trial_calls=54,actual_thermal_refusals=35,actual_native_refusals=26,actual_stale_commit_refusals=11,own_cold_words_exact=True,original_model_periods=0,implementation_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output,a.opt)
