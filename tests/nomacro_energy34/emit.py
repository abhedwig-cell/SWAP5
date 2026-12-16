"""Explicit new application call sites; original E30 emission stays literal."""
import argparse,hashlib,json,pathlib,subprocess
from tests.nomacro_energy30.emit import emit as original
from tests.nomacro_energy28.render import transform
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def emit(provider,case,output,opt='O0'):
 before=original(provider,case,output,opt);(output/'ORIGINAL_E30_EMITTED.json').write_text(json.dumps(before,indent=2)+'\n')
 changes={}
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature30.f90']:
  p=output/name;b=p.read_bytes();s=b.replace(b'mod_original_snow_energy30',b'mod_open_snow_energy34')
  for function in ['snow','finish','pending_native_probe','seed','native','precheck_native','step','contact']:
   s=s.replace((function+'30').encode(),(function+'34').encode())
  s=s.replace(b'S5EW3001',b'S5EW3401').replace(b'ENERGY30_',b'ENERGY34_')
  edits=[]
  if name=='swap.f90':
   edits=[('only:snow34,finish34,pending_native_probe34','only:snow34,route34,finish34,pending_native_probe34',1),
    ('!     calculate reduction for conductivities for frozen conditions',
     '      if(swsnow==1)call route34()\n\n!     calculate reduction for conductivities for frozen conditions',1)]
   s,proof=transform(s,edits)
  elif name=='original_temperature30.f90':
   edits=[('only:step34,contact34','only:step34,contact34,top_donor34',1),
    ('ENERGY34_ORIGINAL_DAY_SNOW_SOIL_V1','ENERGY34_OPEN_PHASE_WARM_SOIL_V1',1),
    (' r%water_boundary_t=donor_t(1:2);r%gas_boundary_t=donor_t(6);r%gas_source_t=donor_t(6)',
     ' r%water_boundary_t=donor_t(1:2);r%gas_boundary_t=donor_t(6);r%gas_source_t=donor_t(6)\n r%water_boundary_t(1)=top_donor34()',1)]
   s,proof=transform(s,edits)
  else:proof=dict(complete_namespace_change_only=True)
  target=output/name.replace('original_temperature30','original_temperature34')
  if target!=p:p.unlink() # One owned just-generated source, replaced by named new caller.
  target.write_bytes(s);changes[name]=dict(original_sha256=H(b),new_sha256=H(s),additional_checked_edits=proof)
 result=dict(before,actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),generated_closure={p.name:H(p.read_bytes().replace(b'\r\n',b'\n')) for p in output.glob('*.f90')},explicit_new_model='open-phase-original-water-warm-soil-energy34-v1',new_caller_changes=changes,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 (output/'EMITTED34.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['provider','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args();emit(a.provider,a.case,a.output,a.opt)
