"""Controlled native Pond-owner transactions, not actual HeadCalc admission."""
import argparse,hashlib,json,os,struct,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(o0,o2,proof):
 if proof.exists():raise ValueError('new protected proof root required')
 proof.mkdir();names=['src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90',
  'src/process/mod_b2_surface_phase_pool.f90','src/process/mod_b2_canopy_capacity_release.f90',
  'app/operational_b2/mod_operational_b2_ground_pond.f90',
  'app/operational_b2/tests/ground_pond_driver.f90']
 frozen={n:(ROOT/n).read_bytes() for n in names}
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'CONTROLLED_NATIVE_PW31_OWNER_NOT_HEADCALC_OR_FIELD_GO','source_sha256':{n:hashlib.sha256(v).hexdigest() for n,v in frozen.items()},'runs':{}}
 for opt,allocated in [('O0',o0),('O2',o2)]:
  build=allocated/proof.name;build.mkdir();src=build/'source';src.mkdir()
  for n,b in frozen.items():(src/Path(n).name).write_bytes(b)
  exe=build/'ground_pond.exe';cmd=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(src/Path(n).name) for n in names],'-o',str(exe)]
  start=time.perf_counter();cp=subprocess.run(cmd,cwd=build,env=env,capture_output=True,timeout=120)
  (build/'compile.txt').write_bytes(cp.stdout+cp.stderr)
  if cp.returncode:raise RuntimeError(cp.stderr[-4500:])
  target=proof/opt;target.mkdir();cp=subprocess.run([str(exe)],cwd=target,env=env,capture_output=True,timeout=30)
  (target/'stdout.txt').write_bytes(cp.stdout);(target/'stderr.txt').write_bytes(cp.stderr)
  if cp.returncode:raise RuntimeError((str(target),cp.returncode,cp.stdout[-3000:],cp.stderr[-2000:]))
  report['runs'][opt]={'command':cmd,'exe_sha256':sha(exe),'words_sha256':sha(target/'words.dat'),'bytes':(target/'words.dat').stat().st_size,'compile_and_run_seconds':time.perf_counter()-start,'stdout':cp.stdout.decode()}
 a=(proof/'O0/words.dat').read_bytes();b=(proof/'O2/words.dat').read_bytes()
 if len(a)!=len(b):raise RuntimeError('O0/O2 payload sizes differ')
 x=struct.unpack('<'+'d'*(len(a)//8),a);y=struct.unpack('<'+'d'*(len(b)//8),b)
 if any(i!=j for i,j in zip(x,y)):raise RuntimeError('O0/O2 nonzero native words differ')
 diffs=[i for i in range(len(a)) if a[i]!=b[i]]
 if any(i%8!=7 or a[i-7:i+1] not in (bytes(8),bytes(7)+b'\x80') or b[i-7:i+1] not in (bytes(8),bytes(7)+b'\x80') for i in diffs):
  raise RuntimeError('O0/O2 differences are not signed zero')
 report['O0_O2_native_words_byteexact']=not diffs
 report['O0_O2_nonzero_words_exact']=True;report['O0_O2_native_signed_zero_byte_differences']=len(diffs)
 (proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('allocated_O0','allocated_O2','new_protected_proof'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(run(a.allocated_O0,a.allocated_O2,a.new_protected_proof),indent=2))
