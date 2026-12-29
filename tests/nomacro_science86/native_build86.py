"""One fixture compile; exact qualified85 objects, modules, compiler and runtimes."""
import argparse,json,os,shutil,subprocess,sys,time
from tests.nomacro_science86.native_cache import OriginalNative85Cache,PRODUCER
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2]
BASE='d659357f8c16ac808d5a49ecceec5b419a5af674'
TARGET='tests/nomacro_science86/root_workspace_driver86.f90'
PIN=dict(data='03f1f8853444ffe5a170a4db5f0645e1d66ae506',path='integration/nomacro-science85/RAW/SCIENCE85_LOCAL_PERSISTENT_FROZEN_ROOT_RETENTION_AND_COOLING_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY_V1.zip',sha256='fcd9a8179cd7b95cc7cdb71d2dbb5f02e2318f7a2feb6d3dfffadfc1785c3638')
ADAPTER='src/adapter/mod_reference_root_energy_observer85.f90'

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,actor).decode().splitlines()
 assert all(p.startswith(('tests/nomacro_science86/','integration/nomacro-science86/')) or p=='.github/workflows/nomacro-science86.yml' for p in delta),delta
 for p in ['src','app','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 return actor

def main(output,opt,preflight):
 actor=scope();selection=json.loads(git('show',actor+':tests/nomacro_science86/SELECT_NATIVE86.json'));assert opt in selection['optimizations']
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 paths=[p.relative_to(R).as_posix() for p in closure(TARGET)[0]];source={p:H(v) for p,v in blobs(actor,paths).items()}
 assert source==selection['source_sha256'];ar=OriginalNative85Cache(opt);prefix='';old=json.loads(ar.read('BUILD.json'));oldpaths=list(old['source_sha256'])
 assert old['actual_source']==PRODUCER
 assert old['actual_compiles']==2 and old['actual_links']==1 and old['actual_model_processes']==2
 rows={}
 for p in paths:
  if p==TARGET:continue
  assert source[p]==old['source_sha256'][p]
  name=prefix+('observer85.o' if p==ADAPTER else 'object'+str(oldpaths.index(p))+'.o');body=ar.read(name)
  rows[p]=dict(member=name,sha256=H(body),body=body)
 assert len(rows)==len(paths)-1
 fc=Path(shutil.which('gfortran')).resolve();assert H(fc.read_bytes())==old['compiler_sha256']
 runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 if preflight:print(json.dumps(dict(status='EXACT86_SOURCE_AND_RETAINED85_PRODUCTS_PREFLIGHT_PASS',actual_source=actor,source_files=len(paths),reused_objects=len(rows),selected_compiles=1,selected_links=1,selected_model_processes=1,selected_backend_calls=4,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING_WORKSPACE86',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=old['flags'],retained_complete_energy85_native=ar.descriptor,native_actor=True,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,observed_backend_call_start_markers=[],whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for p,row in rows.items():
  b=row.pop('body');obj=output/('object'+str(paths.index(p))+'.o');obj.write_bytes(b);objects.append(obj);report['reused_objects'][p]=row
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   b=ar.read(name);leaf=Path(name).name;(output/leaf).write_bytes(b);report['original_modules'][leaf]=dict(member=name,sha256=H(b))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label):
  flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=120);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=120)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  if label=='model':report['observed_backend_call_start_markers']=[int(s.split()[1]) for s in out.decode(errors='replace').splitlines() if s.startswith('ACTUAL_BACKEND_CALL ')]
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 obj=output/'fixture86.o';report['actual_compiles']=1;run([fc,*old['flags'],'-J'+str(output),'-I'+str(output),'-c',R/TARGET,'-o',obj],'compile_fixture')
 exe=output/'root_workspace86.exe';report['actual_links']=1;run([fc,*old['flags'],*objects,obj,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes())
 report['actual_model_processes']=1;run([exe],'model')
 lines=(output/'model.stdout').read_text().splitlines();assert lines[0]=='SCIENCE86_ACTUAL_ACTIVE_ROOT_CHANGED_FAILED_FORCING_SAME_WORKSPACE_RETRY_V1'
 assert report['observed_backend_call_start_markers']==[1,2,3,4]
 refusal=[s.split() for s in lines if s.startswith('ACTUAL_ONE_NEWTON_REFUSAL')];assert len(refusal)==1 and refusal[0][1]=='2' and int(refusal[0][2])>=1 and refusal[0][3:]==['1','6601']
 assert lines[-1]=='BOUNDED_ACTIVE_ROOT_WORKSPACE_RECONSTRUCTION_NOT_UNIVERSAL_PRIVATE_ROLLBACK'
 assert (output/'base-before.bin').read_bytes()==(output/'base-after.bin').read_bytes()
 assert (output/'baseline.bin').read_bytes()==(output/'retry.bin').read_bytes()==(output/'fresh.bin').read_bytes()
 (output/'COMPILER_INPUT_CUSTODY86.json').write_text(json.dumps(dict(original_native85=ar.descriptor,actual_read_members=ar.read_rows),indent=2)+'\n')
 assert actor==scope();report.update(status='LOCAL86_ACTUAL_CHANGED_ROOT_FAILURE_SAME_WORKSPACE_RETRY_EXECUTED_INDEPENDENT_READ_PENDING',actual_backend_calls=4);flush()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','actual_backend_calls']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
