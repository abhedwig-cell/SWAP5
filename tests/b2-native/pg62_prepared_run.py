"""Frozen-source real PG62 reference/prepared parity and stale-request contract."""
import argparse,hashlib,importlib.util,json,subprocess,time
from pathlib import Path
from native_build_snapshot import snapshot_sources
ROOT=Path(__file__).resolve().parents[2]

def run(out,opt,driver='pg62_prepared_driver'):
 out.mkdir(parents=True,exist_ok=True)
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
 closure,_=deps.strict_closure(ROOT,['tests/b2-native/'+driver+'.f90'])
 names=[p.relative_to(ROOT).as_posix() for p in closure]
 expected={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names}
 identity=hashlib.sha256(json.dumps(expected,sort_keys=True).encode()).hexdigest()
 # Short content-addressed paths keep the native Windows toolchain below its
 # path limit even for the full oxygen/surface dependency closure.
 image=out/'i'/identity[:16];image.mkdir(parents=True,exist_ok=True)
 manifest=image/'s_source_manifest.json'
 if manifest.exists():assert json.loads(manifest.read_text())==expected,'Source-image prefix collision'
 files,hashes=snapshot_sources(ROOT,image,names,'s')
 assert hashes==expected,'Source changed while freezing compile closure'
 exe=image/'pg62_prepared.exe'
 command=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all',
  '-ffpe-trap=invalid,zero,overflow',*files,'-o',str(exe)]
 report=dict(qualification='EXPERIMENTAL_NOT_SEASONAL_QUALIFICATION',opt=opt,driver=driver,command=command,
  source_sha256=hashes,source_image_sha256=identity,status='BUILDING')
 def persist():
  raw=json.dumps(report,indent=2)+'\n'
  (image/'receipt.json').write_text(raw);(out/'receipt.json').write_text(raw)
 persist();start=time.perf_counter();build=subprocess.run(command,cwd=image,capture_output=True,text=True)
 report.update(compile_s=time.perf_counter()-start,compile_returncode=build.returncode,compile_stderr=build.stderr)
 if build.returncode:report['status']='COMPILE_FAILED';persist();raise RuntimeError(build.stderr)
 start=time.perf_counter();result=subprocess.run([str(exe)],cwd=image,capture_output=True,text=True)
 report.update(native_s=time.perf_counter()-start,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr,
  binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest())
 report['status']='PASS' if result.returncode==0 and '=PASS' in result.stdout else 'NATIVE_FAILED'
 persist();print(json.dumps(report,indent=2))
 if report['status']!='PASS':raise RuntimeError(result.stdout+result.stderr)
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
