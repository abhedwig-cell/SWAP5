"""One coherent module directory, measured compilation and unchanged budgets."""
from source_identity import source_commit
import hashlib,json,os,shutil,subprocess,time
from pathlib import Path
from fortran_build import closure,MODULE
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()

def verify_receipt14(build):
 """Verify complete compiler/interface provenance without runtime object dependencies."""
 if not build.get('coherent_module_cache14')or not build['build_complete']:raise ValueError('Complete coherent biology compiler receipt required')
 sources,imports=closure('app/hybrid_water/macro_biology14.f90');names=[p.relative_to(ROOT).as_posix()for p in sources]
 if [r['source']for r in build['compile']]!=names:raise ValueError('Incomplete coherent compiler closure')
 expected={m.lower():p.relative_to(ROOT).as_posix()for p in sources for m in MODULE.findall(p.read_text())}
 providers=build['module_providers14'];rows={r['source']:r for r in build['compile']}
 if set(providers)!=set(expected):raise ValueError('Incomplete coherent module provider set')
 for name,source in expected.items():
  proof=providers[name];row=rows[source]
  if proof['source']!=source or proof['source_sha256']!=row['source_sha256']or proof['object_sha256']!=row['object_sha256']:raise ValueError('Wrong source/object module provider')
 for path in sources:
  source=path.relative_to(ROOT).as_posix();row=rows[source];required={m for m in imports[path]&set(expected)if expected[m]!=source};inputs=row['module_inputs14']
  if set(inputs)!=required or any(inputs[m]['sha256']!=providers[m]['sha256']for m in required):raise ValueError('Compiler consumed a different module interface')
  directory=Path(row['object']).parent;search=[f for f in row['command']['argv']if f.startswith('-I')]
  if search!=['-I'+str(directory)]or '-J'+str(directory)not in row['command']['argv']:raise ValueError('Compiler module search was not coherent')
 return True

def build(output,opt,reuse=None):
 output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False)
 fc=Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe')
 plain=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off']
 if opt=='O0':plain+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 flags=plain+['-I'+str(output),'-J'+str(output)]
 sources,imports=closure('app/hybrid_water/macro_biology14.f90')
 definitions={p:{m.lower()for m in MODULE.findall(p.read_text())}for p in sources}
 local_modules=set().union(*definitions.values());old={};prior=None;providers={};images={};staged={}
 if reuse:
  prior=json.loads(Path(reuse).read_bytes())
  if not prior.get('coherent_module_cache14'):raise ValueError('Legacy module-search cache is not admitted for reuse; build once without --reuse-record')
  assert prior['build_complete']and prior['compiler_sha256']==H(fc.read_bytes())and prior['optimization']==opt
  assert[f for f in prior['flags']if not f.startswith(('-I','-J'))]==plain
  old={r['source']:r for r in prior['compile']}
  for module,proof in prior['module_providers14'].items():
   source=ROOT/proof['source'];row=old[proof['source']]
   assert proof['source_sha256']==row['source_sha256']and proof['object_sha256']==row['object_sha256']
   path=Path(proof['path']);assert H(path.read_bytes())==proof['sha256']
   if module in local_modules and H(source.read_bytes())==proof['source_sha256']:
    target=output/(module+'.mod');shutil.copyfile(path,target);assert H(target.read_bytes())==proof['sha256']
    providers[module]=dict(proof,path=str(target));images[str(path)]=proof['sha256'];staged[module]=dict(proof,staged_path=str(target))
 r=dict(source_head=source_commit(ROOT),compiler=str(fc),compiler_sha256=H(fc.read_bytes()),optimization=opt,
        flags=flags,compile=[],build_complete=False,coherent_module_cache14=True,
        module_providers14=providers,module_images14=images,reused_module_images={},staged_module_provenance14=staged)
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1','GIT_NO_LAZY_FETCH':'1'}
 def persist():(output/'BUILD.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(argv,limit):
  start=time.monotonic()
  try:
   q=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=limit)
   c=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
  except subprocess.TimeoutExpired as e:c=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
  c.update(argv=list(map(str,argv)),seconds=time.monotonic()-start,limit_seconds=limit);return c
 changed=set();objects=[];persist()
 for i,path in enumerate(sources):
  name=path.relative_to(ROOT).as_posix();digest=H(path.read_bytes());required=(imports[path]&local_modules)-definitions[path]
  assert required<=set(providers),('Missing coherent dependency module',name,required-set(providers))
  consumed={m:dict(path=providers[m]['path'],sha256=providers[m]['sha256'])for m in sorted(required)}
  for proof in consumed.values():assert H(Path(proof['path']).read_bytes())==proof['sha256']
  eligible=name in old and old[name]['source_sha256']==digest and not imports[path]&changed
  if eligible:
   previous=old[name].get('module_inputs14',{})
   eligible=set(previous)==set(consumed)and all(previous[m]['sha256']==consumed[m]['sha256']for m in consumed)
  if eligible:
   row=dict(old[name]);obj=Path(row['object']);assert H(obj.read_bytes())==row['object_sha256'];row['reused_verified']=True
   for proof in row['module_inputs14'].values():
    assert H(Path(proof['path']).read_bytes())==proof['sha256'];images[proof['path']]=proof['sha256'];r['reused_module_images'][proof['path']]=proof['sha256']
  else:
   obj=output/(str(i).zfill(3)+'-'+path.stem+'.o')
   limit=60 if path.stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20
   c=command([fc,*flags,'-c',path,'-o',obj],limit)
   row=dict(source=name,source_sha256=digest,object=str(obj),command=c,module_inputs14=consumed)
   r['compile'].append(row);persist()
   if c['returncode']!=0 or c['censored']or c['seconds']>limit:raise RuntimeError('Compilation refused '+name+' '+c['stderr'])
   row['object_sha256']=H(obj.read_bytes());changed.update(definitions[path]);r['compile'].pop()
  for module in definitions[path]:
   module_path=output/(module+'.mod');assert module_path.is_file(),('Missing emitted or staged module',module)
   proof=dict(source=name,source_sha256=digest,object_sha256=row['object_sha256'],path=str(module_path),sha256=H(module_path.read_bytes()))
   providers[module]=proof;images[str(module_path)]=proof['sha256']
  objects.append(obj);r['compile'].append(row);persist()
 exe=output/('macro_biology14.exe'if os.name=='nt'else'macro_biology14');rsp=output/'link.rsp'
 rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*objects,'-o',exe]))
 r['link']=command([fc,'@'+str(rsp)],20);persist()
 if r['link']['returncode']!=0 or r['link']['censored']or r['link']['seconds']>20:raise RuntimeError('Link refused '+r['link']['stderr'])
 r.update(executable=str(exe),executable_sha256=H(exe.read_bytes()),build_complete=True);persist();return r
