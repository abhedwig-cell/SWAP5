"""Guarded E37 source-only emission, literal namespace adaptation to E40."""
import argparse,hashlib,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy37.emit import emit as original
def emit(provider,case,output,opt='O0'):
 before=original(provider,case,output,opt)
 changes={}
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature37.f90']:
  p=output/name;b=p.read_bytes();s=b
  pairs=[(b'mod_open_snow_energy37',b'mod_open_snow_energy40'),(b'S5EW3701',b'S5EW4001'),(b'ENERGY37_',b'ENERGY40_')]
  pairs += [( (f+'37').encode(),(f+'40').encode()) for f in ['snow','route','finish','pending_native_probe','seed','native','precheck_native','step','contact','top_donor','solve']]
  assert all(new not in b for old,new in pairs)
  pairs.sort(key=lambda pair:len(pair[0]),reverse=True)
  for old,new in pairs:s=s.replace(old,new)
  inverse=s
  for old,new in reversed(pairs):inverse=inverse.replace(new,old)
  assert inverse==b
  target=output/name.replace('37','40')
  if target!=p:p.unlink()
  target.write_bytes(s);changes[name]={'original_sha256':hashlib.sha256(b).hexdigest(),'new_sha256':hashlib.sha256(s).hexdigest(),'literal_namespace_inverse':True}
 result=dict(before,actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),generated_closure={p.name:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest() for p in output.glob('*.f90')},explicit_new_model='radiative-open-phase-original-water-soil-energy40-v1',namespace_changes=changes)
 # The temperature wrapper checks the declared input model header.
 p=output/'original_temperature40.f90';b=p.read_bytes();old=b'ENERGY40_OPEN_PHASE_WARM_SOIL_V1';new=b'ENERGY40_RADIATIVE_OPEN_PHASE_SOIL_V1'
 assert b.count(old)==1;p.write_bytes(b.replace(old,new));result['generated_closure'][p.name]=hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
 (output/'EMITTED40.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['provider','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args();emit(a.provider,a.case,a.output,a.opt)
