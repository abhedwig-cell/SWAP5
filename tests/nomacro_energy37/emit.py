"""Fresh actual four-day source emission and guarded caloric/native adaptation."""
import argparse,hashlib,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host,experimental_project
from tests.nomacro_energy28 import render as old
from app.soil_energy17.render import hydraulic
from tests.nomacro_energy29 import render as contact
from tests.nomacro_energy30 import render
from time_event_closure import source as event_source,metadata as event_metadata
H=lambda b:hashlib.sha256(b).hexdigest()
def base_emit(provider,case,output,opt='O0'):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 selected=experimental_project.switches((case/'swap.swp').read_text(encoding='cp1252'))
 required=dict(SWMETDETAIL=0,SWSNOW=1,SWCROP=0,SWETR=1,SWDIVIDE=0,SWCFBS=0,SWMACRO=0,SWTILL=0,SWFROST=0,SWSOLU=0,SWHEA=1,SWCALT=2,SWTOPBHEA=1,SWBOTBHEA=2,SWSUBLIM=0)
 assert all(selected.get(k,0)==v for k,v in required.items())
 assert not output.exists();output.mkdir()
 project=experimental_project.load(case,original_output=True)
 result=daily_host.build(provider,output,budget_retry=True,runtime_checkpoint=True,kernel_opt=opt,donor_opt=opt,project=project,source_only=True)
 assert result['compiler_executions']==result['model_executions']==0
 changes={}
 for name,method in [('swap',old.swap),('swap_main',old.main),('macropore',old.native),('headcalc',hydraulic)]:
  path=output/(name+'.f90');b,proof=method(path.read_bytes());b=render.from28(b);path.write_bytes(b);changes[name]=proof
 b,p28=old.temperature((ROOT/'app/soil_energy08/original_temperature.f90').read_bytes());b,p29=contact.temperature(b);b=render.owner(b)
 (output/'original_temperature30.f90').write_bytes(b);changes['temperature']=dict(original_E28_inverse=p28,contact_E29_inverse=p29,explicit_namespace='28 then29 then30, no changed old equations')
 (output/'hybrid_step_budget.f90').write_bytes((ROOT/'app/hybrid_water/hybrid_step_budget.f90').read_bytes())
 clock=(provider/'build/swap-selected/timecontrol.f90').read_bytes();(output/'timecontrol.f90').write_bytes(event_source(clock));changes['timecontrol']=event_metadata(clock)
 (output/'TRANSFORMATIONS.json').write_text(json.dumps(changes,indent=2)+'\n')
 result.update(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),input_inventory=dict(experimental_project.inventory(case)),generated_closure={p.name:H(p.read_bytes().replace(b'\r\n',b'\n')) for p in output.glob('*.f90')},compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 (output/'EMITTED.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ('actual_source','compiler_executions','model_executions','excluded_pair_actual_selections')}));return result

from tests.nomacro_energy28.render import transform

def emit(provider,case,output,opt='O0'):
 before=base_emit(provider,case,output,opt);(output/'ORIGINAL_E30_EMITTED.json').write_text(json.dumps(before,indent=2)+'\n')
 changes={}
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature30.f90']:
  p=output/name;b=p.read_bytes();s=b.replace(b'mod_original_snow_energy30',b'mod_open_snow_energy37')
  for function in ['snow','finish','pending_native_probe','seed','native','precheck_native','step','contact']:
   s=s.replace((function+'30').encode(),(function+'37').encode())
  s=s.replace(b'S5EW3001',b'S5EW3701').replace(b'ENERGY30_',b'ENERGY37_')
  edits=[]
  if name=='swap.f90':
   edits=[('only:snow37,finish37,pending_native_probe37','only:snow37,route37,finish37,pending_native_probe37',1),
    ('!     calculate reduction for conductivities for frozen conditions',
     '      if(swsnow==1)call route37()\n\n!     calculate reduction for conductivities for frozen conditions',1)]
   s,proof=transform(s,edits)
  elif name=='original_temperature30.f90':
   edits=[('only:step37,contact37','only:step37,contact37,top_donor37',1),
    ('ENERGY37_ORIGINAL_DAY_SNOW_SOIL_V1','ENERGY37_OPEN_PHASE_WARM_SOIL_V1',1),
    (' r%water_boundary_t=donor_t(1:2);r%gas_boundary_t=donor_t(6);r%gas_source_t=donor_t(6)',
     ' r%water_boundary_t=donor_t(1:2);r%gas_boundary_t=donor_t(6);r%gas_source_t=donor_t(6)\n r%water_boundary_t(1)=top_donor37()',1)]
   edits.extend([('only:step37,contact37,top_donor37','only:step37,contact37,top_donor37,solve37',1),
    ('r%contact=[contact37(dt),0d0];r%contact_t=[0d0,tebot]','r%contact=[0d0,0d0];r%contact_t=[0d0,tebot]',1),
    (' else\n  call trial_soil_energy08(r,result)\n end if',' else\n  call solve37(r,result,dt)\n end if',1)])
   edits.append(('if(surface_enabled.or.swtopbhea/=1.or.swbotbhea/=1.or.boundary_mode/=0)then',
    'if(surface_enabled.or.swtopbhea/=1.or.swbotbhea/=2.or.boundary_mode/=0)then',1))
   s,proof=transform(s,edits)
  else:proof=dict(complete_namespace_change_only=True)
  target=output/name.replace('original_temperature30','original_temperature37')
  if target!=p:p.unlink() # One owned just-generated source, replaced by named new caller.
  target.write_bytes(s);changes[name]=dict(original_sha256=H(b),new_sha256=H(s),additional_checked_edits=proof)
 result=dict(before,actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),generated_closure={p.name:H(p.read_bytes().replace(b'\r\n',b'\n')) for p in output.glob('*.f90')},explicit_new_model='open-phase-original-water-warm-soil-energy37-v1',new_caller_changes=changes,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 (output/'EMITTED37.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['provider','case','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args();emit(a.provider,a.case,a.output,a.opt)
