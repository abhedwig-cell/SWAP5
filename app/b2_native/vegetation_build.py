"""Freeze production-only source bytes before building the vegetation column."""
import argparse,hashlib,importlib.util,json,re,shutil,subprocess,time,zipfile,os,sys
from pathlib import Path
# Child Python selectors must inherit the same external-storage hygiene.
os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
def preserve_prior_image(out):
 """Keep exact prior runtime bytes BEFORE any frozen source/executable overwrite.
 This local safeguard is not central scientific custody; archive references must
 still be accepted before storage-policy release of the containing resource.
 """
 receipt_path=out/'BUILD_VEGETATION.json'
 if not receipt_path.exists():
  if (out/'vegetation_app_sources').exists() or (out/'vegetation_column.exe').exists():
   raise ValueError('Unknown prior image; preserve as-is and use a fresh allocated build resource')
  return
 old=json.loads(receipt_path.read_text())
 if old.get('status')!='BUILT':
  raise ValueError('Incomplete prior image; preserve as-is and use a fresh allocated build resource')
 exe=out/'vegetation_column.exe'
 if hashlib.sha256(exe.read_bytes()).hexdigest()!=old['executable_sha256']:
  raise ValueError('Prior runtime changed; refuse to overwrite incomplete custody')
 files={'BUILD_VEGETATION.json':receipt_path,'vegetation_column.exe':exe}
 for key,digest in old['source_sha256'].items():
  source=out/'vegetation_app_sources'/key
  if hashlib.sha256(source.read_bytes()).hexdigest()!=digest:
   raise ValueError('Prior compiled source changed; refuse overwrite: '+key)
  files['vegetation_app_sources/'+key.replace('\\','/')]=source
 folder=out/'prior_images';folder.mkdir(exist_ok=True)
 archive=folder/(old['executable_sha256']+'-'+hashlib.sha256(receipt_path.read_bytes()).hexdigest()[:16]+'.zip')
 members={name:hashlib.sha256(path.read_bytes()).hexdigest() for name,path in files.items()}
 if not archive.exists():
  temporary=archive.with_suffix('.partial')
  with zipfile.ZipFile(temporary,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
   for name,path in files.items():z.write(path,name)
  temporary.replace(archive)
 with zipfile.ZipFile(archive) as z:
  for name,digest in members.items():
   if hashlib.sha256(z.read(name)).hexdigest()!=digest:raise ValueError('Prior image readback failed: '+name)
 archive.with_suffix('.json').write_text(json.dumps(dict(scope='Original prior runtime preserved before rebuild; retain until central custody',archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),all_members_readback_verified=True,members=members),indent=2)+'\n')

def build(out,opt,source_build=None,overrides=None):
 overrides=overrides or {}
 out=out.resolve()
 if out==ROOT or ROOT in out.parents:raise ValueError('Use allocated external build resource')
 if source_build and source_build.resolve()==out:raise ValueError('Frozen source donor must differ from output')
 out.mkdir(exist_ok=True,parents=True)
 preserve_prior_image(out)
 spec=importlib.util.spec_from_file_location('b2_build',ROOT/'app/b2_native/build.py')
 base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
 prior=None
 if source_build:
  source_build=source_build.resolve()
  if source_build==out:raise ValueError('Frozen source donor must differ from output')
  prior=json.loads((source_build/'BUILD_VEGETATION.json').read_text())
  paths=[source_build/'vegetation_app_sources'/key for key in prior['source_sha256']];imports=prior['imports']
 else:paths,imports=base.sources('app/b2_native/vegetation_column.f90')
 hashes={};frozen=[]
 for path in paths:
  key=path.relative_to(source_build/'vegetation_app_sources' if source_build else ROOT).as_posix();raw=path.read_bytes()
  if prior and hashlib.sha256(raw).hexdigest()!=prior['source_sha256'][key]:raise ValueError('Frozen source donor byte mismatch: '+key)
  if prior and key=='src/adapter/mod_b2_vegetation_image_identity.f90':raw=raw.replace(prior['image_identity'].encode(),b'0'*64)
  if key in overrides:
   changed=overrides[key].read_bytes()
   uses=lambda data:set(re.findall(rb'^\s*use\b[^!\r\n]*',data.lower(),re.MULTILINE))
   if uses(raw)!=uses(changed):raise ValueError('Override changes dependency graph: '+key)
   raw=changed
  target=out/'vegetation_app_sources'/key;target.parent.mkdir(exist_ok=True,parents=True);target.write_bytes(raw)
  hashes[key]=hashlib.sha256(raw).hexdigest();frozen.append(str(target))
 if set(overrides)-set(hashes):raise ValueError('Override key outside frozen closure')
 compiler=shutil.which('gfortran');exe=out/'vegetation_column.exe'
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fopenmp','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(out),'-J'+str(out)]
 compiler_sha=hashlib.sha256(Path(compiler).read_bytes()).hexdigest()
 identity_key='src/adapter/mod_b2_vegetation_image_identity.f90'
 if identity_key in hashes:
  image=hashlib.sha256(json.dumps(dict(source_hashes=hashes,compiler_sha256=compiler_sha,flags=[f for f in flags if f not in ('-O0','-O2') and not f.startswith(('-I','-J'))]),sort_keys=True,separators=(',',':')).encode()).hexdigest()
  target=out/'vegetation_app_sources'/identity_key
  raw=target.read_bytes().replace(b'0'*64,image.encode());target.write_bytes(raw);hashes[identity_key]=hashlib.sha256(raw).hexdigest()
 else:image=None
 cachefile=out/'vegetation_objects.json';cache={}
 if cachefile.exists():cache=json.loads(cachefile.read_text())
 dirty=set(hashes) if cache.get('flags')!=flags or cache.get('compiler_sha256')!=compiler_sha else {k for k,h in hashes.items() if cache.get('hashes',{}).get(k)!=h}
 for key in hashes:
  if not (out/(Path(key).stem+'.o')).exists():dirty.add(key)
 while True:
  old=len(dirty)
  for key,dependencies in imports.items():
   normalized=key.replace('\\','/');dependencies=[x.replace('\\','/') for x in dependencies]
   if set(dependencies)&dirty:dirty.add(normalized)
  if len(dirty)==old:break
 selected=[str(out/'vegetation_app_sources'/key) for key in hashes if key in dirty]
 compile_command=[compiler,*flags,'-c',*selected]
 command=[compiler,'-fopenmp',*[str(out/(Path(key).stem+'.o')) for key in hashes],'-o',str(exe)]
 receipt=dict(status='BUILDING',qualification='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,source_commit=prior['source_commit'] if prior else subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),frozen_source_donor=str(source_build) if source_build else None,source_overrides={k:dict(path=str(v.resolve()),sha256=hashlib.sha256(v.read_bytes()).hexdigest()) for k,v in overrides.items()},source_sha256=hashes,imports=imports,command=command,compile_command=compile_command,compiler_sha256=compiler_sha,image_identity=image,recompiled_sources=len(selected))
 path=out/'BUILD_VEGETATION.json';path.write_text(json.dumps(receipt,indent=2))
 start=time.perf_counter()
 a=subprocess.run(compile_command,cwd=out,capture_output=True,text=True,timeout=360) if selected else subprocess.CompletedProcess(compile_command,0,'','')
 if a.returncode==0:a=subprocess.run(command,cwd=out,capture_output=True,text=True,timeout=60)
 receipt.update(status='BUILT' if a.returncode==0 else 'FAILED',returncode=a.returncode,stdout=a.stdout,stderr=a.stderr,compile_s=time.perf_counter()-start)
 if a.returncode==0:receipt.update(executable_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),executable=str(exe))
 if a.returncode==0:cachefile.write_text(json.dumps(dict(flags=flags,compiler_sha256=compiler_sha,hashes=hashes),indent=2))
 path.write_text(json.dumps(receipt,indent=2))
 if a.returncode==0:preserve_prior_image(out)
 if a.returncode:raise RuntimeError(a.stderr)
 print(json.dumps({k:v for k,v in receipt.items() if k not in ('source_sha256','imports','command','compile_command','stdout','stderr')},indent=2))
 return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--source-build',type=Path);p.add_argument('--override-source',action='append',default=[],metavar='SOURCE_KEY=FILE');a=p.parse_args();overrides={k:Path(v) for k,v in (x.split('=',1) for x in a.override_source)};build(a.output,a.opt,a.source_build,overrides)
