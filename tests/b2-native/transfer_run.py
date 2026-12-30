"""Real native HF/BH transfer + shared-surface/roots/bare tests and old control."""
import argparse,hashlib,importlib.util,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

DRIVERS=['transfer_driver','transfer_phase_driver','surface_driver','caloric_surface_driver']

def run(out,opt,drivers=None):
 out.mkdir(parents=True,exist_ok=True)
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
 reports=[]
 for name in drivers or DRIVERS:
  source='tests/b2-native/'+name+'.f90'
  paths,direct=deps.strict_closure(ROOT,[source])
  exe=out/(name+'.exe')
  command=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all',
   '-ffpe-trap=invalid,zero,overflow',*map(str,paths),'-o',str(exe)]
  hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
  report=dict(driver=name,command=command,source_sha256=hashes,status='BUILDING')
  def persist():(out/(name+'_receipt.json')).write_text(json.dumps(report,indent=2)+'\n')
  persist()
  start=time.perf_counter();build=subprocess.run(command,cwd=out,capture_output=True,text=True)
  report.update(compile_s=time.perf_counter()-start,compile_returncode=build.returncode,compile_stderr=build.stderr)
  report['status']='COMPILE_FAILED' if build.returncode else 'BUILT';persist()
  if build.returncode:raise RuntimeError(build.stderr)
  start=time.perf_counter();result=subprocess.run([str(exe)],cwd=out,capture_output=True,text=True)
  report.update(stdout=result.stdout,stderr=result.stderr,native_s=time.perf_counter()-start,returncode=result.returncode)
  report['status']='NATIVE_FAILED' if result.returncode else 'PASS';persist()
  if result.returncode:raise RuntimeError(result.stdout+result.stderr)
  if hashes!={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}:
   report['status']='SOURCE_CHANGED_DURING_TEST';persist();raise RuntimeError('Source changed during test')
  assert '=PASS' in result.stdout
  reports.append(report)
 receipt=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,reports=reports)
 (out/'transfer_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps(receipt,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 p.add_argument('--driver',choices=DRIVERS,action='append')
 a=p.parse_args();run(a.output.resolve(),a.opt,a.driver)
