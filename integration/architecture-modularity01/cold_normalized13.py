"""Additional external-host cold across source knots and calendar boundaries."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_season13 import verify_bundle
from macro_project import checkpoint
from oracle_normalized13 import views
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--prefix',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args();out=a.work;meta,_=verify_bundle(a.bundle);hot=out/'full481';r=json.loads((hot/'RESULT.json').read_text());assert r['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'and r['accepted_day']==481;report=out/'COLD_REPORT13.json';assert not report.exists();calendar,knots=views(a.bundle,meta);ranges={(231,233),(364,366),(480,481)}
 for ci in (1,2):
  group=[x for x in knots if x['crop']==ci]
  for k in (group[0],group[len(group)//2],group[-1]):ranges.add((k['cold_start'],k['cold_end']))
 j=dict(status='RUNNING',all_native_days_already_fresh_process_own_cold=481,all_source_knots=knots,selected_external_host_ranges=sorted(ranges),selection='First/middle/last actual source knot per crop plus harvest/bare/year/rotation. Every other knot already has exact daily native cold in complete own chain.',events=[])
 def save():report.write_text(json.dumps(j,indent=2)+'\n')
 save()
 try:
  rows=[json.loads(s)for s in(hot/'daily.jsonl').read_text().splitlines()];assert len(rows)==481
  with zipfile.ZipFile(hot/'latest-accepted.zip')as z:record=json.loads(z.read('record.json'));assert record['rows']==rows
  inputs=out/'external-cold-inputs';inputs.mkdir()
  for start,end in sorted(ranges):
   source=(a.prefix if start<=2 else hot)/f'day-{start:04d}'/'native.bin';selected=rows[:start];ins=outs=0.0
   for row in selected:ins+=row['in_cm'];outs+=row['out_cm']
   own=dict(record,day=start,rows=selected,total_in_cm=ins,total_out_cm=outs);own.pop('native_sha256',None);capsule=inputs/f'accepted-day-{start}.zip';checkpoint(capsule,source,own);before=H(capsule.read_bytes());target=out/f'external-cold-{start}-{end}';argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--build-bundle',a.bundle,'--restart',capsule,'--days',end,'--output',target];tick=time.monotonic()
   with(out/f'external-cold-{start}-{end}.stdout').open('wb')as stdout,(out/f'external-cold-{start}-{end}.stderr').open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
   event=dict(start=start,end=end,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick,input_capsule_sha256=before,input_native_sha256=H(source.read_bytes()),capsule_origin='Actual complete own normalized native and accepted original-initial history; no borrowed strict-project seed.');j['events'].append(event);save();assert q.returncode==0 and H(capsule.read_bytes())==before
   cold=json.loads((target/'RESULT.json').read_text());assert cold['accepted_day']==end and len(cold['day_routes'])==end-start;assert all(x['returncode']==0 and not x['censored']and x['seconds']<=x['limit_seconds']==20 and x['deadline_includes_process_creation']for x in cold['day_routes']);assert[json.loads(s)for s in(target/'daily.jsonl').read_text().splitlines()]==rows[:end]
   for day in range(start+1,end+1):
    for name in ('native.bin','native.bin-initial.bin'):assert(target/f'day-{day:04d}'/name).read_bytes()==(hot/f'day-{day:04d}'/name).read_bytes()
   event.update(all_own_native_bytes_and_original_initial_history_exact=True,all_daily_native20s_pass=True);save();print('COLD_PASS',start,end,flush=True)
  j['status']='ACTUAL_NORMALIZED_COMPLETE_NATIVE_COLD_AND_SELECTED_EXTERNAL_KNOT_HARVEST_ROTATION_COLD_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],flush=True)
if __name__=='__main__':main()
