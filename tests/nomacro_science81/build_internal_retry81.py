"""One process per opt checks real refusal and reconstruction of the same workspace."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.build_coupled81 import R,scope,transform
def main(output,opt):
 actor=scope();d=json.loads(git('show',actor+':tests/nomacro_science81/INTERNAL_RETRY_DERIVATION_V1.json'));old=git('show',d['base']+':'+d['original_path']).decode();assert H(old.encode())==d['original_sha256'];body=transform(old,d['replacements']).encode();target=d['new_path'];assert H(body)==d['new_sha256'] and body==git('show',actor+':'+target)
 pin=json.loads(git('show',actor+':integration/nomacro-science81/POINT_WATER_CUSTODY_V1.json'));ar=RetainedArchive(pin);prefix='point-water-'+opt+'/';b=json.loads(ar.read(prefix+'BUILD.json'))
 sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(target);paths=[p.relative_to(R).as_posix() for p in units];assert len(paths)==26
 source={p:H(raw) for p,raw in blobs(actor,paths).items()};assert all(source[p]==b['source_sha256'][p] for p in paths if p!=target)
 assert json.loads(git('show',actor+':tests/nomacro_science81/SELECT_INTERNAL_RETRY_V1.json'))['source_sha256']==source
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==b['compiler_sha256'];runtime={n:H((fc.parent/n).read_bytes()) for n in b['adjacent_GNU_runtime_files']};assert runtime==b['adjacent_GNU_runtime_files'];flags=b['flags']
 assert output.is_dir() and not list(output.iterdir())
 report=dict(status='BUILDING_INTERNAL_RETRY81',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=b['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,qualified_point_water_pin=pin,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 shared=['src/solver/mod_b110_dynamic_top_boundary_provider.f90','src/adapter/mod_b110_dynamic_top_boundary_solver_adapter.f90','src/adapter/mod_reference_richards_legacy_binding.f90','src/adapter/mod_reference_water_energy_observer66.f90']
 oldpaths=list(b['source_sha256'])
 for p in paths:
  if p==target:continue
  name=prefix+('changed'+str(shared.index(p))+'.o' if p in shared else 'object'+str(oldpaths.index(p))+'.o');raw=ar.read(name);obj=output/('object'+str(paths.index(p))+'.o');obj.write_bytes(raw);objects.append(obj);report['reused_objects'][p]=dict(member=name,sha256=H(raw))
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   raw=ar.read(name);leaf=Path(name).name;(output/leaf).write_bytes(raw);report['original_modules'][leaf]=dict(member=name,sha256=H(raw))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label):
  flush();start=time.monotonic();p=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=120)
  (output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);event=dict(kind=label,command=list(map(str,argv)),returncode=p.returncode,seconds=time.monotonic()-start,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr));report['events'].append(event)
  if p.returncode:report['status']='FAILED_'+label
  flush();p.check_returncode()
 obj=output/'internal_retry.o';report['actual_compiles']=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/target,'-o',obj],'compile_fixture')
 exe=output/'internal_retry81.exe';report['actual_links']=1;run([fc,*flags,*objects,obj,'-o',exe],'link');report['actual_model_processes']=1;run([exe,2],'model')
 lines=(output/'model.stdout').read_text().splitlines();assert lines[0]=='SCIENCE81_SAME_WORKSPACE_REAL_REFUSAL_AND_PRISTINE_RETRY_V1'
 refusal=[s.split() for s in lines if s.startswith('ACTUAL_ONE_NEWTON_REFUSAL')];assert len(refusal)==1 and refusal[0][1:4]==['2','1','1'] and int(refusal[0][4])!=0
 assert lines[-1]=='BOUNDED_WORKSPACE_RECONSTRUCTION_NOT_UNIVERSAL_PRIVATE_ROLLBACK'
 assert (output/'base-before.bin').read_bytes()==(output/'base-after.bin').read_bytes()
 assert (output/'baseline.bin').read_bytes()==(output/'retry.bin').read_bytes()==(output/'fresh.bin').read_bytes()
 assert scope()==actor;report.update(status='SAME_WORKSPACE_REAL_NEWTON_REFUSAL_STALE_RECEIPT_CLEARING_AND_PRISTINE_RETRY_EXECUTED_INDEPENDENT_READ_PENDING',executable_sha256=H(exe.read_bytes()),actual_backend_calls=4,universal_private_rollback_qualified=False);flush();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes','actual_backend_calls']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
