"""Independent full-season coverage, source recurrence, native/cold and refusal readback."""
import argparse,hashlib,json,math,sys,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'));p.add_argument('--output',type=Path,required=True);p.add_argument('--reference-cache',type=Path);a=p.parse_args();assert not a.output.exists();j=dict(status='RUNNING',contexts={},scope='Original registered481day v5 water, two source-prescribed IDEV1 seasons; not normalized-project seasonal mapping, heat/chemistry or historical4.3.1 equivalence')
 def save():a.output.write_text(json.dumps(j,indent=2)+'\n')
 sys.path.insert(0,str(R/'tests/macro_table12'));from oracle import packet,interpolate
 save();states={}
 try:
  for opt in ((a.opt,) if a.opt else ('O0','O2')):
   root=a.work/('arch-mod12-macro-'+opt);hot=root/'macro-release06-evidence/public-run';bundle=root/('macro-release06-'+opt)/'build006';result=json.loads((hot/'RESULT.json').read_text());audit=json.loads((root/'FULL_AUDIT12.json').read_text());assert result['status']=='FULL_ORIGINAL_PERIOD_COMPLETED' and result['accepted_day']==481 and audit['complete']
   rows=[json.loads(s) for s in (hot/'daily.jsonl').read_text().splitlines()];assert len(rows)==481;states[opt]=rows;assert len(result['day_routes'])==481 and all(r['returncode']==0 and not r['censored'] and r['seconds']<=20 and r['limit_seconds']==20 and r['deadline_includes_process_creation'] for r in result['day_routes'])
   stages={};views={}
   for index,cycle in [(1,232),(2,116)]:
    h,v,tables=packet((bundle/('input/native-input/crop-'+str(index)+'.bin')).read_bytes());assert h[0]==cycle;values=[0.0]
    for _ in range(cycle):values.append(min(values[-1]+2/cycle,2.0))
    stages[index]=values;views[index]=dict(header=h,scalars=v,tables=tables)
   sources=[];calendar=[];harvests=[]
   for day in range(1,482):
    folder=hot/('day-'+str(day).zfill(4));text=(folder/'stdout').read_text();day_sources=[]
    for line in text.splitlines():
     words=line.split()
     if not words:continue
     if words[0]=='PROJECT_HARVEST':harvests.append(int(float(words[1])));continue
     if words[0]!='PROJECT_SOURCE':continue
     assert len(words)==10,words;time=float(words[1]);active=words[2]=='T';index=int(words[3]);age=int(words[4]);stage=float(words[5]);et,rate,start,end=map(float,words[6:]);assert all(math.isfinite(x) for x in [time,stage,et,rate,start,end]);assert day-1<=time<day and start<=time<end<=day
     expected_index=1 if time<232 else 0 if time<365 else 2;expected_age=int(math.floor(time)) if expected_index==1 else int(math.floor(time))-365 if expected_index==2 else 0
     assert active==(expected_index!=0) and index==expected_index and age==expected_age,(day,words)
     expected_stage=stages[index][age] if active else 0.0;assert stage==expected_stage,(day,stage,expected_stage)
     day_sources.append((index,age,stage));sources.append(dict(day=day,time=time,index=index,age=age,stage=stage,et_mm=et,rain_rate_cm=rate))
    assert day_sources,('Missing actual source phase',day)
    expected=1 if day<=232 else 0 if day<=365 else 2;assert {x[0] for x in day_sources}=={expected}
    if expected:
     stage=day_sources[0][2];view=views[expected];lai=interpolate(view['tables'][1],stage);rd=min(interpolate(view['tables'][2],stage),view['scalars'][0]);assert lai>=0 and rd>0
    else:lai=0;rd=0
    calendar.append(dict(day=day,crop=expected,age=day_sources[0][1],stage=day_sources[0][2],source_LAI=lai,source_root_depth_cm=rd))
    if a.reference_cache:
     original=a.reference_cache/'original-Windows-full'/opt/('day-'+str(day).zfill(4)+'.bin');assert original.read_bytes()==(folder/'native.bin').read_bytes(),(opt,day,'Original archival Windows native differs')
   assert harvests==[232,481];assert [sum(r['crop']==i for r in calendar)for i in [1,0,2]]==[232,133,116]
   cold=json.loads((root/'COLD_REPORT12.json').read_text());assert cold['status']=='ACTUAL_FULL_DAILY_NATIVE_COLD_CHAIN_SELECTED_PUBLIC_COLD_AND_EIGHT_PREFLIGHT_REFUSALS_PASS';assert len(cold['events'])==9
   owners=[]
   for day in (1,116,366,480):
    path=root/('owner-day'+str(day))
    if day==1 and not path.exists():path=root/'pilot-owner-day1'
    r=json.loads((path/'REPORT12.json').read_text());assert r['status']=='ACTUAL_SEASONAL_MACRO_PROCESS_REFUSAL_FULL_ROLLBACK_INDEPENDENT_RETRY_AND_COLD_PASS';assert r['rejection_headcalc_calls']>0;assert all(e['returncode']==0 and not e['censored'] and e['seconds']<=e['limit_seconds']==20 for e in r['events']);assert (path/'retry.bin-rejected.bin').read_bytes()==(path/'retry.bin-initial.bin').read_bytes();assert (path/'retry.bin').read_bytes()==(path/'direct.bin').read_bytes();assert (path/'cold-half.bin').read_bytes()==(path/'two-half.bin').read_bytes();owners.append(dict(day=day,actual_accepted_root_cm=r['accepted_root_amount_cm'],actual_rejection_work=r['rejection_headcalc_calls'],all_native_exact=True))
   assert any(r['actual_accepted_root_cm']>0 for r in owners if r['day']<232);assert any(r['actual_accepted_root_cm']>0 for r in owners if r['day']>=365)
   for start,end in [(0,232),(232,365),(365,481)]:
    segment=rows[start:end];assert any(abs(r['components_cm'][7])>0 for r in segment),('No active macro surface flux',start,end)
   assert any(abs(r['components_cm'][2])>0 for r in rows) and any(abs(r['components_cm'][3])>0 for r in rows)
   (root/'SEASON_CALENDAR12.json').write_text(json.dumps(calendar,indent=2)+'\n')
   j['contexts'][opt]=dict(days=481,first_active_crop_days=232,bare_days=133,second_active_crop_days=116,actual_harvests=harvests,actual_source_windows=len(sources),all_source_crop_recurrence_exact=True,all_daily_native_cold_imports_exact=True,selected_public_host_cold_exact=True,source_table_LAI_and_root_calendar='SEASON_CALENDAR12.json; independent source-table reconstruction, not additional hydraulic solves',owners=owners,max_cumulative_mass_cm=audit['maximum_original_initial_residual_cm'],max_daily_mass_cm=audit['maximum_daily_residual_cm'],max_native_day_seconds=max(r['seconds']for r in result['day_routes']),original_Windows_native_exact=True if a.reference_cache else None);save()
  if not a.opt:assert states['O0']==states['O2'],'Same-host full native/physical daily records differ';j['same_host_O0_O2_full_daily_native_exact']=True
  j['status']='ACTUAL_FULL_ACTIVE_MACRO_SEASONS_SOURCE_NATIVE_MASS_ROLLBACK_COLD_AUDIT_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],flush=True)
if __name__=='__main__':main()
