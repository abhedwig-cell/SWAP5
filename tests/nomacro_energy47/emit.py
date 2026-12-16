"""Source-only emission with complete inverse to retained original-water callers."""
import argparse,hashlib,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy43.emit import emit as original
from tests.nomacro_energy47.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def emit(provider,case,output,opt='O0'):
 scope=check();before=original(provider,case,output,opt);changes={}
 pairs=[(b'mod_open_snow_energy43',b'mod_warm_bare_energy47'),(b'S5EW4301',b'S5EW4701'),(b'ENERGY43_',b'ENERGY47_')]
 pairs += [((f+'43').encode(),(f+'47').encode()) for f in ['snow','route','finish','pending_native_probe','seed','native','precheck_native','step','contact','top_donor','solve']];pairs.sort(key=lambda p:len(p[0]),reverse=True)
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature43.f90']:
  p=output/name;b=p.read_bytes();s=b
  assert all(new not in b for old,new in pairs)
  for old,new in pairs:s=s.replace(old,new)
  edits=[]
  if name=='original_temperature43.f90':
   edits=[(b'ENERGY47_RADIATIVE_OPEN_PHASE_SOIL_V1',b'ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1'),(b'only:step47,contact47,top_donor47,solve47',b'only:step47,contact47,top_donor47,solve47,skin47'),(b' tsoil(1:numnod)=result%temperature',b' tsoil(1:numnod)=result%temperature\n tetop=skin47()')]
   for old,new in edits:assert s.count(old)==1;s=s.replace(old,new,1)
  inverse=s
  for old,new in reversed(edits):assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
  for old,new in reversed(pairs):inverse=inverse.replace(new,old)
  assert inverse==b
  target=output/name.replace('original_temperature43','original_temperature47')
  if target!=p:p.unlink()
  target.write_bytes(s);changes[name]=dict(original_sha256=H(b),new_sha256=H(s),complete_inverse=True,actual_original_water_and_B1_equations_unchanged=True)
 record=dict(before,actual_source=scope['actual_source'],explicit_new_model='actual-original-water-warm-bare-explicit-atmosphere-energy47-v1',generated_closure={p.name:H(p.read_bytes().replace(b'\r\n',b'\n')) for p in output.glob('*.f90')},actual_caller_changes=changes,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);(output/'EMITTED47.json').write_text(json.dumps(record,indent=2)+'\n');return record
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['provider','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args();emit(a.provider,a.case,a.output,a.opt)
