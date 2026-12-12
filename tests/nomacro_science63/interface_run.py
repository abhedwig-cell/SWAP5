"""Actual minimal 12-unit O0 compile/link and real initial-state feedback only."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science63.interface_driver import source
UNITS=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_atmosphere_phase_soil39.f90','src/process/mod_soil_phase_inventory_binding56.f90','src/process/mod_closed_soil_freezing57.f90','src/process/mod_profile_gas_soil_energy62.f90','src/process/mod_surface_gas_energy63.f90']
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output):
 git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip();assert output.is_dir() and not list(output.iterdir())
 compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 contract_bytes=git('show','HEAD:integration/nomacro-science63/CONTRACT.json');contract=json.loads(contract_bytes);folder=output/'source';folder.mkdir();units=[]
 for name in UNITS:
  p=folder/Path(name).name;p.write_bytes(git('show','HEAD:'+name));units.append(p)
 driver=folder/'interface63.f90';driver.write_text(source(contract));units.append(driver)
 temp=output/'compiler-temp';temp.mkdir();environment={**os.environ,'TMPDIR':str(temp),'TMP':str(temp),'TEMP':str(temp)}
 flags=['-O0','-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all'];commands=[];start=time.monotonic()
 command=[str(compiler),*flags,'-c',*map(str,units)];t=time.monotonic();p=subprocess.run(command,cwd=output,env=environment,capture_output=True,timeout=120);(output/'compile.stdout').write_bytes(p.stdout);(output/'compile.stderr').write_bytes(p.stderr);commands.append(dict(command=command,returncode=p.returncode,wall_seconds=time.monotonic()-t))
 record=dict(actual_source=actual,compiler_sha256=H(compiler.read_bytes()),optimization='O0',flags=flags,actual_compile_units=len(units),source_sha256={str(p.relative_to(output)):H(p.read_bytes())for p in units},commands=commands,contract_sha256=H(contract_bytes),scope='Initial constructor/stock/native interface only, not evolving thermal qualification',whole_SWAP_energy_qualified=False)
 (output/'BUILD.json').write_text(json.dumps(record,indent=2));assert p.returncode==0,p.stderr.decode(errors='replace')
 objects=[output/(p.stem+'.o')for p in units];assert all(p.is_file()for p in objects);exe=output/'interface63.exe';command=[str(compiler),*flags,*map(str,objects),'-o',str(exe)];t=time.monotonic();p=subprocess.run(command,cwd=output,env=environment,capture_output=True,timeout=60);(output/'link.stdout').write_bytes(p.stdout);(output/'link.stderr').write_bytes(p.stderr);commands.append(dict(command=command,returncode=p.returncode,wall_seconds=time.monotonic()-t));(output/'BUILD.json').write_text(json.dumps(record,indent=2));assert p.returncode==0,p.stderr.decode(errors='replace')
 t=time.monotonic();p=subprocess.run([str(exe)],cwd=output,env=environment,capture_output=True,timeout=60);(output/'execute.stdout').write_bytes(p.stdout);(output/'execute.stderr').write_bytes(p.stderr);execution=dict(command=[str(exe)],returncode=p.returncode,wall_seconds=time.monotonic()-t);(output/'EXECUTION.json').write_text(json.dumps(execution,indent=2));assert p.returncode==0,p.stderr.decode(errors='replace')
 initial=(output/'initial.bin').read_bytes();assert len(initial)==488
 for name in ['after-reseed.bin','own-cold.bin','after-bad-1.bin','after-bad-2.bin','after-bad-3.bin']:assert (output/name).read_bytes()==initial
 result=dict(status='REAL_O0_CONSTRUCTOR_STOCK_AND_ATOMIC_NATIVE_INTERFACE_PASS',actual_source=actual,actual_compile_units=len(units),compiler_link_commands=2,actual_component_processes=1,full_native_bytes=488,actual_bad_native_refusals=3,original_model_periods=0,evolving_thermal_qualified=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':run(Path(sys.argv[1]))
