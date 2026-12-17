"""Selected actual full-season joint checkpoints, external cold and real refusal."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_biology14 import verify_bundle,joint_checkpoint
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--prefix',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--original-tsum-bundle',type=Path);p.add_argument('--original-tsum-audit',type=Path);p.add_argument('--current-prefix',type=Path);p.add_argument('--equivalent-clock-bundle',type=Path);p.add_argument('--original-clock-audit',type=Path);p.add_argument('--original-tsum-materialized-build',type=Path);p.add_argument('--original-tsum-archive',type=Path);p.add_argument('--original-tsum-receipt',type=Path);a=p.parse_args();a.output.mkdir();meta,_=verify_bundle(a.bundle);mode='wofost'if meta['project']['mode']==1 else'tsum';rows=[json.loads(s)for s in(a.run/'daily.jsonl').read_text().splitlines()];assert len(rows)==481
 with zipfile.ZipFile(a.run/'latest-accepted.zip')as z:base=json.loads(z.read('record.json'));assert base['rows']==rows
 selected={57,58,96,97,185,186,231,232,246,273,274,364,365,366,427,480};control_days={57,96,185,366,427};phenology=[]
 for day,(before,after)in enumerate(zip(rows,rows[1:]),2):
  astate=before['biology'];bstate=after['biology']
  if astate['crop']!=bstate['crop']:continue
  for name,knot in(('anthesis',1.),('maturity',2.)):
   if astate['dvs']<knot<=bstate['dvs']:
    selected.update(d for d in(day-1,day)if 0<d<481);control_days.add(day-1);phenology.append(dict(crop=astate['crop'],event=name,day=day))
 # Extra external host cold at first/middle/last actual source-table crossing
 # per crop; every other knot already crosses a fresh native process daily.
 import struct
 from oracle_normalized13 import packet
 crossings=[]
 for ci in(1,2):
  _,_,tables=packet((a.bundle/'input/native-input'/f'crop-{ci}.bin').read_bytes());group=[]
  for knot in sorted({x for table in(tables[0],tables[2])for x,_ in table}):
   for day,(before,after)in enumerate(zip(rows,rows[1:]),2):
    if before['biology']['crop']==after['biology']['crop']==ci and before['biology']['dvs']<knot<=after['biology']['dvs']:group.append(dict(crop=ci,source_knot=knot,day=day));break
  group.sort(key=lambda r:r['day']);crossings+=group
  if group:
   for point in(group[0],group[len(group)//2],group[-1]):selected.update(d for d in(point['day']-1,point['day'])if 0<d<481)
 j=dict(status='RUNNING',events=[],selection='Deterministic actual anthesis/maturity and first/middle/last source crossings, plus fixed harvest/bare/rotation contexts; no favorable refusal outcome used for selection.',phenology=phenology,source_crossings=crossings,selected_days=sorted(selected))
 def save():(a.output/'LATE14.json').write_text(json.dumps(j,indent=2)+'\n')
 def folder(day):
  from trajectory14 import folder as actual_folder
  return actual_folder(a.prefix,a.run,day)
 def run(label,start,origin,diagnostic=''):
  out=a.output/label;argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--macro-biology',mode,'--build-bundle',a.bundle,'--restart',origin,'--days',str(start+1),'--output',out]
  if diagnostic:argv+=['--diagnostic',diagnostic]
  tick=time.monotonic()
  with(a.output/(label+'.stdout')).open('wb')as so,(a.output/(label+'.stderr')).open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
  event=dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick);j['events'].append(event);save();return out,event
 save()
 try:
  if a.equivalent_clock_bundle:
   from coherent_actor14 import verify_equivalent
   old,proof=verify_equivalent(a.equivalent_clock_bundle,a.bundle);assert mode=='wofost'and a.current_prefix and a.original_clock_audit and base['binding']==old['binding']
   audited=json.loads(a.original_clock_audit.read_bytes());assert audited['status']=='ACTUAL_FULL_JOINT_NATIVE_WEATHER_PHENOLOGY_ROOT_MASS_AUDIT_PASS'and audited['days']==481 and audited['original_actor_authority']['original_actor']['actual_binding']==old['binding']
   assert(a.prefix/'daily.jsonl').read_bytes()==(a.current_prefix/'daily.jsonl').read_bytes()
   for day in(1,2):
    for name in('native.bin','native.bin-initial.bin','native.bin-crop.bin','native.bin-crop-initial.bin'):assert(a.prefix/f'day-{day:04d}'/name).read_bytes()==(a.current_prefix/f'day-{day:04d}'/name).read_bytes()
   j['explicit_exact_execution_image_test_bridge']=proof
  elif a.original_tsum_bundle:
   from tsum_adapter_compat14 import verify_compat
   assert a.original_tsum_audit and a.current_prefix
   j['explicit_source_compatibility']=verify_compat(a.original_tsum_bundle,a.bundle,a.prefix,a.current_prefix,a.run,a.original_tsum_audit,a.original_tsum_materialized_build,a.original_tsum_archive,a.original_tsum_receipt)
  else:assert base['binding']==meta['binding']and not a.original_tsum_audit and not a.current_prefix
  for start in sorted(selected):
   selected_rows=rows[:start];tin=tout=0.
   for row in selected_rows:tin+=row['in_cm'];tout+=row['out_cm']
   record=dict(base,binding=meta['binding'],day=start,rows=selected_rows,total_in_cm=tin,total_out_cm=tout);origin=a.output/f'origin-{start}.zip';joint_checkpoint(origin,folder(start)/'native.bin',folder(start)/'native.bin-crop.bin',record);origin_hash=H(origin.read_bytes())
   cold,event=run(f'cold-{start}',start,origin);assert event['returncode']==0 and H(origin.read_bytes())==origin_hash
   assert[json.loads(s)for s in(cold/'daily.jsonl').read_text().splitlines()]==rows[:start+1]
   for name in('native.bin','native.bin-initial.bin','native.bin-crop.bin','native.bin-crop-initial.bin'):assert(cold/f'day-{start+1:04d}'/name).read_bytes()==(folder(start+1)/name).read_bytes()
   event['joint_native_and_entire_history_exact']=True;save()
   # Both active phases plus second occurrence. Inactive crop has no event to refuse.
   if start not in control_days or not rows[start-1]['biology']['active']:continue
   for diagnostic in('reject-solver','reject-crop'):
    refused,event=run(f'{diagnostic}-{start}',start,origin,diagnostic);v=json.loads((refused/'RESULT.json').read_bytes());assert event['returncode']!=0 and v['status']=='NATIVE_REFUSED'and v['accepted_day']==start
    work=refused/f'day-{start+1:04d}';text=(work/'stdout').read_text();assert 'BIOLOGY14_ROLLBACK'in text
    intervals=[line.split()for line in text.splitlines()if line.strip().startswith('PROJECT_INTERVAL')];assert intervals and sum(int(x[5])for x in intervals)>0
    receipt=json.loads((work/'NATIVE_EXECUTION14.json').read_bytes());assert not receipt['censored']and receipt['seconds']<=receipt['limit_seconds']==20
    event['actual_headcalc_calls_before_refusal']=sum(int(x[5])for x in intervals)
    assert(work/'native.bin-retained.bin').read_bytes()==(folder(start)/'native.bin').read_bytes();assert(work/'native.bin-crop-retained.bin').read_bytes()==(folder(start)/'native.bin-crop.bin').read_bytes();assert not(work/'native.bin').exists()
    retry,e=run(f'retry-{diagnostic}-{start}',start,refused/'latest-accepted.zip');assert e['returncode']==0
    for name in('native.bin','native.bin-crop.bin'):assert(retry/f'day-{start+1:04d}'/name).read_bytes()==(folder(start+1)/name).read_bytes()
    event['full_joint_origin_retained_and_independent_retry_exact']=True;save()
  j.update(status='ACTUAL_LATE_JOINT_COLD_REFUSAL_FULL_ROLLBACK_RETRY_PASS',selected_days=sorted(selected))
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
