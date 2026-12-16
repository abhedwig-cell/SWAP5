"""Original FSI35 fixture/closure/flags/assertions in a registered fresh directory."""
import argparse,hashlib,json,os,runpy,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
MARKS={
 'task2':['FKT15_ACCEPTED_TYPED_ROUTE=PASS','FKT15_ACCEPTED_SENSITIVITY=PASS','FKT15_EIGHT_WORKER_CAPSULE_ISOLATION=PASS','FKT15_RETRY_FAIL_CLOSED=PASS','FKT15_PRODUCTION_TASK2_GATE=PASS'],
 'surface':['FKT15_PRODUCTION_SURFACE_FLUX=PASS','FKT15_PRODUCTION_ATMOSPHERIC_HEAD=PASS','FKT15_PRODUCTION_PONDED_HEAD=PASS','FKT15_PRODUCTION_SURFACE_HARD_MASS=PASS','FKT15_PRODUCTION_SURFACE_REGIMES_GATE=PASS'],
 'dispatch':['FSI35_STANDALONE_WORKER_TASK2_EQUIVALENCE=PASS','FSI35_STANDALONE_USES_COMMON_SOLVER_SERVICE=PASS']}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(output,opt):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 guard=runpy.run_path(str(ROOT/'tests/fci/verify_fsi35_nomacro_source.py'))['verify_source']()
 q=json.loads(git('show','HEAD:integration/f-ci/nomacro-complete01/CANONICAL_LEGACY_FSI35_SOURCE_CONTRACT_V1.json'));assert guard['actual_current_compilation_source_files']==28
 output.mkdir(exist_ok=False);fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve();assert fc.is_file()
 flags=['-std=f2008','-ffree-line-length-none','-Wall','-Wextra','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow','-fopenmp','-'+opt]
 report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),flags=flags,source_pins={},original_inputs=[],events=[],status='BUILDING_ORIGINAL_FSI35_ORACLES',guard=guard,physics_changed=False,original_native_oracles_unchanged=True,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD68.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(argv,kind,timeout=120):
  k=len(report['events']);t=time.monotonic();save()
  try:r=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=timeout,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false','PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  except subprocess.TimeoutExpired as e:
   (output/f'{k}.stdout').write_bytes(e.stdout or b'');(output/f'{k}.stderr').write_bytes(e.stderr or b'');report['events'].append(dict(kind=kind,command=list(map(str,argv)),status='CENSORED_TIMEOUT',timeout=timeout));save();raise
  (output/f'{k}.stdout').write_bytes(r.stdout);(output/f'{k}.stderr').write_bytes(r.stderr);report['events'].append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-t));save();r.check_returncode();return r
 run([fc,'--version'],'compiler_identity')
 originals=[]
 for k,row in enumerate(q['original_immutable_inputs']):
  b=git('show',row['ref']+':'+row['path']);assert len(b)==row['original_bytes'] and H(b)==row['original_sha256'];p=output/('original-'+str(k)+'.f90');p.write_bytes(b);originals.append(p);report['original_inputs'].append(dict(**row,actual_file=p.name))
 units=[ROOT/p for p in q['actual_transitive_closure']];assert len(units)==28
 objects=[]
 for path in units:
  key=path.relative_to(ROOT).as_posix();raw=git('show',actual+':'+key);assert path.read_bytes().replace(b'\r\n',b'\n')==raw
  report['source_pins'][key]=dict(source=actual,sha256=H(raw),bytes=len(raw));obj=output/(path.stem+'.o');run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',path,'-o',obj],'compile_original_closure');objects.append(obj)
 soil=ROOT/'src/legacy/b1_10_port/soilwater.f90';key=soil.relative_to(ROOT).as_posix();raw=git('show',actual+':'+key);assert soil.read_bytes().replace(b'\r\n',b'\n')==raw;report['source_pins'][key]=dict(source=actual,sha256=H(raw),bytes=len(raw));soilobj=output/'soilwater.o';run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',soil,'-o',soilobj],'compile_original_soilwater')
 report['native_outputs']={}
 for index,name in [(1,'task2'),(2,'surface'),(3,'dispatch')]:
  obj=output/(name+'-test.o');exe=output/(name+'-test.exe');run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',originals[index],'-o',obj],'compile_original_'+name)
  run([fc,*flags,*objects,*([soilobj] if name=='dispatch' else []),obj,'-o',exe],'link_original_'+name)
  r=run([exe],'actual_original_'+name,90);assert all(mark.encode() in r.stdout for mark in MARKS[name]);(output/(name+'.txt')).write_bytes(r.stdout);report['native_outputs'][name]=dict(bytes=len(r.stdout),sha256=H(r.stdout),executable_sha256=H(exe.read_bytes()),original_marks=MARKS[name]);save()
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 report.update(status='ACTUAL_ORIGINAL_FSI35_NATIVE_ORACLES_EXECUTED_INDEPENDENT_READ_PENDING',actual_component_processes=3,original_native_closure_files=28,current_source_files_including_soilwater=29,original_model_periods_reexecuted=0);save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_component_processes','original_native_closure_files']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
