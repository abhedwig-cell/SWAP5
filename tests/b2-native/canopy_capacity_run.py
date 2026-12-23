"""Executable native PW31/E13 capacity-event contract; no regional qualification."""
import argparse,hashlib,importlib.util,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt):
 out.mkdir(parents=True,exist_ok=True)
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
 paths,_=deps.strict_closure(ROOT,['tests/b2-native/canopy_capacity_driver.f90'])
 hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
 frozen=out/'sources'
 for p in paths:
  q=frozen/p.relative_to(ROOT);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
 exe=out/'canopy_capacity.exe'
 command=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all',
  '-ffpe-trap=invalid,zero,overflow',*[str(frozen/p.relative_to(ROOT)) for p in paths],'-o',str(exe)]
 report={'qualification':'EXPERIMENTAL_COMPONENT_CONTRACT_NOT_REGIONAL_QUALIFICATION','opt':opt,
  'source_sha256':hashes,'command':command,'status':'BUILDING'}
 def save():(out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
 save();start=time.perf_counter();b=subprocess.run(command,cwd=out,capture_output=True,text=True)
 report.update(compile_s=time.perf_counter()-start,compile_returncode=b.returncode,compile_stderr=b.stderr);save()
 if b.returncode:raise RuntimeError(b.stderr)
 report['executable_sha256']=hashlib.sha256(exe.read_bytes()).hexdigest()
 start=time.perf_counter();r=subprocess.run([str(exe)],cwd=out,capture_output=True,text=True)
 report.update(native_s=time.perf_counter()-start,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,
  status='PASS' if r.returncode==0 and 'CANOPY_CAPACITY_RELEASE=PASS' in r.stdout else 'FAIL')
 save();print(json.dumps(report,indent=2))
 if report['status']!='PASS':raise RuntimeError(r.stdout+r.stderr)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
