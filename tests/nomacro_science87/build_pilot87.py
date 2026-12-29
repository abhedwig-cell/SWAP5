"""One new read-only observer/fixture; reuse exact39 qualified85 local objects."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='713c17771070fbfe753d1f683942e3f79a8207d6'
TARGET='tests/nomacro_science87/root_point_pilot87.f90';ADAPTER='src/adapter/mod_reference_root_surface_energy_observer87.f90'
PIN=dict(data='03f1f8853444ffe5a170a4db5f0645e1d66ae506',path='integration/nomacro-science85/RAW/SCIENCE85_LOCAL_PERSISTENT_FROZEN_ROOT_RETENTION_AND_COOLING_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY_V1.zip',sha256='fcd9a8179cd7b95cc7cdb71d2dbb5f02e2318f7a2feb6d3dfffadfc1785c3638')

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science87/','integration/nomacro-science87/')) or p==ADAPTER or p in ['.github/workflows/nomacro-science87.yml','.github/workflows/nomacro-science87-readonly.yml'] for p in delta)
 for name,dest in [('OBSERVER_DERIVATION_V1.json',ADAPTER),('PILOT_FIXTURE_DERIVATION_V1.json',TARGET)]:
  d=json.loads(git('show',actor+':tests/nomacro_science87/'+name));assert d['parent']==BASE
  b=git('show',BASE+':'+d['original_path']).decode();assert H(b.encode())==d['original_sha256']
  for row in d['replacements']:assert b.count(row['old'])==row['count'];b=b.replace(row['old'],row['new'])
  assert H(b.encode())==d['new_sha256'] and b.encode()==git('show',actor+':'+dest)
 fixture=git('show',actor+':'+TARGET);assert b'p%g=9.81d0' in fixture and b'p%g=9.87d0' not in fixture
 for path in ['app','reference']:assert git('rev-parse',actor+':'+path)==git('rev-parse',BASE+':'+path)
 return actor

def main(output,preflight):
 actor=scope();selection=json.loads(git('show',actor+':tests/nomacro_science87/SELECT_PILOT_V1.json'));assert selection['optimization']=='O0'
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 paths=[p.relative_to(R).as_posix() for p in closure(TARGET)[0]];assert len(paths)==41
 source={p:H(v) for p,v in blobs(actor,paths).items()};assert source==selection['source_sha256']
 ar=RetainedArchive(PIN);prefix='local-O0/';old=json.loads(ar.read(prefix+'BUILD.json'));oldpaths=list(old['source_sha256']);assert len(oldpaths)==40
 rows={}
 for path in paths:
  if path in [TARGET,ADAPTER]:continue
  assert source[path]==old['source_sha256'][path]
  leaf='observer85.o' if path=='src/adapter/mod_reference_root_energy_observer85.f90' else 'object'+str(oldpaths.index(path))+'.o'
  b=ar.read(prefix+leaf);rows[path]=dict(member=prefix+leaf,sha256=H(b),body=b)
 assert len(rows)==39
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256'];runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 if preflight:print(json.dumps(dict(status='EXACT87_PILOT41_SOURCE_AND39_LITERAL_85_PRODUCTS_PREFLIGHT_PASS',actual_source=actor,new_compiles=2,links=1,selected_model_processes=1,compiler_executions=0,model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 report=dict(status='BUILDING_PILOT87',actual_source=actor,optimization='O0',source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=old['flags'],retained_qualified_local85=PIN,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for path,row in rows.items():
  b=row.pop('body');p=output/('object'+str(paths.index(path))+'.o');p.write_bytes(b);objects.append(p);report['reused_objects'][path]=row
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   b=ar.read(name);leaf=Path(name).name;(output/leaf).write_bytes(b);report['original_modules'][leaf]=dict(member=name,sha256=H(b))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  assert actor==scope();flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=300);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=300)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event);report['committed_intervals']=len(list(output.glob('*/step*-accepted.bin')))
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 obj=output/'observer87.o';report['actual_compiles']=1;run([fc,*old['flags'],'-J'+str(output),'-I'+str(output),'-c',R/ADAPTER,'-o',obj],'compile_observer',output);objects.append(obj)
 obj=output/'fixture87.o';report['actual_compiles']=2;run([fc,*old['flags'],'-J'+str(output),'-I'+str(output),'-c',R/TARGET,'-o',obj],'compile_fixture',output)
 exe=output/'root_point87.exe';report['actual_links']=1;run([fc,*old['flags'],*objects,obj,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 hot=output/'frozen-hot';hot.mkdir();report['actual_model_processes']=1;run([exe,'frozen','hot'],'frozen_hot',hot)
 assert report['committed_intervals']==1 and actor==scope()
 report['status']='LOCAL87_ONE_INTERVAL_ACTIVE_ROOT_DYNAMIC_FROZEN_SURFACE_PILOT_EXECUTED_INDEPENDENT_READ_PENDING';flush();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.preflight_only)
