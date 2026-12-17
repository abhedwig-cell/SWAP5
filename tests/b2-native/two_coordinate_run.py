"""Pure numerical proposal contract; no native physical acceptance claim."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt):
 out.mkdir(parents=True,exist_ok=True)
 names=['src/adapter/mod_b2_two_coordinate_step.f90','tests/b2-native/two_coordinate_driver.f90']
 frozen=out/'sources';hashes={}
 for name in names:
  raw=(ROOT/name).read_bytes();p=frozen/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
  hashes[name]=hashlib.sha256(raw).hexdigest()
 exe=out/'two_coordinate.exe';command=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off',
  '-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(frozen/name) for name in names],'-o',str(exe)]
 report={'qualification':'NUMERICAL_PROPOSAL_CONTRACT_ONLY_NOT_MODEL_OR_ACTUAL_MAY_QUALIFICATION','opt':opt,
  'command':command,'source_sha256':hashes,'status':'BUILDING'}
 def save():(out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
 save();start=time.perf_counter();b=subprocess.run(command,cwd=out,capture_output=True,text=True)
 report.update(compile_s=time.perf_counter()-start,compile_returncode=b.returncode,compile_stderr=b.stderr);save()
 if b.returncode:raise RuntimeError(b.stderr)
 report['executable_sha256']=hashlib.sha256(exe.read_bytes()).hexdigest()
 start=time.perf_counter();r=subprocess.run([str(exe)],cwd=out,capture_output=True,text=True)
 report.update(native_s=time.perf_counter()-start,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,
  status='PASS' if r.returncode==0 and 'B2_TWO_COORDINATE_NUMERICAL_STEP=PASS' in r.stdout else 'FAIL')
 save();print(json.dumps(report,indent=2))
 if report['status']!='PASS':raise RuntimeError(r.stdout+r.stderr)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
