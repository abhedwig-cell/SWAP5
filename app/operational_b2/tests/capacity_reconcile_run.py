"""Accepted-clock capacity event using real native globals; component only."""
import argparse,csv,hashlib,json,os,shutil,subprocess
from pathlib import Path

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--native-connected',type=Path,required=True);a=p.parse_args()
 out=a.out.resolve();out.mkdir(exist_ok=False);source=Path(__file__).resolve().parents[1];repo=source.parents[1]
 files=[source/'mod_operational_b2_step_output.f90',source/'mod_operational_b2_snow.f90',source/'mod_operational_b2_daily_output.f90',
  repo/'src/process/mod_b2_canopy_capacity_release.f90',source/'mod_operational_b2_capacity_event.f90',
  source/'native_daily_dispatch.f90',source/'native_dispatch.f90',source/'tests/capacity_reconcile_driver.f90']
 frozen=out/'source';frozen.mkdir()
 for f in files:shutil.copyfile(f,frozen/f.name)
 excluded={f.stem.lower()+'.o' for f in files}|{'swap_main.o'}
 objects=sorted(f for f in a.native_connected.glob('*.o') if f.name.lower() not in excluded)
 assert len(objects)>=215
 (out/'objects.rsp').write_text('\n'.join('"'+f.resolve().as_posix()+'"' for f in objects))
 compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SWAP_OPERATIONAL_B2='1')
 env['PATH']=str(compiler.parent)+os.pathsep+env['PATH'];records=[]
 for opt in ['O0','O2']:
  compiled=[]
  for f in files:
   obj=out/(f.stem+'.o');command=[str(compiler),'-'+opt,'-fcheck=all','-ffree-line-length-none','-I'+str(out),
    '-I'+str(a.native_connected),'-J'+str(out),'-c',str(frozen/f.name),'-o',str(obj)]
   r=subprocess.run(command,cwd=out,env=env,capture_output=True,text=True);assert r.returncode==0,r.stderr;compiled.append(obj)
  exe=out/('reconcile_'+opt+'.exe');r=subprocess.run([str(compiler),*map(str,compiled),'@objects.rsp','-o',str(exe)],cwd=out,env=env,capture_output=True,text=True);assert r.returncode==0,r.stderr
  case=out/opt;case.mkdir();r=subprocess.run([str(exe)],cwd=case,env=env,capture_output=True,text=True,timeout=30)
  assert r.returncode==0,r.stdout+r.stderr
  with (case/'operational_b2_daily.csv').open() as f:rows=list(csv.DictReader(l for l in f if not l.startswith('#')))
  assert len(rows)==2
  x,y=rows
  assert int(x['accepted_steps'])==2 and int(y['accepted_steps'])==1
  assert float(x['capacity_release_liquid_mm'])==5.5511151231257827e-17
  assert float(x['capacity_release_ice_mm'])==0
  assert float(x['native_pond_mm_end'])==5.5511151231257827e-17
  assert float(x['canopy_liquid_mm_end'])==.26259947914506138
  assert x['canopy_liquid_mm_end']==y['canopy_liquid_mm_begin'] and x['canopy_ice_mm_end']==y['canopy_ice_mm_begin']
  assert x['native_pond_mm_end']==y['native_pond_mm_begin']
  assert float(y['capacity_release_liquid_mm'])==0
  assert max(abs(float(q['whole_water_mm_max_abs'])) for q in rows)<1e-10
  item=dict(opt=opt,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,executable_sha256=sha(exe),daily_sha256=sha(case/'operational_b2_daily.csv'),rows=rows)
  records.append(item);print(opt,r.stdout.strip())
 receipt=dict(scope='NATIVE_GLOBAL_ACCEPTED_CLOCK_EVENT_LINEAGE_NOT_FULL_FIELD',source_sha256={f.name:sha(frozen/f.name) for f in files},linked_object_sha256={str(f):sha(f) for f in objects},runs=records)
 (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':main()
