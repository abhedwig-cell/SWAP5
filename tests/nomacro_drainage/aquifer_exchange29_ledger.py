"""Independent Decimal80 complete original water and soil/aquifer ledgers."""
from decimal import Decimal,localcontext
import argparse,hashlib,json
from pathlib import Path
SHA=lambda raw:hashlib.sha256(raw).hexdigest()

def audit(prefix,continuation=None):
 raw=(prefix/'trajectory/daily.jsonl').read_bytes()
 first=json.loads((prefix/'RESULT.json').read_bytes())
 assert first['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
 parts=[raw]
 if continuation is not None:
  result=json.loads((continuation/'RESULT.json').read_bytes())
  assert result['status']==('ACTUAL_ORIGINAL1096_DAY_PERIOD_WITH1061_NEW_CONTINUATION_DAYS_AND_FIVE_EXACT_COLD_NATIVE_OUTPUT_WINDOWS_PASS' if first['days']==35 else 'ACTUAL_ORIGINAL1096_DAY_PERIOD_WITH1091_NEW_CONTINUATION_DAYS_AND_FIVE_EXACT_COLD_NATIVE_OUTPUT_WINDOWS_PASS')
  assert first['days'] in (5,35) and result['original_prefix_days']==first['days'] and result['actual_new_primary_days']==1096-first['days']
  assert result['actual_original_profile_sha256']==SHA((prefix/'RESULT.json').read_bytes())
  assert result['original_prefix_journal_sha256']==SHA(raw) and len(result['cold'])==5
  parts.append((continuation/'continuation/daily.jsonl').read_bytes())
 rows=[json.loads(line,parse_float=Decimal) for part in parts for line in part.splitlines()]
 expected=1096 if continuation is not None else first['days'];assert len(rows)==expected
 limit=Decimal('1e-10');maximum={k:Decimal(0) for k in ['water','soil','aquifer','exchange','compound','capacity','cumulative_compound']}
 nonzero=0;previous=None;external_total=Decimal(0)
 with localcontext() as precision:
  precision.prec=80
  initial=rows[0]['solute_start_mg_cm2']+rows[0]['aquifer_start_mg_cm2']
  for day,row in enumerate(rows,1):
   assert row['day']==day and row['committed'] is True
   old,new,flow=row['stock_start_cm'],row['stock_end_cm'],row['external_flux_cm']
   assert len(old)==len(new)==6 and len(flow)==16 and all(v.is_finite() for v in old+new+flow)
   soil0,soil1=row['solute_start_mg_cm2'],row['solute_end_mg_cm2'];aq0,aq1=row['aquifer_start_mg_cm2'],row['aquifer_end_mg_cm2']
   ledger=row['solute_ledger_mg_cm2'];aquifer=row['aquifer_ledger_mg_cm2'];state=row['aquifer_state']
   assert len(ledger)==9 and len(aquifer)==3 and len(state)==7 and ledger[0]==soil1 and state[2]==aq1
   assert aq0>=0 and aq1>=0 and state[0]>=0 and state[1]>0 and state[4]>=0 and state[5]>=0 and state[6]>=0 and state[6]==int(state[6])
   rain,irrig,bottom,transfer,decay,root=ledger[2:8];incoming,surface,aq_decay=aquifer
   external=rain+irrig+bottom-decay-root-surface-aq_decay;external_total+=external
   errors=dict(water=sum(old)-sum(new)+sum(flow[:7])-sum(flow[7:]),soil=soil1-soil0-rain-irrig-bottom+transfer+decay+root,aquifer=aq1-aq0-incoming+surface+aq_decay,exchange=incoming-transfer,compound=soil1+aq1-soil0-aq0-external,capacity=state[0]*state[1]-aq1,cumulative_compound=soil1+aq1-initial-external_total)
   for key,value in errors.items():
    assert value.is_finite() and abs(value)<=limit,(day,key,str(value));maximum[key]=max(maximum[key],abs(value))
   assert abs(row['independent_residual_cm'])<=limit and abs(row['kernel_residual_cm'])<=limit
   nonzero+=int(incoming!=0)
   if previous is not None:
    assert previous['stock_end_cm']==old and previous['solute_end_mg_cm2']==soil0 and previous['aquifer_end_mg_cm2']==aq0
    assert previous['aquifer_state'][1]==state[1] and previous['aquifer_state'][4]<=state[4] and previous['aquifer_state'][5]<=state[5]
   previous=row
 return dict(actual_controller_sha256=SHA(Path(__file__).read_bytes()),status='INDEPENDENT_DECIMAL80_COMPLETE_WATER_SOIL_AQUIFER_DAILY_AND_PREFIX_BUDGETS_PASS',actual_days=len(rows),actual_nonzero_soil_aquifer_exchange_days=nonzero,max_abs={key:str(value) for key,value in maximum.items()},water_and_chemical_limit='1e-10',cumulative_water_limit_invented=False,actual_original_profile_sha256=SHA((prefix/'RESULT.json').read_bytes()),actual_original_journal_sha256=[SHA(part) for part in parts],model_executions=0,compiler_executions=0)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--profile',type=Path,required=True);p.add_argument('--continuation',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit(a.profile,a.continuation);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],q['actual_days'],flush=True)
