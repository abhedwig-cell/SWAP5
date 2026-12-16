"""Focused actual Reference/PG62 split; exact unchanged compiler-object reuse."""
import argparse,json,os,pathlib,subprocess,time,shutil
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.build_provider import PIN,BASE,R
OBSERVER='src/adapter/mod_reference_water_energy_observer66.f90'
NEW=['src/solver/mod_frozen_liquid_hydraulics75.f90',OBSERVER,'src/process/mod_frozen_water_energy75.f90','tests/nomacro_science75/cold_driver75.f90']

def scope():
 a=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,a).decode().splitlines()
 contract='tests/nomacro_science75/CURRENT_SOURCE_CONTRACT_V1.json';shared={}
 if (R/contract).is_file():shared=json.loads(git('show',a+':'+contract))['shared_inverse_insertions']
 assert all(p.startswith(('tests/nomacro_science75/','integration/nomacro-science75/')) or p in NEW[:3] or p=='.github/workflows/nomacro-science75.yml' or p in shared for p in delta),delta
 for path,insertions in shared.items():
  body=git('show',a+':'+path)
  for insertion in insertions:
   text=insertion.encode();assert body.count(text)==1;body=body.replace(text,b'',1)
  assert body==git('show',BASE+':'+path)
 d=json.loads(git('show',a+':tests/nomacro_science75/OBSERVER_ADDITIVE_DERIVATION_V1.json'))
 body=git('show',a+':'+OBSERVER).decode();assert H(body.encode())==d['new_sha256']
 for row in reversed(d['replacements']):
  assert body.count(row['new'])==1
  body=body.replace(row['new'],row['old'],1)
 assert body.encode()==git('show',BASE+':'+OBSERVER)
 return a

def main(output,opt,preflight,native=False):
 actual=scope()
 if native:
  from tests.nomacro_science74.native_cache74 import OriginalNative73Cache
  ar=OriginalNative73Cache(opt);prefix=''
 else:ar=RetainedArchive(PIN);prefix='local-'+opt+'/'
 old=json.loads(ar.read(prefix+'BUILD.json'))
 if native:
  assert old['actual_source']=='2c426c2b282a6750aee53b773cc06614ec5c5d47'
  original_models=old['model_source_sha256'];assert len(original_models)==44
  all_product=list(original_models)[:-1]
 else:original_models=old['production_sources'];all_product=list(original_models)
 assert len(all_product)==43
 import sys
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(NEW[-1]);needed=[p.relative_to(R).as_posix() for p in units]
 assert len(needed)==31 and set(needed)==(set(all_product)&set(needed))|set(NEW)
 product=[p for p in all_product if p in needed]
 assert OBSERVER in product
 current=blobs(actual,product+NEW[:1]+NEW[2:]);source={p:H(b) for p,b in current.items()}
 assert all(source[p]==original_models[p] for p in product if p!=OBSERVER)
 compiler=pathlib.Path(shutil.which('gfortran')).resolve() if native else pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 selected=json.loads(git('show',actual+':tests/nomacro_science75/SELECT_COLD_V1.json'))
 assert selected['actual_new_compiles_per_opt']==4 and selected['actual_reused_objects_per_opt']==27
 if native:
  selection=json.loads(git('show',actual+':tests/nomacro_science75/SELECT_NATIVE75.json'))
  assert selection['stage']=='ACTUAL_NATIVE_COLD_REFERENCE_SELECTED'
  assert source==selection['source_sha256'] and selection['actual_model_processes_per_actor']==10
 if preflight:print(json.dumps(dict(actual_source=actual,status='PREFLIGHT_ONLY',reuse=27,new_compiles=4,model_processes=8,accepted_intervals=12)));return
 assert not output.exists();output.mkdir()
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]+['-J'+str(output),'-I'+str(output)]
 report=dict(status='BUILDING',actual_source=actual,optimization=opt,native_actor=native,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_provider=ar.pin,events=[],reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 save();objects=[]
 for name in ar.manifest['files']:
  if name.startswith(prefix) and pathlib.PurePosixPath(name).name.endswith(('.mod','.smod')):(output/pathlib.PurePosixPath(name).name).write_bytes(ar.read(name))
 for j,p in enumerate(all_product):
  if p==OBSERVER or p not in needed:continue
  b=ar.read(prefix+str(j)+'.o');obj=output/(str(j)+'.o');obj.write_bytes(b);objects.append(obj)
  report['reused_objects'][p]=dict(member=prefix+str(j)+'.o',sha256=H(b))
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,kind,cwd,limit):
  save();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=limit);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(out);(output/(kind+'.stderr')).write_bytes(err)
  event.update(kind=kind,command=list(map(str,argv)),working_directory=str(cwd),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err),actual_source=actual);report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0,event
 for j,p in enumerate(NEW):
  assert (R/p).read_bytes().replace(b'\r\n',b'\n')==current[p]
  obj=output/('new'+str(j)+'.o');run([compiler,*flags,'-c',R/p,'-o',obj],'compile'+str(j),output,60);report['actual_compiles']+=1;objects.append(obj)
 exe=output/'cold75.exe';run([compiler,*flags,*objects,'-o',exe],'link',output,30);report['actual_links']=1;report['executable_sha256']=H(exe.read_bytes())
 for n in [1,2]:
  hot=output/('N'+str(n)+'-hot');hot.mkdir();report['actual_model_processes']+=1
  run([exe,n,'hot','unused'],'N'+str(n)+'_hot',hot,120)
  for step in [1,2,3]:
   cold=output/('N'+str(n)+'-cold'+str(step));cold.mkdir();report['actual_model_processes']+=1
   start=hot/('step'+str(step)+'-before.bin')
   run([exe,n,'cold',start,step],'N'+str(n)+'_cold'+str(step),cold,120)
   for suffix in ['before','accepted']:assert (hot/('step'+str(step)+'-'+suffix+'.bin')).read_bytes()==(cold/('step'+str(step)+'-'+suffix+'.bin')).read_bytes()
  if native:
   probe=output/('N'+str(n)+'-probe');probe.mkdir();report['actual_model_processes']+=1
   run([exe,n,'probe',hot/'step2-before.bin',2],'N'+str(n)+'_probe',probe,120)
   for suffix in ['before','accepted']:assert (hot/('step2-'+suffix+'.bin')).read_bytes()==(probe/('step2-'+suffix+'.bin')).read_bytes()
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=ar.pin,exact_read_members=ar.read_rows),indent=2)+'\n')
 assert actual==scope();report['status']='COLD_REFERENCE_PG62_EXECUTED_INDEPENDENT_READ_PENDING';save()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--native-original-cache',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only,a.native_original_cache)
