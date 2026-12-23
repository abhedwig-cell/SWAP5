"""Guarded E40 source-only emission, literal namespace adaptation to E43."""
import argparse,hashlib,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy40.emit import emit as original
def emit(provider,case,output,opt='O0'):
 before=original(provider,case,output,opt)
 changes={}
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature40.f90']:
  p=output/name;b=p.read_bytes();s=b
  pairs=[(b'mod_open_snow_energy40',b'mod_open_snow_energy43'),(b'S5EW4001',b'S5EW4301'),(b'ENERGY40_',b'ENERGY43_')]
  pairs += [( (f+'40').encode(),(f+'43').encode()) for f in ['snow','route','finish','pending_native_probe','seed','native','precheck_native','step','contact','top_donor','solve']]
  assert all(new not in b for old,new in pairs)
  pairs.sort(key=lambda pair:len(pair[0]),reverse=True)
  for old,new in pairs:s=s.replace(old,new)
  inverse=s
  for old,new in reversed(pairs):inverse=inverse.replace(new,old)
  assert inverse==b
  target=output/name.replace('40','43')
  if target!=p:p.unlink()
  target.write_bytes(s);changes[name]={'original_sha256':hashlib.sha256(b).hexdigest(),'new_sha256':hashlib.sha256(s).hexdigest(),'literal_namespace_inverse':True}
 result=dict(before,actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),generated_closure={p.name:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest() for p in output.glob('*.f90')},explicit_new_model='radiative-open-phase-original-water-soil-energy43-v1',namespace_changes=changes)
 (output/'EMITTED43.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['provider','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args();emit(a.provider,a.case,a.output,a.opt)
