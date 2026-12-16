"""Two new units;38 unchanged physical local78 objects and original modules."""
import argparse,json,os,pathlib,subprocess,sys,time
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=pathlib.Path(__file__).resolve().parents[2]
BASE='767be3eae732e0d17508a2b74fe7c2e064665ecf'
NEW=['src/process/mod_frozen_ice_surface_energy80.f90','tests/nomacro_science80/ice_surface_driver80.f90']
LOCAL78=dict(data='1014cd6fc3e05300c49b07b284ac9d17f988637c',path='integration/nomacro-science78/RAW/SCIENCE78_LOCAL_COLD_BARE_LIQUID_EVAPORATION_COMPLETE_ENERGY_AND_ROLLBACK_V1.zip',sha256='b484d972d630374c064df6cd781d8ec414f49cbb6e64dab0206d3817e8590440')
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science80/','integration/nomacro-science80/')) or p in [NEW[0],'.github/workflows/nomacro-science80.yml'] for p in delta),delta
 for name,dest in [('CONTEXT_DERIVATION_V1.json',NEW[0]),('FIXTURE_DERIVATION_V1.json',NEW[1])]:
  d=json.loads(git('show',actor+':tests/nomacro_science80/'+name));body=git('show',BASE+':'+d['original_path']).decode();assert H(body.encode())==d['original_sha256']
  for row in d['replacements']:assert body.count(row['old'])==row['count'];body=body.replace(row['old'],row['new'])
  assert body.encode()==git('show',actor+':'+dest) and H(body.encode())==d['new_sha256']
 return actor
def main(output,opt,preflight):
 actor=scope();sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(NEW[1]);paths=[p.relative_to(R).as_posix() for p in units];assert len(paths)==40
 models={p:H(v) for p,v in blobs(actor,paths).items()};selection=json.loads(git('show',actor+':tests/nomacro_science80/SELECT_LOCAL_V1.json'));assert selection['source_sha256']==models
 ar=RetainedArchive(LOCAL78);prefix='local-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'))
 compiler=pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 flags=old['flags'];assert flags==['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow'] and old['actual_source']=='bb7354e80d322500108e7ed29900c5d4c9082536'
 oldpaths=list(old['source_sha256']);rows={}
 for p in paths:
  if p in NEW:continue
  assert old['source_sha256'][p]==models[p];name='object'+str(oldpaths.index(p))+'.o';b=ar.read(prefix+name);rows[p]=dict(member=prefix+name,sha256=H(b),body=b)
 assert len(rows)==38
 if preflight:print(json.dumps(dict(status='EXACT80_40_UNIT_CLOSURE_38_LITERAL_PHYSICAL_OBJECTS',actual_source=actor,new_compiles=2,reused_physical_objects=38,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING',actual_source=actor,native_actor=False,optimization=opt,source_sha256=models,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_local78_provider=LOCAL78,original_modules={},events=[],reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for p,row in rows.items():
  b=row.pop('body');obj=output/('object'+str(paths.index(p))+'.o');obj.write_bytes(b);objects.append(obj);report['reused_objects'][p]=dict(member=row['member'],sha256=H(b),retained_provider=LOCAL78)
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   b=ar.read(name);leaf=pathlib.PurePosixPath(name).name;(output/leaf).write_bytes(b);report['original_modules'][leaf]=dict(member=name,sha256=H(b),retained_provider=LOCAL78)
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(command,label,cwd,timeout=180):
  flush();start=time.monotonic()
  try:q=subprocess.run(list(map(str,command)),cwd=cwd,env=env,capture_output=True,timeout=timeout);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=timeout)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,command)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event);report['committed_intervals']=len(list(output.glob('*/step*-accepted.bin')))
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 for j,p in enumerate(NEW):
  obj=output/('new'+str(j)+'.o');report['actual_compiles']+=1;run([compiler,*flags,'-J'+str(output),'-I'+str(output),'-c',R/p,'-o',obj],'compile'+str(j),output);objects.append(obj)
 exe=output/'ice_surface80.exe';report['actual_links']=1;run([compiler,*flags,*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 for scenario in ['frozen','mixed']:
  hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'hot'],scenario+'_hot',hot)
  cold=output/(scenario+'-cold2');cold.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',hot/'step1-accepted.bin','2'],scenario+'_cold2',cold)
  for kind in ['before','accepted']:assert (cold/('step2-'+kind+'.bin')).read_bytes()==(hot/('step2-'+kind+'.bin')).read_bytes()
 assert report['actual_model_processes']==4 and report['committed_intervals']==8
 report['status']='ACTUAL80_PURE_ICE_SURFACE_COLD_REFERENCE_EXECUTED_INDEPENDENT_READ_PENDING';flush();assert actor==scope();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','committed_intervals']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
