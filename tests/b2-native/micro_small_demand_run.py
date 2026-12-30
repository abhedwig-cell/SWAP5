"""Original/fixed native metadata + unchanged crop-lineage guard, O0/O2."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
from native_build_snapshot import snapshot_sources
ROOT=Path(__file__).resolve().parents[2]
os.environ['PYTHONDONTWRITEBYTECODE']='1'


def run(out,opt,reference):
 out.mkdir(exist_ok=False)
 key='src/process/mod_root_micro_de_willigen_process.f90'
 receipt=json.loads((reference/'BUILD_VEGETATION.json').read_text())
 raw=(reference/'vegetation_app_sources'/key).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==receipt['source_sha256'][key]
 original=out/'original_micro.f90';original.write_bytes(raw)
 driver=ROOT/'tests/b2-native/micro_small_demand_driver.f90'
 closure=subprocess.check_output([sys.executable,'-B',str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',str(driver)],cwd=ROOT,text=True).splitlines()
 files,hashes=snapshot_sources(ROOT,out,closure,'small_demand')
 builds={};exes={}
 for label in ('original','fixed'):
  selected=[str(original) if Path(f).name==Path(key).name and label=='original' else f for f in files]
  exe=out/(label+'.exe')
  command=['gfortran','-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*selected,'-o',str(exe)]
  a=subprocess.run(command,cwd=out,capture_output=True,text=True);assert a.returncode==0,a.stderr
  builds[label]=dict(command=command,executable_sha256=hashlib.sha256(exe.read_bytes()).hexdigest());exes[label]=exe
 def case(label,demand,oxygen):
  a=subprocess.run([str(exes[label]),str(demand),str(oxygen)],cwd=out,capture_output=True,text=True)
  assert a.returncode==0,(label,demand,oxygen,a.stdout,a.stderr)
  return a.stdout
 controls=[]
 # Actual diagnosed demand; manufactured soil isolates the producer contract.
 actual=1.3665230995636433e-11
 for demand in (actual,9.999e-11):
  a=case('original',demand,0);b=case('fixed',demand,0)
  assert 'LINEAGE_STATUS           6' in a and 'LINEAGE_STATUS           0' in b
  assert 'OMITTED_PROFILE_STILL_REFUSED           6' in b
  words=lambda s:next(x.split()[1:] for x in s.splitlines() if x.startswith('NATIVE_WORDS'))
  assert words(a)[:4]==words(b)[:4] and words(a)[6:]==words(b)[6:]
  controls.append(dict(demand_cm_day=demand,oxygen=0,original_stdout=a,fixed_stdout=b,actual_native_words_unchanged=True))
 for demand,oxygen in ((0,0),(0,1),(1e-10,0),(1e-10,1),(.3,0),(.3,.1),(.3,1)):
  a=case('original',demand,oxygen);b=case('fixed',demand,oxygen)
  assert a==b,(demand,oxygen,a,b)
  controls.append(dict(demand_cm_day=demand,oxygen=oxygen,all_native_words_exact=True,stdout=b))
 r=dict(status='NATIVE_SMALL_DEMAND_METADATA_AND_LINEAGE_PASS',opt=opt,
  scope='Actual diagnosed demand and original grass scalars; manufactured hydraulic table/scalar checkpoint; not regional physics or old-C1 import',
  reference_micro_sha256=hashlib.sha256(raw).hexdigest(),source_sha256=hashes,builds=builds,controls=controls,
  actual_cutoff_unchanged=True,lineage_guard_unchanged=True,potential_demand_not_clipped=True)
 (out/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('source_sha256','builds','controls')},indent=2))


if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--reference-build',type=Path,required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt,a.reference_build.resolve())
