"""Actual original-project energy, cold state and accept/discard qualification."""
from pathlib import Path
import argparse,hashlib,json,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from app.soil_energy08 import original_project as model
from app.soil_energy08.transactions import EnergyColumn
from app.soil_energy08.protocol import frames
from audit import audit
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def native(path):
 with zipfile.ZipFile(path) as z:return {k:z.read(k) for k in model.host.CHECKPOINT_FILES}

def qualification(bundle,case,forcing,out,*,resume=False):
 out.mkdir(exist_ok=resume)
 if resume:(out/'PREVIOUS_RESULT.json').write_bytes((out/'RESULT.json').read_bytes())
 result=dict(status='RUNNING',source=__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),reused_completed_application_runs=resume,events=[],whole_SWAP_energy_qualified=False,excluded_tillage_bottom9_model_and_negative_selections=0)
 def execute(folder,days,**kwargs):
  if resume and folder.exists():
   assert json.loads((folder/'BINDING.json').read_text())==model.identity(bundle,case,forcing)
   assert len((folder/'daily.jsonl').read_text().splitlines())==days-kwargs.get('restart_day',0)
   with zipfile.ZipFile(folder/f'accepted-column-1-day-{days}.zip') as z:
    m=json.loads(z.read('checkpoint.json'));assert m['binding']==model.identity(bundle,case,forcing)
    assert m['files']=={n:hashlib.sha256(z.read(n)).hexdigest() for n in model.host.CHECKPOINT_FILES}
  else:model.run(bundle,case,forcing,folder,days,**kwargs)
 def save():(out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
 def passed(name,details=True):result['events'].append(dict(name=name,result=details));save();print(name,'PASS',flush=True)
 save()
 execute(out/'full',6);passed('full_energy',audit(out/'full/original/energy08-trace.txt'))
 origin=out/'full/accepted-column-1-day-3.zip';before=H(origin)
 execute(out/'cold',6,restart=origin,restart_day=3)
 all_frames=list(frames(out/'full/original/energy08-trace.txt'))
 a=[x for x in all_frames if x[0]>=all_frames[0][0]+3-1e-8];b=list(frames(out/'cold/original/energy08-trace.txt'))
 assert a==b,'Complete actual thermal requests/results differ after cold restart'
 assert native(out/'full/accepted-column-1-day-6.zip')==native(out/'cold/accepted-column-1-day-6.zip') and H(origin)==before
 passed('cold_full_native_and_every_thermal_frame_exact',audit(out/'cold/original/energy08-trace.txt'))
 label='-resumed' if resume else ''
 column=EnergyColumn(bundle,case,forcing,out/('transaction'+label),origin=origin,day=3)
 proposal=column.prepare();first=column.pending;payload=native(first[1]);trace=list(frames(first[1].parent/'original/energy08-trace.txt'))
 assert column.day==3 and H(origin)==before and not list(column.output.glob('accepted-*.zip'))
 column.discard(proposal)
 try:column.accept(proposal)
 except ValueError:pass
 else:raise AssertionError('Discarded proposal accepted')
 retry=column.prepare();assert native(column.pending[1])==payload and list(frames(column.pending[1].parent/'original/energy08-trace.txt'))==trace
 accepted=column.accept(retry);assert native(accepted)==native(out/'full/accepted-column-1-day-4.zip')
 assert column.day==4 and H(origin)==before
 passed('prepare_discard_direct_retry_durable_accept_exact')
 # Changed forcing is refused before a child is started; restore exact bytes.
 changed=out/('changed-forcing'+label+'.dat');changed.write_bytes(forcing.read_bytes())
 identity=EnergyColumn(bundle,case,changed,out/('forcing-control'+label),origin=origin,day=3);changed.write_bytes(changed.read_bytes()+b'\n')
 try:identity.prepare()
 except ValueError:pass
 else:raise AssertionError('Changed forcing accepted')
 assert identity.attempt==0 and H(origin)==before;passed('changed_forcing_before_process_refusal')
 # Corrupted physical member keeps the original manifest: exact hash check fails.
 corrupt=out/('corrupt-native'+label+'.zip')
 with zipfile.ZipFile(origin) as old,zipfile.ZipFile(corrupt,'x') as new:
  for name in old.namelist():
   body=old.read(name)
   if name=='result.end':body=bytes([body[0]^1])+body[1:]
   new.writestr(name,body)
 try:EnergyColumn(bundle,case,forcing,out/('corrupt-control'+label),origin=corrupt,day=3)
 except ValueError:pass
 else:raise AssertionError('Corrupt native accepted')
 passed('native_corruption_refused')
 # Explicit opt-out follows actual unmodified original temperature.o.
 execute(out/'original-control',2,enabled=False)
 assert not (out/'original-control/original/energy08-trace.txt').exists()
 result['status']='PASS';result['soil_energy_qualified_for_declared_cases']=True;save();return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--forcing',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();qualification(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve())
