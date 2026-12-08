"""Coherent production Fortran module closure for file-project applications."""
import hashlib,json,os,re,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MODULE=re.compile(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)',re.I|re.M)
USE=re.compile(r'^\s*use\b\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?([a-z]\w*)',re.I|re.M)
INTRINSICS={'iso_fortran_env','iso_c_binding','ieee_arithmetic','ieee_exceptions','ieee_features','omp_lib'}
H=lambda b:hashlib.sha256(b).hexdigest()
def closure(target):
 paths=sorted(set((ROOT/'src').rglob('*.f90'))|set((ROOT/'src').rglob('*.F90')));paths+=[ROOT/'app/solute_column/link_context.f90',ROOT/target];providers={};imports={}
 for p in paths:
  b=p.read_text();imports[p]=set(x.lower()for x in USE.findall(b))-INTRINSICS
  for name in MODULE.findall(b):
   name=name.lower()
   if name in providers and providers[name]!=p:raise ValueError('Duplicate Fortran module '+name)
   providers[name]=p
 result=[];seen=set();active=set()
 def visit(p):
  if p in seen:return
  if p in active:raise ValueError('Fortran module cycle '+str(p))
  if re.search(r'^\s*(?:#|include\b|submodule\b)',p.read_text(),re.I|re.M):raise ValueError('Explicit include/preprocessor authority required '+str(p))
  active.add(p)
  for name in sorted(imports[p]):
   if name not in providers:raise ValueError('Unresolved module '+name+' in '+str(p))
   if providers[name]!=p:visit(providers[name])
  active.remove(p);seen.add(p);result.append(p)
 visit(ROOT/target)
 # HeadCalc is an explicit external procedure, not a module USE dependency.
 external=ROOT/'src/legacy/b1_10_port/headcalc.f90'
 if external not in result:result.insert(-1,external)
 return result,imports
def build(directory,opt='O2',reuse=None):
 out=Path(directory).resolve()
 if ROOT==out or ROOT in out.parents:raise ValueError('Build intermediates require an external work directory')
 out.mkdir(parents=True,exist_ok=False)
 fc=Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1','GIT_NO_LAZY_FETCH':'1'}
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-I'+str(out),'-J'+str(out)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 r=dict(status='BUILDING',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,env=env).decode().strip(),compiler_sha256=H(fc.read_bytes()),optimization=opt,flags=flags.copy(),compile=[],build_complete=False)
 def persist():(out/'BUILD.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(argv,limit):
  start=time.monotonic()
  try:
   q=subprocess.run(list(map(str,argv)),cwd=out,env=env,capture_output=True,timeout=limit);c=dict(argv=list(map(str,argv)),returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=limit,censored=False)
  except subprocess.TimeoutExpired as e:c=dict(argv=list(map(str,argv)),returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=limit,censored=True)
  return c
 old={};roots=[]
 if reuse:
  prior=json.loads(Path(reuse).read_text());plain=lambda f:[x for x in f if not x.startswith(('-I','-J'))]
  if prior['compiler_sha256']!=r['compiler_sha256']or prior['optimization']!=opt or plain(prior['flags'])!=plain(flags):raise ValueError('Reuse compiler/options mismatch')
  old={x['source']:x for x in prior['compile']};roots=list(dict.fromkeys(Path(x['object']).parent for x in reversed(prior['compile'])if 'object_sha256'in x));flags+=['-I'+str(p)for p in roots]
  r['reused_module_images']={str(p):H(p.read_bytes())for folder in roots for p in folder.glob('*.mod')}
 sources,imports=closure('app/hybrid_water/project_window.f90');objects=[];changed=set();persist()
 for i,p in enumerate(sources):
  name=p.relative_to(ROOT).as_posix();digest=H(p.read_bytes())
  if name in old and old[name].get('object_sha256')and old[name]['source_sha256']==digest and not imports.get(p,set())&changed:
   row=old[name];obj=Path(row['object'])
   if H(obj.read_bytes())!=row['object_sha256']:raise ValueError('Reused object differs '+name)
   objects.append(obj);r['compile'].append(dict(row,reused_verified=True));persist();continue
  obj=out/(str(i).zfill(3)+'-'+p.stem+'.o');limit=60 if p.stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20
  c=command([fc,*flags,'-c',p,'-o',obj],limit);row=dict(source=name,source_sha256=digest,object=str(obj),command=c);r['compile'].append(row);persist()
  if c['returncode']!=0:r['status']='BUILD_FAILED';persist();raise RuntimeError('Fortran compilation refused: '+name+' '+c['stderr'])
  row['object_sha256']=H(obj.read_bytes());objects.append(obj);changed.update(x.lower()for x in MODULE.findall(p.read_text()))
 exe=out/('project_window.exe'if os.name=='nt'else'project_window');rsp=out/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*objects,'-o',exe]))
 r['link']=command([fc,'@'+str(rsp)],20);persist()
 if r['link']['returncode']!=0:r['status']='LINK_FAILED';persist();raise RuntimeError(r['link']['stderr'])
 r.update(status='BUILD_COMPLETE',build_complete=True,executable=str(exe),executable_sha256=H(exe.read_bytes()));persist();return r
