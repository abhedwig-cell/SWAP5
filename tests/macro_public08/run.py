"""One public source/bootstrap/reject/retry/native unit; hard20s native routes."""
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_public08 import prepare

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=['O0','O2'],required=True)
 p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--prepared',type=Path,required=True);p.add_argument('--reuse',type=Path)
 a=p.parse_args();build=a.build.resolve();out=a.output.resolve()
 for d in (build,out):assert ROOT not in d.parents and d!=ROOT;d.mkdir(parents=True,exist_ok=False)
 material=prepare(a.prepared/'case',json.loads((a.prepared/'declaration.json').read_text()),out/'input')
 fc=Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe')
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1','GIT_NO_LAZY_FETCH':'1'}
 r=dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),compiler_sha256=sha(fc),optimization=a.opt,compile=[],runs={},complete=False,native_limit_seconds=20,canonical_admitted=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(argv,limit=20):
  start=time.monotonic()
  try:
   q=subprocess.run(list(map(str,argv)),cwd=build,env=env,capture_output=True,timeout=limit)
   c=dict(argv=list(map(str,argv)),seconds=time.monotonic()-start,limit_seconds=limit,returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
  except subprocess.TimeoutExpired as e:
   c=dict(argv=list(map(str,argv)),seconds=time.monotonic()-start,limit_seconds=limit,returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
  return c
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
 dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
 probe='app/hybrid_water/macro_public08.f90'
 sources,direct=dep.strict_closure(ROOT,[probe],['app/solute_column/link_context.f90',probe])
 sources.insert(-1,ROOT/'src/legacy/b1_10_port/headcalc.f90')
 flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-I'+str(build),'-J'+str(build)]
 if a.opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 old={}
 if a.reuse:
  prior=json.loads(a.reuse.read_text());assert prior['compiler_sha256']==sha(fc)and prior['optimization']==a.opt
  # A failed caller compile is not a completed build or model PASS. Individual
  # already compiled immutable components may still be verified and reused.
  assert [x for x in prior['flags']if not x.startswith(('-I','-J'))]==[x for x in flags if not x.startswith(('-I','-J'))]
  old={x['source']:x for x in prior['compile']}
  roots=sorted({Path(row['object']).parent for row in prior['compile']if 'object_sha256'in row})
  flags+=['-I'+str(folder)for folder in roots]
  r['reused_module_images']={str(p):sha(p)for folder in roots for p in folder.glob('*.mod')}
 objects=[];changed=set();r['flags']=flags;persist()
 for i,source in enumerate(sources):
  name=source.relative_to(ROOT).as_posix();obj=build/(str(i).zfill(3)+'-'+source.stem+'.o')
  body=source.read_text();imports={x.lower()for x in dep.USE_RE.findall(body)}
  if name in old and 'object_sha256'in old[name] and sha(source)==old[name]['source_sha256'] and not imports&changed:
   row=old[name];assert sha(row['object'])==row['object_sha256'];objects.append(Path(row['object']))
   r['compile'].append(dict(row,reused_verified=True));persist();continue
  limit=60 if source.stem in ('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20
  c=command([fc,*flags,'-c',source,'-o',obj],limit);row=dict(source=name,source_sha256=sha(source),object=str(obj),command=c)
  r['compile'].append(row);persist();assert c['returncode']==0,c
  row['object_sha256']=sha(obj);objects.append(obj)
  changed.update(x.lower()for x in dep.MODULE_RE.findall(body))
 exe=build/'macro-public08.exe';rsp=build/'link.rsp'
 rsp.write_text('\n'.join('"'+str(v).replace('\\','/')+'"'for v in [*flags,*objects,'-o',exe]))
 r['link']=command([fc,'@'+str(rsp)]);persist();assert r['link']['returncode']==0,r['link']
 r['executable']=str(exe);r['executable_sha256']=sha(exe);persist()
 def run(label,mode,extra=()):
  target=out/(label+'.bin');c=command([exe,mode,out/'input',target,material.material_id,*extra])
  r['runs'][label]=c;persist();assert c['returncode']==0,c
  return target
 whole=run('public','run')
 direct=run('direct','direct');retry=run('retry','reject')
 assert direct.read_bytes()==retry.read_bytes()
 assert (out/'retry.bin-initial.bin').read_bytes()==(out/'retry.bin-rejected.bin').read_bytes()
 hot=run('hot','two');cold=run('cold','cold',[out/'hot.bin-first.bin'])
 assert hot.read_bytes()==cold.read_bytes()
 # Ordinary public Python invocation consumes actual user-style input paths.
 public_out=out/'python-public.bin'
 c=command([sys.executable,'-B',ROOT/'app/hybrid_water/macro_public08.py','--input',a.prepared/'case',
  '--v5-declaration',a.prepared/'declaration.json','--native',exe,'--work',out/'python-input','--output',public_out])
 r['runs']['python-public']=c;persist();assert c['returncode']==0,c
 assert whole.read_bytes()==public_out.read_bytes()
 r.update(complete=True,retry_direct_complete_native_exact=True,rejection_origin_complete_native_exact=True,
  own_hot_cold_complete_native_exact=True,public_python_native_exact=True,
  maximum_native_seconds=max(v['seconds']for v in r['runs'].values()),
  outputs={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in out.glob('*.bin')})
 persist();print(json.dumps(dict(complete=True,optimization=a.opt,units=len(sources),maximum_seconds=r['maximum_native_seconds'])))
if __name__=='__main__':main()
