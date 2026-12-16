"""Frozen actual native seasonal closure and immutable source/run receipts."""
import argparse,hashlib,importlib.util,json,subprocess,time,shutil,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verified_existing_executable(out,exe,image,hashes,archive_sha,compiler_sha):
 if not exe.exists():return None
 actual=sha(exe)
 candidates=[out/('seasonal_image_'+image[:16]+'.json'),*sorted(out.glob('seasonal_receipt_*.json'),reverse=True)]
 for path in candidates:
  if not path.exists():continue
  try:r=json.loads(path.read_text())
  except (ValueError,UnicodeDecodeError):continue
  if (r.get('source_image')==image and r.get('source_sha256')==hashes and
      r.get('source_archive_sha256')==archive_sha and r.get('compiler_sha256')==compiler_sha and
      r.get('exe_sha256')==actual):return path
 raise RuntimeError('Unverified existing executable: preserve it and use a fresh allocated build directory')
def run(out,opt,seconds,bare=False,entrypoint='app/b2_native/seasonal_probe.f90',native_args=None,timeout=120,source_overrides=None,source_closure=None,compile_timeout=180):
 out.mkdir(parents=True,exist_ok=True);runner_sha=sha(__file__)
 spec=importlib.util.spec_from_file_location('native_build',ROOT/'app/b2_native/build.py')
 b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
 paths,imports=b.sources(entrypoint) if source_closure is None else source_closure
 blobs={str(p.relative_to(ROOT)):p.read_bytes() for p in paths}
 overrides={str(Path(k)):v for k,v in (source_overrides or {}).items()}
 if not set(overrides)<=set(blobs) or any(not isinstance(v,bytes) for v in overrides.values()):raise ValueError('Invalid immutable native source override')
 blobs.update(overrides)
 hashes={p:hashlib.sha256(data).hexdigest() for p,data in blobs.items()}
 if any(sha(ROOT/p)!=h for p,h in hashes.items() if p not in overrides):raise RuntimeError('Source changed during snapshot; retry')
 compiler=shutil.which('gfortran');compiler_sha=sha(compiler)
 flags=['-'+opt,'-g','-ffree-line-length-none','-ffp-contract=off','-fopenmp','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(out),'-J'+str(out)]
 image=hashlib.sha256(json.dumps(dict(source=hashes,flags=flags,compiler_sha=compiler_sha),sort_keys=True).encode()).hexdigest()
 frozen=out/('sources_'+image[:16]);frozen.mkdir(exist_ok=True)
 for key,data in blobs.items():
  target=frozen/key;target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():
   if sha(target)!=hashes[key]:raise RuntimeError('Immutable source image differs')
  else:target.write_bytes(data)
 archive=out/('sources_'+image[:16]+'.zip')
 if not archive.exists():
  with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
   for key,data in blobs.items():z.writestr(Path(key).as_posix(),data)
 exe=out/(Path(entrypoint).stem+'_'+image[:16]+'.exe')
 archive_sha=sha(archive)
 reused=verified_existing_executable(out,exe,image,hashes,archive_sha,compiler_sha)
 cachefile=out/'seasonal_build_cache.json';old={}
 if cachefile.exists():old=json.loads(cachefile.read_text())
 dirty=set(hashes) if old.get('flags')!=flags or old.get('compiler_sha')!=compiler_sha else {p for p,h in hashes.items() if old.get('hashes',{}).get(p)!=h}
 for p in paths:
  if not (out/(p.stem+'.o')).exists():dirty.add(str(p.relative_to(ROOT)))
 while True:
  before=len(dirty)
  for key,requires in imports.items():
   if set(requires)&dirty:dirty.add(key)
  if before==len(dirty):break
 selected=[] if reused else [frozen/p.relative_to(ROOT) for p in paths if str(p.relative_to(ROOT)) in dirty]
 started=time.perf_counter();commands=[]
 if selected:
  command=[compiler,*flags,'-c',*map(str,selected)];commands.append(command)
  a=subprocess.run(command,cwd=out,capture_output=True,text=True,timeout=compile_timeout)
  if a.returncode:
   (out/('BUILD_FAILED_'+image[:16]+'.json')).write_text(json.dumps(dict(image=image,commands=commands,source_sha256=hashes,stdout=a.stdout,stderr=a.stderr),indent=2));raise RuntimeError(a.stderr)
 if not reused:
  command=[compiler,'-fopenmp',*[str(out/(p.stem+'.o')) for p in paths],'-o',str(exe)];commands.append(command)
  a=subprocess.run(command,cwd=out,capture_output=True,text=True,timeout=30)
  if a.returncode:raise RuntimeError(a.stderr)
  cachefile.write_text(json.dumps(dict(flags=flags,hashes=hashes,compiler_sha=compiler_sha),indent=2))
 compile_s=0 if reused else time.perf_counter()-started
 exe_sha=sha(exe);image_receipt=out/('seasonal_image_'+image[:16]+'.json')
 if not image_receipt.exists():
  with image_receipt.open('x') as f:json.dump(dict(status='BUILT',source_image=image,source_sha256=hashes,source_archive_sha256=archive_sha,compiler_sha256=compiler_sha,exe_sha256=exe_sha,flags=flags,commands=commands,inherited_actual_build_receipt=str(reused) if reused else None),f,indent=2)
 started=time.perf_counter();runid=str(time.time_ns())
 argv=[str(exe),*(native_args if native_args is not None else [str(seconds),*(['bare'] if bare else [])])]
 stdout_path=out/('seasonal_'+runid+'.stdout');stderr_path=out/('seasonal_'+runid+'.stderr');timed_out=False
 with stdout_path.open('w') as stdout,stderr_path.open('w') as stderr:
  try:a=subprocess.run(argv,cwd=out,stdout=stdout,stderr=stderr,text=True,timeout=timeout);returncode=a.returncode
  except subprocess.TimeoutExpired:timed_out=True;returncode=124
 if sha(exe)!=exe_sha:raise RuntimeError('Executable changed during the native trial')
 receipt=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,seconds=seconds,bare=bare,entrypoint=entrypoint,argv=argv,
  runner_sha256=runner_sha,compile_s=compile_s,compile_timeout_s=compile_timeout,native_s=time.perf_counter()-started,timed_out=timed_out,timeout_s=timeout,
  source_image=image,source_archive=str(archive),source_archive_sha256=sha(archive),compiler_sha256=compiler_sha,
  source_sha256=hashes,source_override_sha256={k:hashes[k] for k in overrides},exe_sha256=exe_sha,build_reused=bool(reused),build_receipt_reference=str(reused or image_receipt),commands=commands,returncode=returncode,stdout=stdout_path.read_text(),stderr=stderr_path.read_text())
 receipt_path=out/('seasonal_receipt_'+runid+'.json');receipt_path.write_text(json.dumps(receipt,indent=2))
 if native_args and len(native_args)>=3 and Path(native_args[2]).is_dir():
  target=Path(native_args[2])/'NATIVE_RUN.json'
  if target.exists():raise RuntimeError('Refusing to overwrite run receipt')
  target.write_text(json.dumps(receipt,indent=2))
  shutil.copyfile(stdout_path,target.parent/'native_stdout.txt')
  shutil.copyfile(stderr_path,target.parent/'native_stderr.txt')
 print(json.dumps(dict(receipt=str(receipt_path),returncode=returncode,compile_s=compile_s,native_s=receipt['native_s'],source_image=image,
  stdout_tail=receipt['stdout'][-1500:],stderr_tail=receipt['stderr'][-500:]),indent=2))
 return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--seconds',type=float,default=60)
 p.add_argument('--bare',action='store_true');p.add_argument('--entrypoint',default='app/b2_native/seasonal_probe.f90');p.add_argument('--native-args',nargs=argparse.REMAINDER)
 p.add_argument('--timeout',type=float,default=120)
 a=p.parse_args();r=run(a.output.resolve(),a.opt,a.seconds,a.bare,a.entrypoint,a.native_args,a.timeout);raise SystemExit(0 if r['returncode']==0 else 1)
