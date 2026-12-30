import argparse,subprocess,time,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt,seconds):
 out.mkdir(exist_ok=True,parents=True)
 targets=['tests/fsi/fsi04_real_headcalc_stubs.f90','src/adapter/mod_reference_richards_legacy_binding.f90','src/legacy/b1_10_port/headcalc.f90','tests/b2-native/state_coupled_driver.f90']
 closure=subprocess.check_output(['python','-B',str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',*targets],cwd=ROOT,text=True).splitlines()
 exe=out/'state_coupled.exe'
 cmd=['gfortran','-'+opt,'-ffree-line-length-none','-fopenmp','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(ROOT/p) for p in closure],'-o',str(exe)]
 t=time.perf_counter();a=subprocess.run(cmd,cwd=out,capture_output=True,text=True)
 if a.returncode:raise RuntimeError(a.stderr)
 compile_s=time.perf_counter()-t
 import uuid
 trial=out/str(uuid.uuid4());trial.mkdir()
 t=time.perf_counter();stdout=''
 for mode in ['continuous','cold']:
  a=subprocess.run([str(exe),str(trial),mode],cwd=out,capture_output=True,text=True)
  stdout+=a.stdout
  if a.returncode:raise RuntimeError(a.stdout+a.stderr)
 assert (trial/'continuous.b2state').read_bytes()==(trial/'cold.b2state').read_bytes(),'cold continuation differs'
 receipt=dict(status='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,seconds=seconds,compile_s=compile_s,native_s=time.perf_counter()-t,stdout=stdout,closure=closure,source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in closure})
 (out/'state_coupled_receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--seconds',type=float,default=60);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt,a.seconds)
