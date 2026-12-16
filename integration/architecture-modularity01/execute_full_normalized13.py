"""Continue an already qualified normalized two-day prefix exactly once."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01'
sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_season13 import verify_bundle

def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--prefix',type=Path,required=True);p.add_argument('--cold-prefix',type=Path,required=True);p.add_argument('--source-controls',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args();out=a.work;meta,_=verify_bundle(a.bundle);opt=meta['build']['optimization'];report=out/'FULL_REPORT13.json';assert not report.exists();assert not(out/'full481').exists();j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),opt=opt,binding=meta['binding'],bundle=str(a.bundle),prefix=str(a.prefix),events=[])
 def save():report.write_text(json.dumps(j,indent=2)+'\n')
 def run(label,argv):
  tick=time.monotonic();row=dict(label=label,argv=list(map(str,argv)),status='RUNNING');j['events'].append(row);save()
  with(out/(label+'.stdout')).open('wb')as stdout,(out/(label+'.stderr')).open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  row.update(status='PASS'if q.returncode==0 else'ACTUAL_FAILURE_RETAINED',returncode=q.returncode,orchestration_seconds=time.monotonic()-tick);save();assert q.returncode==0,label
 save()
 try:
  source=json.loads(a.source_controls.read_text());assert source['status']=='ACTUAL_NORMALIZED_SEASON_SOURCE_AND_PACKET_REFUSALS_PASS'and len(source['cases'])==9
  for folder,status,name in [('owner-day1','ACTUAL_SEASONAL_MACRO_PROCESS_REFUSAL_FULL_ROLLBACK_INDEPENDENT_RETRY_AND_COLD_PASS','REPORT13.json'),('interface-controls','ACTUAL_OPTIONAL_SOURCE_INTERFACE_FOUR_REFUSALS_PASS','REPORT13.json'),('preflight-refusals','PUBLIC_NATIVE_AND_CUMULATIVE_HISTORY_PREFLIGHT_REFUSALS_PASS','RESULT.json')]:assert json.loads((out/folder/name).read_text())['status']==status
  initial=json.loads((a.prefix/'RESULT.json').read_text());assert initial['status']=='EXPLICIT_PREFIX_COMPLETED'and initial['accepted_day']==2 and initial['binding']==meta['binding'];cold=json.loads((a.cold_prefix/'RESULT.json').read_text());assert cold['accepted_day']==2 and cold['binding']==meta['binding']
  assert [json.loads(s)for s in(a.prefix/'daily.jsonl').read_text().splitlines()]==[json.loads(s)for s in(a.cold_prefix/'daily.jsonl').read_text().splitlines()]
  for name in ('native.bin','native.bin-initial.bin'):assert(a.prefix/'day-0002'/name).read_bytes()==(a.cold_prefix/'day-0002'/name).read_bytes()
  j['focused_gate']='ACTUAL_NORMALIZED_SOURCE_INTERFACE_REFUSAL_DAY1_ROLLBACK_TWO_DAY_ALIAS_AND_OWN_COLD_PASS';save()
  argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-phase','--full-seasons','--build-bundle',a.bundle,'--restart',a.prefix/'accepted-day-2.zip','--output',out/'full481']
  for day in (62,63,116,146,147,231,232,233,364,365,366,423,424,480,481):argv+=['--checkpoint-at',day]
  run('complete-normalized481',argv)
  run('independent481-native-mass-readback',[sys.executable,'-B',R/'tests/macro_release06/audit_public_period.py','--bundle',a.bundle,'--run',out/'full481','--prefix',a.prefix,'--output',out/'FULL_AUDIT13.json'])
  j['status']='ACTUAL_FULL481_NORMALIZED_MACRO_AND_NATIVE_MASS_READBACK_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],opt,flush=True)
if __name__=='__main__':main()
