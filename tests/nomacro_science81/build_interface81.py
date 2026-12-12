"""Bounded actual frozen dynamic water interface; immutable local78 objects."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2]
BASE='3286261986168fdaa86bb1aa21cee56e1b4e5d7d'
OBSERVER='src/adapter/mod_reference_water_energy_observer66.f90'
PIN=dict(data='1014cd6fc3e05300c49b07b284ac9d17f988637c',path='integration/nomacro-science78/RAW/SCIENCE78_LOCAL_COLD_BARE_LIQUID_EVAPORATION_COMPLETE_ENERGY_AND_ROLLBACK_V1.zip',sha256='b484d972d630374c064df6cd781d8ec414f49cbb6e64dab0206d3817e8590440')

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 changes=git('diff','--name-only',BASE,actor).decode().splitlines()
 assert all(p.startswith(('tests/nomacro_science81/','integration/nomacro-science81/')) or p==OBSERVER for p in changes),changes
 for f,dest in [('OBSERVER_DERIVATION_V1.json',OBSERVER),('FIXTURE_DERIVATION_V1.json','tests/nomacro_science81/water_driver81.f90')]:
  d=json.loads(git('show',actor+':tests/nomacro_science81/'+f));body=git('show',BASE+':'+d['original_path']).decode();assert H(body.encode())==d['original_sha256']
  for row in d['replacements']:assert body.count(row['old'])==row['count'];body=body.replace(row['old'],row['new'])
  assert body.encode()==git('show',actor+':'+dest) and H(body.encode())==d['new_sha256']
 assert git('rev-parse',BASE+':app')==git('rev-parse',actor+':app')
 assert git('rev-parse',BASE+':reference')==git('rev-parse',actor+':reference')
 return actor

def main(output,opt,preflight):
 actor=scope();sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure('tests/nomacro_science81/water_driver81.f90');paths=[p.relative_to(R).as_posix() for p in units]
 assert len(paths)==26
 source={p:H(b) for p,b in blobs(actor,paths).items()}
 selected=json.loads(git('show',actor+':tests/nomacro_science81/SELECT_INTERFACE_V1.json'));assert source==selected['source_sha256']
 ar=RetainedArchive(PIN);prefix='local-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'));oldpaths=list(old['source_sha256'])
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256']
 runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 reused=[p for p in paths if p!=OBSERVER and p!='tests/nomacro_science81/water_driver81.f90'];assert len(reused)==24
 for p in reused:assert source[p]==old['source_sha256'][p]
 if preflight:print(json.dumps(dict(status='INTERFACE81_SOURCE_OBJECT_PREFLIGHT_PASS',actual_source=actor,reused_objects=24,new_compiles=3,new_links=2,model_processes=4,compiler_executions=0,model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 flags=old['flags'];assert flags==['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
 report=dict(status='BUILDING',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_provider=PIN,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for p in reused:
  name=prefix+'object'+str(oldpaths.index(p))+'.o';b=ar.read(name);target=output/('object'+str(paths.index(p))+'.o');target.write_bytes(b);objects.append(target);report['reused_objects'][p]=dict(member=name,sha256=H(b))
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   b=ar.read(name);target=output/Path(name).name;target.write_bytes(b);report['original_modules'][target.name]=dict(member=name,sha256=H(b))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  flush();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=120);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=120)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 observer=output/'observer81.o';report['actual_compiles']+=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/OBSERVER,'-o',observer],'compile_observer81',output);objects.append(observer)
 for kind,driver in [('frozen','tests/nomacro_science81/water_driver81.f90'),('warm','tests/nomacro_science71/water_driver71.f90')]:
  expected=git('show',actor+':'+driver);assert (R/driver).read_bytes().replace(b'\r\n',b'\n')==expected
  report.setdefault('fixture_sha256',{})[driver]=H(expected)
  obj=output/(kind+'.o');report['actual_compiles']+=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/driver,'-o',obj],'compile_'+kind,output)
  exe=output/(kind+'81.exe');report['actual_links']+=1;run([fc,*flags,*objects,obj,'-o',exe],'link_'+kind,output)
  report.setdefault('executable_sha256',{})[kind]=H(exe.read_bytes())
  for n in [2,4]:report['actual_model_processes']+=1;run([exe,n],kind+'_N'+str(n),output)
 assert scope()==actor
 report['status']='INTERFACE81_ACTUAL_FROZEN_AND_WARM_EXECUTED_INDEPENDENT_READ_PENDING';flush()
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=PIN,exact_read_members=ar.read_rows),indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
