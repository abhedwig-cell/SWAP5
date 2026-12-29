"""Complete public cold continuations and original restart preflight refusals."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();out=a.work;record=out/'COLD_REPORT12.json';assert not record.exists();bundle=out/('macro-release06-'+a.opt)/'build006';ev=out/'macro-release06-evidence';hot=ev/'public-run';base=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-water','--build-bundle',bundle];j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),opt=a.opt,events=[],scope='Every native day in the full public481 chain is a fresh-process own cold; additional external host cold at growing/table/harvest/bare/year/second-crop boundaries, each native day20s')
 def save():record.write_text(json.dumps(j,indent=2)+'\n')
 def run(label,argv):
  started=time.monotonic()
  with (out/(label+'.stdout')).open('wb') as stdout,(out/(label+'.stderr')).open('wb') as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-started));save();assert q.returncode==0,label
 save()
 try:
  allrows=[json.loads(s) for s in (hot/'daily.jsonl').read_text().splitlines()];assert len(allrows)==481
  for start,end in [(1,2),(62,63),(116,117),(231,232),(232,233),(364,365),(365,366),(480,481)]:
   label='cold-'+str(start)+'-'+str(end);cold=ev/label;origin=hot/('accepted-day-'+str(start)+'.zip');body=origin.read_bytes();run(label,base+['--restart',origin,'--days',end,'--output',cold]);assert origin.read_bytes()==body
   report=json.loads((cold/'RESULT.json').read_text());assert report['accepted_day']==end;assert all(r['returncode']==0 and not r['censored'] and r['seconds']<=20 and r['limit_seconds']==20 and r['deadline_includes_process_creation'] for r in report['day_routes']);assert len(report['day_routes'])==end-start
   rows=[json.loads(s) for s in (cold/'daily.jsonl').read_text().splitlines()];assert rows==allrows[:end],label
   assert (cold/'daily.csv').read_bytes().splitlines()==(hot/'daily.csv').read_bytes().splitlines()[:end+1]
   for day in range(start+1,end+1):
    for name in ['native.bin','native.bin-initial.bin']:assert (cold/('day-'+str(day).zfill(4))/name).read_bytes()==(hot/('day-'+str(day).zfill(4))/name).read_bytes(),(label,day,name)
   j['events'][-1].update(complete_native_and_original_initial_history_exact=True,all_daily_native_images_exact=True);save();print('PASS',a.opt,label,flush=True)
  run('public-eight-refusals',[sys.executable,'-B',R/'tests/macro_release06/public_refusals.py','--bundle',bundle,'--checkpoint',hot/'accepted-day-2.zip','--output',ev/'preflight-refusals12'])
  refusals=json.loads((ev/'preflight-refusals12/RESULT.json').read_text());assert len(refusals['cases'])==8 and all(c['native_calls']==0 for c in refusals['cases'])
  j.update(status='ACTUAL_FULL_DAILY_NATIVE_COLD_CHAIN_SELECTED_PUBLIC_COLD_AND_EIGHT_PREFLIGHT_REFUSALS_PASS',complete_native_and_original_initial_history_exact=True)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],a.opt,flush=True)
if __name__=='__main__':main()
