"""Selected seven-unit material interface, no Richards/heat solve or period."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'app/hybrid_water')]
from tests.nomacro_science71.git_bytes import H,git,blobs
from fortran_build import closure
def main(output,opt):
 selection=json.loads((ROOT/'tests/nomacro_science73/SELECT_MATERIAL_V1.json').read_bytes())
 assert not git('status','--porcelain')
 actual=git('rev-parse','HEAD').decode().strip()
 units,_=closure('tests/nomacro_science73/material_driver73.f90')
 # closure() always adds external HeadCalc; this material-only graph has no legacy USE or external call.
 units=[p for p in units if p.relative_to(ROOT).as_posix()!='src/legacy/b1_10_port/headcalc.f90']
 paths=[p.relative_to(ROOT).as_posix() for p in units]
 assert paths==selection['actual_compile_closure'] and len(paths)==7
 source=blobs(actual,paths);models={p:H(v) for p,v in source.items()}
 for p,body in source.items():assert (ROOT/p).read_bytes().replace(b'\r\n',b'\n')==body
 output.mkdir(exist_ok=False)
 compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe')
 assert H(compiler.read_bytes())==selection['compiler_sha256']
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1'}
 report=dict(status='BUILDING_MATERIAL_ONLY',actual_source=actual,compiler_sha256=H(compiler.read_bytes()),flags=flags,
  optimization=opt,model_source_sha256=models,events=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(argv,kind,limit):
  save();start=time.monotonic()
  try:
   q=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=limit)
   stdout,stderr=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:
   stdout,stderr=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(stdout);(output/(kind+'.stderr')).write_bytes(stderr)
  event.update(kind=kind,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(stdout),stderr_sha256=H(stderr))
  report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0,event
 objects=[]
 for i,p in enumerate(units):
  obj=output/(str(i)+'.o');run([compiler,*flags,'-c',p,'-o',obj],'compile'+str(i),20);objects.append(obj)
 exe=output/'material73.exe';run([compiler,*flags,*objects,'-o',exe],'link',20)
 inp=ROOT/'integration/nomacro-science73/INPUTS/material-original34.bits'
 assert H(inp.read_bytes())==selection['input_sha256']
 identity=H(inp.read_bytes()+json.dumps(models,sort_keys=True).encode())
 for kind in ['first','fresh_reconstruction']:run([exe,inp,identity],kind,10)
 assert (output/'first.stdout').read_bytes()==(output/'fresh_reconstruction.stdout').read_bytes()
 assert all((output/(kind+'.stderr')).stat().st_size==0 for kind in ['first','fresh_reconstruction'])
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 report.update(status='MATERIAL_INTERFACE_EXECUTED_INDEPENDENT_READ_PENDING',actual_compiles=7,actual_links=1,
  actual_material_processes=2,richards_calls=0,heat_solve_calls=0,original_periods_reexecuted=0,
  executable_sha256=H(exe.read_bytes()),input_sha256=H(inp.read_bytes()),material_identity=identity,
  object_sha256={p.name:H(p.read_bytes()) for p in objects},
  adjacent_GNU_runtime_files={p.name:H(p.read_bytes()) for name in ['libgfortran-5.dll','libquadmath-0.dll','libgcc_s_seh-1.dll','libwinpthread-1.dll'] if (p:=compiler.parent/name).exists()})
 save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_material_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True)
 a=p.parse_args();main(a.output.resolve(),a.optimization)
