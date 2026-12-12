"""Final actual two-day hot window versus the completed final-day cold route."""
import argparse,json,math,struct,subprocess
from pathlib import Path
from run import command,sha
from certified_original_period import Inventory,rows

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--short-lookback',action='store_true',help='Prepare actual479.998owner, then live .002day lookback across480plus final day; each process still20seconds')
 p.add_argument('--prepared-prefix',type=Path,help='Reuse genuinely completed preparation after an observer-only failure; never repeat its model route')
 for key in ('prefix','period','initial','result-dir'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();prefix=json.loads(a.prefix.read_text());period=json.loads(a.period.read_text())
 assert prefix['complete']and period['complete']and period['full_inclusive_period_pass']and period['final_endpoint_days']==481
 assert period['prefix_receipt_sha256']==sha(a.prefix)and period['initial_receipt_sha256']==sha(a.initial)
 pair=period['days'][-2:];assert [x['day']for x in pair]==[479,480]and all(x['complete']for x in pair)
 for item in pair:assert sha(item['receipt_path'])==item['receipt_sha256']
 argv=list(pair[0]['run']['argv']);assert len(argv)==34 and argv[33]=='wall-native'and argv[26]=='479'
 assert sha(argv[0])==prefix['executable_sha256']and period['parameter_id']==509801
 origin=Path(argv[5]);assert sha(origin)==pair[0]['origin_sha256']and struct.unpack_from('<d',origin.read_bytes(),88)[0]==479
 reference=Path(pair[1]['receipt_path']).parent/'day-final.bin';assert sha(reference)==pair[1]['endpoint_sha256']
 checkpoint=Path(pair[0]['receipt_path']).parent/'day-final.bin-day-480.bin';assert sha(checkpoint)==pair[0]['boundary_sha256']
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv[4]=str(out/'hot.bin');argv[22]=str(out/'unused.bin');argv[25]='481'
 result=dict(scope='Same original479origin: actual live application through480and final481harvest versus previously executed actual480native cold final-day route. Two-day hot route retains20seconds, unchanged physics/budgets.',optimization=prefix['optimization'],parameter_id=509801,period_receipt_sha256=sha(a.period),prefix_receipt_sha256=sha(a.prefix),complete=False,canonical_admitted=False,full_macro_goal_achieved=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 inv=Inventory(a.initial,509801)
 if a.short_lookback:
  target=max(x[0]for x in rows(pair[0]['run']['stdout'])if x[0]<480)
  assert 0<480-target<=.00200000002
  result['scope']='Same original479origin; prepare its actual observed last accepted pre480clock, then live lookback across480plus final481harvest versus actual cold final day. Each process20seconds, unchanged physics/budgets; never substitute a rounded nominal preboundary clock.'
  before=origin;prepare=list(argv);prepare[4]=str(out/'prepare.bin');prepare[25]=format(target,'.17g')
  try:
   if a.prepared_prefix:
    prior=json.loads(a.prepared_prefix.read_text());c=prior['prepare_run'];assert c['returncode']==0 and prior['period_receipt_sha256']==sha(a.period)and prior['prefix_receipt_sha256']==sha(a.prefix)
    assert all(x==y for i,(x,y)in enumerate(zip(c['argv'],prepare))if i not in(4,22))
    saved=Path(c['argv'][4]);assert sha(c['argv'][0])==prefix['executable_sha256']
    (out/'prepare.bin').write_bytes(saved.read_bytes());result.update(prepared_prefix_receipt_sha256=sha(a.prepared_prefix),prepared_native_sha256=sha(saved),preparation_model_replayed=False)
   else:c=command(prepare,out,20)
  except subprocess.TimeoutExpired as e:
   result.update(outcome='PREPARE_CENSORED_WALL_20',prepare_run=dict(argv=prepare,returncode=None,censored=True,limit_seconds=20))
   for stream,data in [('stdout',e.stdout),('stderr',e.stderr)]:
    (out/('prepare-'+stream+'.bin')).write_bytes(data if isinstance(data,bytes)else(data or'').encode())
   persist();return
  result['prepare_run']=c;persist();assert c['returncode']==0,c
  origin=out/'prepare.bin';assert struct.unpack_from('<d',origin.read_bytes(),88)[0]==target
  rr=rows(c['stdout']);residual=math.fsum([inv(origin),-inv(before),-rr[-1][3],rr[-1][4]]);assert abs(residual)<=1e-9
  result.update(preparation_inventory_residual_cm=residual,hot_start_days=target)
  argv[5]=str(origin);argv[26]=format(target,'.17g')
 try:c=command(argv,out,20)
 except subprocess.TimeoutExpired as e:
  result.update(outcome='CENSORED_WALL_20',run=dict(argv=argv,returncode=None,censored=True,limit_seconds=20))
  for stream,data in [('stdout',e.stdout),('stderr',e.stderr)]:
   (out/(stream+'.bin')).write_bytes(data if isinstance(data,bytes)else(data or'').encode())
  persist();return
 result['run']=c;result['outcome']='COMPLETED'if c['returncode']==0 else'MODEL_REFUSAL';persist();assert c['returncode']==0,c
 assert(out/'hot.bin-restored-initial.bin').read_bytes()==origin.read_bytes()
 assert(out/'hot.bin-day-480.bin').read_bytes()==checkpoint.read_bytes()
 assert(out/'hot.bin').read_bytes()==reference.read_bytes()
 rr=rows(c['stdout']);assert rr[-1][0]==481
 residual=inv(out/'hot.bin')-inv(origin)-rr[-1][3]+rr[-1][4];assert abs(residual)<=1e-9
 events=[list(map(float,x.split()[1:]))for x in c['stdout'].splitlines()if x.strip().startswith('ANDELST_CANOPY_ENDPOINT_MASS ')]
 assert [x[0]for x in events]==[481]and all(abs(x[2])<=1e-9/16 and x[4]==x[3]+1 for x in events)
 result.update(complete=True,final_hot_cold_native_exact=True,own480boundary_exact=True,independent_window_inventory_residual_cm=residual,endpoint_events=events,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')});persist()
 print(prefix['optimization'],'CERTIFIED_FINAL_BOUNDARY_HOT_VS_COLD_EXACT',c['seconds'],residual)

if __name__=='__main__':main()
