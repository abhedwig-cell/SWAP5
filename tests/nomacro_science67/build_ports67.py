"""External persisted diagnostic source plus exact canonical production source envelope."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def main(repo,source_ref,cache,output,opt):
 sys.path.insert(0,str(repo/'app/hybrid_water'));from fortran_build import closure
 def git(*a):return subprocess.check_output(['git',*a],cwd=repo)
 base=git('rev-parse','HEAD').decode().strip();assert base==git('rev-parse',source_ref).decode().strip() and not git('status','--porcelain')
 driver=Path(__file__).with_name('water_ports67.f90');logical='tests/nomacro_science67/water_ports67.f90'
 assert driver.read_bytes().replace(b'\r\n',b'\n')==git('show',source_ref+':'+logical)
 assert Path(__file__).read_bytes().replace(b'\r\n',b'\n')==git('show',source_ref+':tests/nomacro_science67/build_ports67.py')
 output.mkdir(exist_ok=False);fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
 if cache is None:
  m=dict(compiler_sha256=H(fc.read_bytes()),retained_data=None);v=dict(objects={},module_files=[])
  common=['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
 else:
  m=json.loads((cache/'MATERIALIZATION.json').read_bytes());assert H(fc.read_bytes())==m['compiler_sha256']
  for p,row in m['files'].items():b=(cache/p).read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256']
  v=m['variants'][opt];common=[f for f in v['flags'] if not f.startswith(('-J','-I'))]
 flags=common+['-J'+str(output),'-I'+str(output)]
 for p in v['module_files']:shutil.copyfile(cache/p,output/Path(p).name)
 units,_=closure(driver);pins={};events=[];reused={}
 report=dict(actual_production_source=base,actual_diagnostic_source=source_ref,compiler=str(fc),compiler_sha256=m['compiler_sha256'],flags=flags,
 source_pins=pins,events=events,reused=reused,status='BUILDING_DIAGNOSTIC',new_physical_qualification=False,excluded_pair_actual_selections=0)
 def save():(output/'DIAGNOSTIC_BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(argv,kind,cwd=None):
  index=len(events);t=time.monotonic();save();r=subprocess.run(list(map(str,argv)),cwd=cwd or output,capture_output=True,timeout=120,env={**os.environ,'OMP_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  (output/f'{index}.stdout').write_bytes(r.stdout);(output/f'{index}.stderr').write_bytes(r.stderr);events.append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-t));save();r.check_returncode()
 objects=[]
 for index,path in enumerate(units):
  is_driver=path==driver;key=logical if is_driver else path.relative_to(repo).as_posix();ref=source_ref if is_driver else base;canonical=git('show',ref+':'+key)
  assert path.read_bytes().replace(b'\r\n',b'\n')==canonical
  pins[key]=dict(source=ref,sha256=H(canonical),bytes=len(canonical));obj=output/f'{index}.o'
  if key in v['objects'] and H(canonical)==v['objects'][key]['source_sha256']:
   old=v['objects'][key];b=(cache/old['file']).read_bytes();assert H(b)==old['object_sha256'];obj.write_bytes(b);reused[key]=dict(object_sha256=H(b),original_source=v['original_source'],retained_data=m['retained_data'])
  else:run([fc,*flags,'-c',path,'-o',obj],'compile')
  objects.append(obj);save()
 exe=output/'water67.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes());save()
 for name,n,flux,bottom,poison in [('N1-in', 1, -100, 0, 0), ('N1-out', 1, 100, 0, 0), ('N1-bottom', 1, 0, -25, 0), ('N1-both', 1, -100, -25, 0), ('N1-balanced', 1, -25, -25, 0), ('N1-poison', 1, -100, -25, 1), ('N2-top', 2, -100, 0, 0)]:
  d=output/name;d.mkdir();run([exe,n,flux,bottom,poison],'actual_'+name,d)
  assert (d/'input-before-solve.bin').read_bytes()==(d/'input-after-solve.bin').read_bytes()
  assert (d/'before-observer.bin').read_bytes()==(d/'after-observer.bin').read_bytes()
 assert git('rev-parse','HEAD').decode().strip()==base and not git('status','--porcelain')
 report.update(status='ACTUAL_TWO_PORT_AND_POISON_EXECUTED_INDEPENDENT_READ_PENDING',compiled_closure_files=len(units),reused_objects=len(reused),actual_component_processes=7,actual_workspace_warmup_solves=1,original_periods_reexecuted=0);save()
 print(json.dumps({k:report[k] for k in ['status','actual_production_source','actual_diagnostic_source','compiled_closure_files','reused_objects','actual_component_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--source-ref',required=True);p.add_argument('--core-cache',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],default='O0');a=p.parse_args();main(a.repo.resolve(),a.source_ref,a.core_cache.resolve() if a.core_cache else None,a.output.resolve(),a.optimization)
