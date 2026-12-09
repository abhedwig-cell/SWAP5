"""Coherent measured production closure; unchanged native and compile budgets."""
import hashlib,json,os,shutil,subprocess,time
from pathlib import Path
from fortran_build import closure,MODULE
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()


def build(output,opt,reuse=None):
 output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False);fc=Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');plain=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off']
 if opt=='O0':plain+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 flags=plain+['-I'+str(output),'-J'+str(output)];sources,imports=closure('app/hybrid_water/macro_project08.f90');old={};roots=[]
 if reuse:
  prior=json.loads(Path(reuse).read_text());assert prior['build_complete']and prior['compiler_sha256']==H(fc.read_bytes())and prior['optimization']==opt
  assert [f for f in prior['flags']if not f.startswith(('-I','-J'))]==plain
  old={r['source']:r for r in prior['compile']};roots=list(dict.fromkeys(Path(r['object']).parent for r in reversed(prior['compile'])));flags+=['-I'+str(p)for p in roots]
 r=dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),compiler=str(fc),compiler_sha256=H(fc.read_bytes()),optimization=opt,flags=flags,compile=[],build_complete=False,reused_module_images={str(p):H(p.read_bytes())for folder in roots for p in folder.glob('*.mod')})
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1','GIT_NO_LAZY_FETCH':'1'}
 def persist():(output/'BUILD.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(argv,limit):
  start=time.monotonic()
  try:
   q=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=limit);c=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
  except subprocess.TimeoutExpired as e:c=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
  c.update(argv=list(map(str,argv)),seconds=time.monotonic()-start,limit_seconds=limit);return c
 changed=set();objects=[];persist()
 for i,path in enumerate(sources):
  name=path.relative_to(ROOT).as_posix();digest=H(path.read_bytes())
  if name in old and old[name]['source_sha256']==digest and not imports[path]&changed:
   row=dict(old[name]);obj=Path(row['object']);assert H(obj.read_bytes())==row['object_sha256'];row['reused_verified']=True
  else:
   obj=output/(str(i).zfill(3)+'-'+path.stem+'.o');limit=60 if path.stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20;c=command([fc,*flags,'-c',path,'-o',obj],limit);row=dict(source=name,source_sha256=digest,object=str(obj),command=c);r['compile'].append(row);persist()
   if c['returncode']!=0 or c['censored']or c['seconds']>limit:raise RuntimeError('Compilation refused '+name+' '+c['stderr'])
   row['object_sha256']=H(obj.read_bytes());changed.update(x.lower()for x in MODULE.findall(path.read_text()));r['compile'].pop()
  objects.append(obj);r['compile'].append(row);persist()
 exe=output/('macro_project08.exe'if os.name=='nt'else'macro_project08');rsp=output/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*objects,'-o',exe]));r['link']=command([fc,'@'+str(rsp)],20);persist()
 if r['link']['returncode']!=0 or r['link']['censored']or r['link']['seconds']>20:raise RuntimeError('Link refused '+r['link']['stderr'])
 r.update(executable=str(exe),executable_sha256=H(exe.read_bytes()),build_complete=True);persist();return r
