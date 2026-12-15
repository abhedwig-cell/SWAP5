"""Compile native shared surface contracts. No Python physics or production dispatch."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCES=['src/solver/mod_soil_water_solver_contract.f90','src/solver/mod_process_hydraulic_view.f90',
 'src/process/mod_root_water_uptake_process.f90','src/process/mod_restricted_surface_evaporation.f90',
 'src/process/mod_b2_canopy_interval.f90','src/process/mod_b2_shared_surface_energy.f90',
 'tests/b2-native/caloric_surface_driver.f90']
def run(out,opt):
 out.mkdir(parents=True,exist_ok=True)
 exe=out/'caloric_surface.exe'
 command=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all',
  '-ffpe-trap=invalid,zero,overflow',*[str(ROOT/p) for p in SOURCES],'-o',str(exe)]
 start=time.perf_counter();build=subprocess.run(command,cwd=out,capture_output=True,text=True)
 if build.returncode:raise RuntimeError(build.stderr)
 compile_s=time.perf_counter()-start
 start=time.perf_counter();result=subprocess.run([str(exe)],cwd=out,capture_output=True,text=True)
 if result.returncode:raise RuntimeError(result.stdout+result.stderr)
 assert 'B2_CALORIC_SURFACE=PASS' in result.stdout
 receipt=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,stdout=result.stdout,
  compile_s=compile_s,native_s=time.perf_counter()-start,command=command,
  source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in SOURCES})
 (out/'caloric_surface_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps(receipt,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
