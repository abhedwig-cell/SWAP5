"""Native Campbell representational overflow proof, including original negative image."""
import argparse,decimal,hashlib,json,math,subprocess,sys
from pathlib import Path
from native_build_snapshot import snapshot_sources
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt,reference_build):
 out.mkdir(exist_ok=True,parents=True)
 key='src/process/mod_root_micro_de_willigen_process.f90';reference=json.loads((reference_build/'BUILD_VEGETATION.json').read_text());raw=(reference_build/'vegetation_app_sources'/key).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==reference['source_sha256'][key]
 assert b'micro_dw_campbell_reduction' not in raw,'Reference must retain original overflowing primitive'
 old=out/'original_native_micro.f90';old.write_bytes(raw)
 driver=ROOT/'tests/b2-native/micro_campbell_overflow_driver.f90'
 old_driver=out/'original_driver.f90';old_driver.write_text(driver.read_text().replace('micro_dw_campbell_reduction(potential,hrel,exponent)','potential/(1d0+hrel**exponent)'))
 closure=subprocess.check_output([sys.executable,'-B',str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',str(driver)],cwd=ROOT,text=True).splitlines()
 frozen,hashes=snapshot_sources(ROOT,out,closure,'campbell')
 exes={};builds={}
 for label in ['original','stable']:
  files=[str(old) if Path(f).name==Path(key).name and label=='original' else str(old_driver) if Path(f).name==driver.name and label=='original' else f for f in frozen]
  exe=out/(label+'.exe');cmd=['gfortran','-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*files,'-o',str(exe)]
  a=subprocess.run(cmd,cwd=out,capture_output=True,text=True);assert a.returncode==0,a.stderr
  exes[label]=exe;builds[label]=dict(executable_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),argv=cmd)
 def native(label,*args):return subprocess.run([str(exes[label]),*map(str,args)],cwd=out,capture_output=True,text=True,timeout=60)
 normal=[]
 for x in [-1,0,.01,1,2,100,1e20,1e60]:
  a=native('original','scalar',x,5,.3);b=native('stable','scalar',x,5,.3)
  assert a.returncode==b.returncode==0 and a.stdout==b.stdout,(x,a.stdout,b.stdout)
  normal.append(dict(hrel=x,words_equal=True))
 for oxygen in [1,.1,.001]:
  a=native('original','native',oxygen);b=native('stable','native',oxygen)
  assert a.returncode==b.returncode==0 and a.stdout==b.stdout,(oxygen,a.stdout,b.stdout)
  normal.append(dict(manufactured_oxygen=oxygen,native_words_equal=True))
 extreme=[]
 decimal.getcontext().prec=100
 for x in [1e62,1e70,1e100,1e300]:
  a=native('original','scalar',x,5,.3);b=native('stable','scalar',x,5,.3)
  assert a.returncode!=0 and b.returncode==0,(x,a.returncode,b.stdout,b.stderr)
  expected=float(decimal.Decimal.from_float(.3)/(1+decimal.Decimal.from_float(x)**5));actual=float(b.stdout.strip())
  assert abs(actual-expected)<=64*math.ulp(expected),(x,actual,expected)
  extreme.append(dict(hrel=x,original_returncode=a.returncode,stable_value=actual,decimal_reference=expected))
 a=native('original','native',1e-80);b=native('stable','native',1e-80)
 assert a.returncode!=0 and b.returncode==0,(a.returncode,b.returncode,b.stdout,b.stderr)
 (out/'original_nearzero_O2_stderr.txt').write_text(a.stderr);(out/'stable_nearzero_O2_stdout.txt').write_text(b.stdout)
 receipt=dict(scope='Actual original native DeWilligen module and grass scalars; manufactured hydraulic/oxygen controls; no regional result generated',opt=opt,normal_parity=normal,large_hrel_controls=extreme,nearzero_O2=dict(original_returncode=a.returncode,stable_returncode=b.returncode,stable_native_stdout=b.stdout),reference_source_sha256=hashlib.sha256(raw).hexdigest(),source_sha256=hashes,builds=builds)
 (out/'campbell_overflow_receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps({k:v for k,v in receipt.items() if k not in ['source_sha256','builds']},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--reference-build',type=Path,required=True);a=p.parse_args();run(a.output.resolve(),a.opt,a.reference_build.resolve())
