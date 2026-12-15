"""Small native state closure; cold read is a separate executable invocation."""
import argparse,hashlib,json,subprocess,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCES=['src/solver/mod_soil_water_solver_contract.f90','src/process/mod_restricted_surface_evaporation.f90',
 'src/runtime/mod_b2_interval_state.f90','src/adapter/mod_b2_restart_file.f90','tests/b2-native/state_driver.f90']
def run(out,opt):
 out.mkdir(parents=True,exist_ok=True);exe=out/'state.exe';path=out/(str(uuid.uuid4())+'.b2state')
 cmd=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-ffpe-trap=invalid,zero,overflow',
      *[str(ROOT/p) for p in SOURCES],'-o',str(exe)]
 t=time.perf_counter();a=subprocess.run(cmd,cwd=out,capture_output=True,text=True)
 if a.returncode:raise RuntimeError(a.stderr)
 compile_s=time.perf_counter()-t;t=time.perf_counter();stdout=''
 for mode in ['write','read']:
  a=subprocess.run([str(exe),str(path),mode],cwd=out,capture_output=True,text=True)
  stdout+=a.stdout
  if a.returncode:raise RuntimeError(a.stdout+a.stderr)
 receipt=dict(status='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,compile_s=compile_s,native_s=time.perf_counter()-t,
              stdout=stdout,source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in SOURCES})
 (out/'state_receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
