"""Build native B2 CLI from production modules and explicit legacy link ABI.

No test fixtures, copied solvers or Python physical calculations enter the image.
Caller owns an external registered build directory. BUILD.json records failures.
"""
import argparse,hashlib,importlib.util,json,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def sources(entrypoint='app/b2_native/main.f90'):
 spec=importlib.util.spec_from_file_location('b2_dependencies',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
 abi='app/b2_native/legacy_abi.f90'
 order,direct=dep.strict_closure(ROOT,[abi,'src/adapter/mod_reference_richards_legacy_binding.f90',
  'src/legacy/b1_10_port/headcalc.f90',entrypoint],extra_sources=[abi])
 if any('tests' in p.relative_to(ROOT).parts for p in order):raise ValueError('Test source in native CLI closure')
 return order,direct
def build(directory,opt='O2',entrypoint='app/b2_native/main.f90'):
 out=Path(directory).resolve()
 if out==ROOT or ROOT in out.parents:raise ValueError('Native build output must be outside source checkout')
 out.mkdir(parents=True,exist_ok=True)
 paths,direct=sources(entrypoint)
 compiler=Path(shutil.which('gfortran') or '')
 if not compiler.is_file():raise RuntimeError('gfortran unavailable')
 exe=out/'b2_native.exe'
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fopenmp',
  '-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(out),'-J'+str(out)]
 argv=[str(compiler),*flags,*map(str,paths),'-o',str(exe)]
 receipt=dict(status='BUILDING',qualification='EXPERIMENTAL_NOT_QUALIFIED',entrypoint=entrypoint,
  source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
  compiler_version=subprocess.check_output([str(compiler),'--version'],text=True).splitlines()[0],
  compiler_sha256=sha(compiler),optimization=opt,argv=argv,
  source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in paths},imports=direct)
 def persist():(out/'BUILD.json').write_text(json.dumps(receipt,indent=2)+'\n')
 persist();started=time.perf_counter()
 try:
  result=subprocess.run(argv,cwd=out,capture_output=True,text=True,timeout=180)
  receipt.update(compile_s=time.perf_counter()-started,returncode=result.returncode,stdout=result.stdout,
   stderr=result.stderr,status='BUILT' if result.returncode==0 else 'COMPILE_LINK_FAILED')
 except subprocess.TimeoutExpired as e:
  receipt.update(status='COMPILE_LINK_TIMEOUT',compile_s=time.perf_counter()-started,timeout_seconds=180)
  persist();raise
 if receipt['status']=='BUILT':receipt.update(executable=str(exe),executable_sha256=sha(exe))
 persist()
 if receipt['status']!='BUILT':raise RuntimeError(receipt['stderr'])
 return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],default='O2')
 p.add_argument('--entrypoint',default='app/b2_native/main.f90');a=p.parse_args()
 print(json.dumps(build(a.output,a.opt,a.entrypoint),indent=2))
