"""Fresh host qualification of the compact thermal owner, bounded original calls."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser()
 for name in ('provider','work'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();a.work.mkdir()
 j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),opt=a.opt,events=[],scope='Original Grass numerical heat, complete first annual366 plus independent boundary369 and active150 refusal. No five-year, macro, microscopic-root, active-N, field-validity or thread-safety promotion.')
 def save():(a.work/'PLATFORM14.json').write_text(json.dumps(j,indent=2)+'\n')
 def run(label,argv):
  tick=time.monotonic();row=dict(label=label,argv=list(map(str,argv)),status='RUNNING');j['events'].append(row);save()
  with(a.work/(label+'.stdout')).open('wb')as so,(a.work/(label+'.stderr')).open('wb')as se:
   q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,timeout=300,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
  row.update(returncode=q.returncode,seconds=time.monotonic()-tick,status='PASS'if q.returncode==0 else'ACTUAL_FAILURE_RETAINED');save();assert q.returncode==0,label
 def script(label,name,*args):run(label,[sys.executable,'-B',D/name,*args])
 provider=a.provider;case=provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth';bundle=a.work/'compact-bundle'
 common=['--provider',provider,'--bundle',bundle,'--case',case]
 def build(label,path,policy):
  run(label,[sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',case,'--original-output','--private-state-policy',policy,'--reference-work',provider,'--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-only','--output',path])
 save()
 try:
  script('unchanged-default-emission','verify_compact_emission14.py','--provider',provider,'--case',case,'--opt',a.opt,'--output',a.work/'emission')
  build('compact-build',bundle,'compact-module-state-v1')
  script('public-own-cold','compact_continuation14.py',*common,'--opt',a.opt,'--output',a.work/'focused')
  script('context-population','compact_heat_probe14.py',*common,'--population',100000,'--output',a.work/'population')
  script('annual-dirty-restore','native_season_witness11.py',*common,'--first',0,'--last',366,'--compact-daily-restore','--output',a.work/'annual')
  script('public-annual','observe_season11.py','--provider',provider,'--bundle',bundle,'--opt',a.opt,'--compact','--output',a.work/'public-annual')
  script('cold-boundary','native_season_witness11.py',*common,'--first',366,'--last',369,'--origin',a.work/'public-annual/actual/accepted-column-1-day-366.zip','--compact-daily-restore','--output',a.work/'cold-boundary')
  script('active-prefix','observe_season11.py','--provider',provider,'--bundle',bundle,'--opt',a.opt,'--compact','--days',150,'--output',a.work/'active-prefix')
  script('public-discard-retry','external_season11.py',*common,'--origin',a.work/'active-prefix/actual/accepted-column-1-day-150.zip','--trajectory',a.work/'public-annual/actual/daily.jsonl','--day',150,'--compact','--output',a.work/'public-discard')
  script('real-engine-refusal','probe_private_owner10.py',*common,'--day',150,'--compact','--output',a.work/'owner-refusal')
  reference=a.work/'full-private-reference-bundle';build('full-reference-build',reference,'original-private-crop-root-heat-v1')
  script('full-reference-continuation','native_season_witness11.py','--provider',provider,'--bundle',reference,'--case',case,'--first',0,'--last',369,'--output',a.work/'full-reference')
  physical=json.loads((a.work/'full-reference/SEASON_ROWS.json').read_bytes());water=[json.loads(s)for s in(a.work/'full-reference/WATER_ROWS.jsonl').read_text().splitlines()]
  for name,first,last in [('annual',0,366),('cold-boundary',366,369)]:
   actual=json.loads((a.work/name/'SEASON_ROWS.json').read_bytes());assert actual['grid_cm']==physical['grid_cm'];assert actual['rows']==physical['rows'][first:last]
   assert [json.loads(s)for s in(a.work/name/'WATER_ROWS.jsonl').read_text().splitlines()]==water[first:last]
  j.update(status='ACTUAL_COMPACT_ANNUAL_COLD_ROLLBACK_REFERENCE_AND_MEMORY_PASS',daily_physical_and_water_exact=True,reference_days=369,candidate_witness_days=369,candidate_public_days=366+150+3+1+2,thread_safety_claim=False)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
