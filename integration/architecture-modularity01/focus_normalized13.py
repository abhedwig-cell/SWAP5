"""Execute focused real contracts before selecting the complete seasonal run."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01'
sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_season13 import verify_bundle
def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args();out=a.work;meta,_=verify_bundle(a.bundle);report=out/'FOCUSED_REPORT13.json';assert not report.exists();j=dict(status='RUNNING',binding=meta['binding'],events=[])
 def save():report.write_text(json.dumps(j,indent=2)+'\n')
 def call(label,argv):
  tick=time.monotonic()
  with(out/(label+'.stdout')).open('wb')as stdout,(out/(label+'.stderr')).open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 base=[sys.executable,'-B',R/'tools/solute/run_water.py'];helper=[sys.executable,'-B']
 save()
 try:
  call('source-controls',helper+[D/'source_controls13.py','--bundle',a.bundle,'--input',a.input,'--output',out/'source-controls'])
  call('interface-controls',helper+[D/'interface_controls13.py','--bundle',a.bundle,'--output',out/'interface-controls'])
  hot=out/'pilot-two-days';cold=out/'pilot-cold-one-two'
  if hot.exists():
   old=json.loads((hot/'RESULT.json').read_text());assert old['status']=='EXPLICIT_PREFIX_COMPLETED'and old['accepted_day']==2 and old['binding']==meta['binding'];j['existing_complete_prefix_used_without_model_replay']=str(hot);save()
  else:call('pilot-two-days',base+['--macro-v5-crop-project','--full-seasons','--build-bundle',a.bundle,'--output',hot,'--days',2,'--checkpoint-at',1,'--checkpoint-at',2])
  call('pilot-alias-cold',base+['--macro-v5-crop-phase','--full-seasons','--build-bundle',a.bundle,'--restart',hot/'accepted-day-1.zip','--days',2,'--output',cold])
  assert [json.loads(s)for s in(hot/'daily.jsonl').read_text().splitlines()]==[json.loads(s)for s in(cold/'daily.jsonl').read_text().splitlines()]
  for name in ('native.bin','native.bin-initial.bin'):assert(hot/'day-0002'/name).read_bytes()==(cold/'day-0002'/name).read_bytes()
  call('day1-actual-rollback',helper+[D/'probe_normalized13.py','--bundle',a.bundle,'--origin',hot/'day-0001/native.bin','--day',1,'--output',out/'owner-day1'])
  call('eight-checkpoint-refusals',helper+[D/'refuse_normalized13.py','--bundle',a.bundle,'--checkpoint',hot/'accepted-day-2.zip','--output',out/'preflight-refusals'])
  j.update(status='ACTUAL_NORMALIZED_SOURCE_INTERFACE_REFUSAL_DAY1_ROLLBACK_TWO_DAY_ALIAS_AND_OWN_COLD_PASS',complete_original_history_cold_exact=True,all_daily_native_bytes_cold_exact=True)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],flush=True)
if __name__=='__main__':main()
