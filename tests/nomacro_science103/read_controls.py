"""Affected root interface attacks against independently read original results; zero model runs."""
import argparse,copy,json,struct,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science102.read_controls import emit
from tests.nomacro_science103.read_application import physical,crop_native
from app.soil_energy08.protocol import frames
def controls(first,case,out):
 assert out.is_dir() and not any(out.iterdir());full=first/'full';trace=full/'original/energy08-trace.txt';before=H(trace.read_bytes());rows=list(frames(trace));daily=full/'daily.jsonl';physical(trace,case,daily);refused=[]
 def bad(name,action):
  try:action()
  except (AssertionError,ValueError) as e:refused.append(dict(name=name,status='REFUSED',exception=type(e).__name__,reason=str(e)))
  else:raise AssertionError(('Accepted forged root interface observation',name))
 for name in ['omitted-root-export','reversed-root-export','root-export-wrong-units']:
  changed=copy.deepcopy(rows);c=changed[0][2];i=max(range(34),key=lambda i:c['water_out'][i]);assert c['water_out'][i]>0
  if name=='omitted-root-export':c['water_out'][i]=0.
  elif name=='reversed-root-export':c['water_out'][i]*=-1
  else:c['water_out'][i]*=10
  path=out/(name+'.txt');emit(path,changed);bad(name,lambda:physical(path,case,daily))
 changed=[json.loads(line) for line in daily.read_text().splitlines()];changed[0]['external_flux_cm'][9]+=1e-8;path=out/'wrong-original-daily-root-receipt.jsonl';path.write_text(''.join(json.dumps(q)+'\n' for q in changed));bad('wrong-original-daily-root-receipt',lambda:physical(trace,case,path))
 with zipfile.ZipFile(full/'accepted-column-1-day-1.zip') as z:native=z.read('result.end')
 q=crop_native(native);offsets=[];pos=0
 while pos<len(native):offsets.append(pos+4);n=struct.unpack_from('<i',native,pos)[0];pos+=n+8
 for name,field,kind,value in [('zero-native-LAI','LAI','d',0.),('foreign-native-crop-type','CROPTYPE','i',1)]:
  changed=bytearray(native);struct.pack_into('<'+kind,changed,offsets[q['field_record_indices'][field]],value);path=out/(name+'.end');path.write_bytes(changed);bad(name,lambda:crop_native(path.read_bytes()))
 assert len(refused)==6 and H(trace.read_bytes())==before;r=dict(status='ROOT103_SIX_AFFECTED_ROOT_EXPORT_UNITS_ORIGINAL_RECEIPT_AND_NATIVE_CROP_CONTROLS_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_trace_sha256=before,positive_full_physical_and_native_read=True,count=6,refused=refused,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False);(out/'CONTROLS103.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--first',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();controls(a.first.resolve(),a.case.resolve(),a.output.resolve())
