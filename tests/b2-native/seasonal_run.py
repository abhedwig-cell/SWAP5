"""Actual native seasonal closure, incremental objects, immutable run receipts."""
import argparse,hashlib,importlib.util,json,subprocess,time,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(out,opt,seconds,bare=False,entrypoint='app/b2_native/seasonal_probe.f90',native_args=None,timeout=120):
 out.mkdir(parents=True,exist_ok=True)
 spec=importlib.util.spec_from_file_location('native_build',ROOT/'app/b2_native/build.py')
 b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
 paths,imports=b.sources(entrypoint)
 hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}
 compiler=shutil.which('gfortran');exe=out/(Path(entrypoint).stem+'.exe')
 flags=['-'+opt,'-g','-ffree-line-length-none','-ffp-contract=off','-fopenmp','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(out),'-J'+str(out)]
 cachefile=out/'seasonal_build_cache.json';old={}
 if cachefile.exists():old=json.loads(cachefile.read_text())
 dirty=set(hashes) if old.get('flags')!=flags else {p for p,h in hashes.items() if old.get('hashes',{}).get(p)!=h}
 for p in paths:
  if not (out/(p.stem+'.o')).exists():dirty.add(str(p.relative_to(ROOT)))
 while True:
  before=len(dirty)
  for key,requires in imports.items():
   if set(requires)&dirty:dirty.add(key)
  if before==len(dirty):break
 selected=[p for p in paths if str(p.relative_to(ROOT)) in dirty]
 started=time.perf_counter()
 commands=[]
 if selected:
  command=[compiler,*flags,'-c',*map(str,selected)];commands.append(command)
  a=subprocess.run(command,cwd=out,capture_output=True,text=True,timeout=180)
  if a.returncode:raise RuntimeError(a.stderr)
 command=[compiler,'-fopenmp',*[str(out/(p.stem+'.o')) for p in paths],'-o',str(exe)];commands.append(command)
 a=subprocess.run(command,cwd=out,capture_output=True,text=True,timeout=30)
 if a.returncode:raise RuntimeError(a.stderr)
 changed=[p for p,h in hashes.items() if sha(ROOT/p)!=h]
 if changed:
  (out/('seasonal_rejected_build_'+str(time.time_ns())+'.json')).write_text(json.dumps(dict(reason='Source changed during native build',changed=changed,source_sha256=hashes),indent=2))
  raise RuntimeError('Source changed during native build; retry: '+str(changed))
 cachefile.write_text(json.dumps(dict(flags=flags,hashes=hashes),indent=2))
 compile_s=time.perf_counter()-started;started=time.perf_counter()
 argv=[str(exe),*(native_args if native_args is not None else [str(seconds),*(['bare'] if bare else [])])]
 a=subprocess.run(argv,cwd=out,capture_output=True,text=True,timeout=timeout)
 receipt=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,seconds=seconds,bare=bare,entrypoint=entrypoint,argv=argv,runner_sha256=sha(__file__),compile_s=compile_s,native_s=time.perf_counter()-started,
  source_sha256=hashes,exe_sha256=sha(exe),commands=commands,returncode=a.returncode,stdout=a.stdout,stderr=a.stderr)
 name='seasonal_receipt_'+str(time.time_ns())+'.json';(out/name).write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
 if a.returncode:raise RuntimeError(a.stdout+a.stderr)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--seconds',type=float,default=60)
 p.add_argument('--bare',action='store_true');p.add_argument('--entrypoint',default='app/b2_native/seasonal_probe.f90');p.add_argument('--native-args',nargs=argparse.REMAINDER)
 p.add_argument('--timeout',type=float,default=120)
 a=p.parse_args();run(a.output.resolve(),a.opt,a.seconds,a.bare,a.entrypoint,a.native_args,a.timeout)
