"""Original host-matched73+75 objects; two new77 units and bounded bare cases."""
import argparse,json,os,pathlib,shutil,subprocess,sys,time
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science74.native_cache74 import OriginalNative73Cache
from tests.nomacro_science76.native_cache76 import OriginalNative75Cache
from tests.nomacro_science78.build78 import R,NEW,scope
def providers(opt,a73=None,a75=None):
 actor=scope();sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(NEW[1]);paths=[p.relative_to(R).as_posix() for p in units];assert len(paths)==40
 models={p:H(v) for p,v in blobs(actor,paths).items()};selection=json.loads(git('show',actor+':tests/nomacro_science78/SELECT_NATIVE78.json'));assert selection['source_sha256']==models
 ar73=OriginalNative73Cache(opt,a73);ar75=OriginalNative75Cache(opt,a75)
 b73=json.loads(ar73.read('BUILD.json'));b75=json.loads(ar75.read('BUILD.json'));assert b73['optimization']==b75['optimization']==opt
 assert b73['compiler_sha256']==b75['compiler_sha256']
 for name in set(b73['adjacent_GNU_runtime_files'])&set(b75['adjacent_GNU_runtime_files']):assert b73['adjacent_GNU_runtime_files'][name]==b75['adjacent_GNU_runtime_files'][name]
 runtime={**b73['adjacent_GNU_runtime_files'],**b75['adjacent_GNU_runtime_files']}
 flags=[f for f in b73['flags'] if not f.startswith(('-J','-I'))];assert flags==[f for f in b75['flags'] if not f.startswith(('-J','-I'))]
 assert flags==['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
 oldpaths=list(b73['model_source_sha256']);assert len(oldpaths)==44
 rows={}
 for p in paths:
  if p in NEW:continue
  if p=='src/solver/mod_frozen_liquid_hydraulics75.f90':ar,name,source=ar75,'new0.o',b75['source_sha256']
  elif p=='src/adapter/mod_reference_water_energy_observer66.f90':ar,name,source=ar75,'new1.o',b75['source_sha256']
  else:ar,name,source=ar73,str(oldpaths.index(p))+'.o',b73['model_source_sha256']
  assert models[p]==source[p];body=ar.read(name);rows[p]=dict(provider=ar.pin,member=name,sha256=H(body),bytes=body)
 assert len(rows)==38
 return actor,paths,models,ar73,ar75,b73,runtime,flags,rows
def main(output,opt,preflight):
 actor,paths,models,ar73,ar75,old,runtime,flags,rows=providers(opt)
 compiler=pathlib.Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==old['compiler_sha256']
 assert {n:H((compiler.parent/n).read_bytes()) for n in runtime}==runtime
 if preflight:print(json.dumps(dict(status='EXACT78_NATIVE_PROSPECTIVE_40_UNIT_CLOSURE_PASS',actual_source=actor,new_compiles=2,reused_objects=38,model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING',actual_source=actor,native_actor=True,optimization=opt,source_sha256=models,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_native73_provider=ar73.pin,retained_native75_provider=ar75.pin,original_modules={},events=[],reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for p,row in rows.items():
  body=row.pop('bytes');name='object'+str(paths.index(p))+'.o';target=output/name;target.write_bytes(body);objects.append(target);report['reused_objects'][p]=dict(member=row['member'],sha256=H(body),retained_provider=row['provider'])
 for ar in [ar73,ar75]:
  for name in ar.manifest['files']:
   if name.endswith(('.mod','.smod')):
    body=ar.read(name);leaf=pathlib.PurePosixPath(name).name;(output/leaf).write_bytes(body);report['original_modules'][leaf]=dict(member=name,sha256=H(body),retained_provider=ar.pin)
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(command,label,cwd,timeout=120):
  flush();start=time.monotonic()
  try:q=subprocess.run(list(map(str,command)),cwd=cwd,env=env,capture_output=True,timeout=timeout);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=timeout)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,command)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  report['committed_intervals']=sum(len(list(d.glob('step*-accepted.bin'))) for d in output.iterdir() if d.is_dir())
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 for j,p in enumerate(NEW):
  assert (R/p).read_bytes().replace(b'\r\n',b'\n')==git('show',actor+':'+p)
  obj=output/('new'+str(j)+'.o');report['actual_compiles']+=1;flush();run([compiler,*flags,'-J'+str(output),'-I'+str(output),'-c',R/p,'-o',obj],'compile'+str(j),output);objects.append(obj)
 exe=output/'evaporation78.exe';report['actual_links']=1;flush();run([compiler,*flags,*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 for scenario in ['frozen','mixed']:
  hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;flush();run([exe,scenario,'hot'],scenario+'_hot',hot)
  cold=output/(scenario+'-cold2');cold.mkdir();report['actual_model_processes']+=1;flush();run([exe,scenario,'cold',hot/'step1-accepted.bin','2'],scenario+'_cold2',cold)
  for kind in ['before','accepted']:assert (cold/('step2-'+kind+'.bin')).read_bytes()==(hot/('step2-'+kind+'.bin')).read_bytes()
 (output/'COMPILER_INPUT_CUSTODY78.json').write_text(json.dumps(dict(original73=dict(pin=ar73.pin,exact_read_members=ar73.read_rows),original75=dict(pin=ar75.pin,exact_read_members=ar75.read_rows)),indent=2)+'\n')
 report['status']='ACTUAL78_COLD_BARE_REFERENCE_SG63_EXECUTED_INDEPENDENT_READ_PENDING';flush();assert actor==scope()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
