"""Fresh actual four-day source emission and guarded caloric/native adaptation."""
import argparse,hashlib,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host,experimental_project
from tests.nomacro_energy28 import render as old
from tests.nomacro_energy17.emit import hydraulic
from tests.nomacro_energy29 import render as contact
from tests.nomacro_energy30 import render
from time_event_closure import source as event_source,metadata as event_metadata
H=lambda b:hashlib.sha256(b).hexdigest()
def emit(provider,case,output,opt='O0'):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 selected=experimental_project.switches((case/'swap.swp').read_text(encoding='cp1252'))
 required=dict(SWSNOW=1,SWCROP=0,SWETR=1,SWDIVIDE=0,SWCFBS=0,SWMACRO=0,SWTILL=0,SWFROST=0,SWSOLU=0,SWHEA=1,SWCALT=2,SWTOPBHEA=1,SWBOTBHEA=1,SWSUBLIM=0)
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
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('provider','case','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args();emit(a.provider,a.case,a.output,a.opt)
