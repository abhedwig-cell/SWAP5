"""Corrected point-family interface B and unchanged old warm C, no heat rerun."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.build_coupled81 import R,scope
from tests.nomacro_science81.build_interface81 import PIN
CHANGED=['src/solver/mod_b110_dynamic_top_boundary_provider.f90','src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90','src/adapter/mod_reference_richards_legacy_binding.f90','src/adapter/mod_reference_water_energy_observer66.f90']
def main(output,opt,preflight):
 actor=scope();sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 cold='tests/nomacro_science81/water_driver81.f90';warm='tests/nomacro_science71/water_driver71.f90';units,_=closure(cold);paths=[p.relative_to(R).as_posix() for p in units];assert len(paths)==26
 source={p:H(b) for p,b in blobs(actor,paths+[warm]).items()};selection=json.loads(git('show',actor+':tests/nomacro_science81/SELECT_POINT_WATER_V1.json'));assert selection['source_sha256']==source
 ar=RetainedArchive(PIN);prefix='local-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'));oldpaths=list(old['source_sha256']);reused=[p for p in paths if p not in CHANGED+[cold]];assert len(reused)==21
 for p in reused:assert source[p]==old['source_sha256'][p]
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256'];runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 if preflight:print(json.dumps(dict(status='POINT_FAMILY_WATER81_PREFLIGHT_PASS',actual_source=actor,reused_objects=21,new_compiles=6,links=2,model_processes=4,compiler_executions=0,model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 flags=old['flags'];b=dict(status='BUILDING_POINT_WATER81',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_local78_pin=PIN,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(b,indent=2)+'\n')
 objects=[]
 for p in reused:
  name=prefix+'object'+str(oldpaths.index(p))+'.o';raw=ar.read(name);target=output/('object'+str(paths.index(p))+'.o');target.write_bytes(raw);objects.append(target);b['reused_objects'][p]=dict(member=name,sha256=H(raw))
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   raw=ar.read(name);target=output/Path(name).name;target.write_bytes(raw);b['original_modules'][target.name]=dict(member=name,sha256=H(raw))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label):
  flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=120);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=120)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));b['events'].append(event)
  if event['returncode']!=0:b['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 for j,p in enumerate(CHANGED):
  assert (R/p).read_bytes().replace(b'\r\n',b'\n')==git('show',actor+':'+p)
  obj=output/('changed'+str(j)+'.o');b['actual_compiles']+=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/p,'-o',obj],'compile_shared'+str(j));objects.append(obj)
 for mode,fixture in [('frozen',cold),('warm',warm)]:
  obj=output/(mode+'.o');b['actual_compiles']+=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/fixture,'-o',obj],'compile_'+mode)
  exe=output/(mode+'_point_water81.exe');b['actual_links']+=1;run([fc,*flags,*objects,obj,'-o',exe],'link_'+mode);b.setdefault('executable_sha256',{})[mode]=H(exe.read_bytes())
  for n in [2,4]:b['actual_model_processes']+=1;run([exe,n],mode+'_N'+str(n))
 assert scope()==actor;b['status']='CORRECTED_POINT_FAMILY_WATER81_EXECUTED_INDEPENDENT_READ_PENDING';flush()
 print(json.dumps({k:b[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
