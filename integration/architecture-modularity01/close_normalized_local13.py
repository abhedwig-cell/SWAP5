"""Wait for the existing full run, then execute only its remaining owned gates."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01'
def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--prefix',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--reference-root',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args();out=a.work;report=out/'LOCAL_CLOSE13.json';assert not report.exists();j=dict(status='WAITING_FOR_EXISTING_FULL_RUN',events=[],no_duplicate_full_model_run=True)
 def save():report.write_text(json.dumps(j,indent=2)+'\n')
 def call(label,name,*args):
  argv=[sys.executable,'-B',D/name,*args];tick=time.monotonic()
  with(out/(label+'.stdout')).open('wb')as stdout,(out/(label+'.stderr')).open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 save()
 try:
  while True:
   full=json.loads((out/'FULL_REPORT13.json').read_text())
   if full['status']!='RUNNING':break
   time.sleep(10)
  assert full['status']=='ACTUAL_FULL481_NORMALIZED_MACRO_AND_NATIVE_MASS_READBACK_PASS',full['status'];j['status']='RUNNING_REMAINING_GATES';save()
  for folder,status,script,args in [
    ('bounded-current-preservation','ACTUAL_CURRENT_BOUNDED_ZERO10_CROP09_V2_AND_PHASE11_OWNERS_PASS','preserve_bounded13.py',['--bundle',a.bundle,'--input',a.input.parent/'crop1.json','--reference',a.input.parent/'strict-reference-input/native-input']),
    ('original-seam-preservation','ACTUAL_STRICT_ORIGINAL_OPTIONAL_ARGUMENTS_ABSENT_TWO_DAYS_NATIVE_EXACT_PASS','preserve_original13.py',['--normalized-bundle',a.bundle,'--input',a.input.parent/'original','--reference-root',a.reference_root])]:
   target=out/folder
   if target.exists():assert json.loads((target/'REPORT13.json').read_text())['status']==status
   else:call(folder,script,*args,'--output',target)
  for day in(63,116,231,366,428,480):call('season-owner-'+str(day),'probe_normalized13.py','--bundle',a.bundle,'--origin',out/'full481'/f'day-{day:04d}'/'native.bin','--day',day,'--output',out/('owner-day'+str(day)))
  call('external-knot-harvest-colds','cold_normalized13.py','--bundle',a.bundle,'--prefix',a.prefix,'--work',out)
  call('full-normalized-independent-audit','audit_normalized13.py','--bundle',a.bundle,'--prefix',a.prefix,'--work',out,'--reference-root',a.reference_root,'--output',out/'AUDIT13.json')
  j['status']='ACTUAL_LOCAL_NORMALIZED_SEASONS_ALL_SELECTED_GATES_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],flush=True)
if __name__=='__main__':main()
