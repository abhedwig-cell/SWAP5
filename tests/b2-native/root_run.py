"""Compile/run real native provider at O0/O2; output must be registered build path."""
import argparse, hashlib, json, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCES=['src/solver/mod_soil_water_solver_contract.f90',
         'src/solver/mod_process_hydraulic_view.f90',
         'src/process/mod_root_water_uptake_process.f90',
         'src/solver/mod_b2_trial_root_sink_provider.f90',
         'tests/b2-native/root_contract.f90']
def run(out,opt):
    out.mkdir(parents=True,exist_ok=True)
    exe=out/'root_contract.exe'
    command=['gfortran','-std=f2008','-ffree-line-length-none','-fcheck=all',
             '-ffpe-trap=invalid,zero,overflow','-'+opt,*[str(ROOT/p) for p in SOURCES],'-o',str(exe)]
    t=time.perf_counter();subprocess.run(command,cwd=out,check=True,capture_output=True,text=True)
    compile_s=time.perf_counter()-t
    t=time.perf_counter();result=subprocess.run([str(exe)],cwd=out,check=True,capture_output=True,text=True)
    native_s=time.perf_counter()-t
    assert 'B2_ROOT_TRIAL_PROVIDER_CONTRACT=PASS' in result.stdout
    receipt=dict(status='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,compile_s=compile_s,native_s=native_s,
                 command=command,stdout=result.stdout,source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in SOURCES})
    (out/'root_receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps(receipt,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
    a=p.parse_args();run(a.output.resolve(),a.opt)
