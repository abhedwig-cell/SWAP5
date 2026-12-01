"""Fresh complete original35-day RIA/aquifer compositions with independent budgets."""
from decimal import Decimal,localcontext
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
SHA=lambda b:hashlib.sha256(b).hexdigest()


def budget(profile,domain):
 raw=(profile/'trajectory/daily.jsonl').read_bytes();rows=[json.loads(line,parse_float=Decimal) for line in raw.splitlines()]
 assert len(rows)==35;limit=Decimal('1e-10');maxima=dict(soil=Decimal(0),aquifer=Decimal(0),exchange=Decimal(0),compound=Decimal(0),stock=Decimal(0),water=Decimal(0));active_exchange=0;previous=None
 with localcontext() as context:
  context.prec=80
  for index,row in enumerate(rows,1):
   assert row['day']==index and row['committed'] is True
   end,start=row['solute_end_mg_cm2'],row['solute_start_mg_cm2'];ledger=row['solute_ledger_mg_cm2'];assert len(ledger)==9 and ledger[0]==end
   rain,irrig,bottom,drain,decay,root=ledger[2:8]
   aq_start,aq_end=row['aquifer_start_mg_cm2'],row['aquifer_end_mg_cm2'];incoming,surface,aq_decay=row['aquifer_ledger_mg_cm2'];state=row['aquifer_state']
   assert len(state)==7 and state[1]>0 and state[0]>=0 and aq_start>=0 and aq_end>=0 and state[4]>=0 and state[5]>=0 and state[6]>=0 and state[6]==int(state[6]) and state[2]==aq_end
   residuals=dict(soil=end-start-rain-irrig-bottom+drain+decay+root,aquifer=aq_end-aq_start-incoming+surface+aq_decay,exchange=incoming-drain,compound=end+aq_end-start-aq_start-rain-irrig-bottom+decay+root+surface+aq_decay,stock=state[0]*state[1]-state[2])
   for key,value in residuals.items():assert value.is_finite() and abs(value)<=limit,(index,key,str(value));maxima[key]=max(maxima[key],abs(value))
   if incoming!=0:active_exchange+=1
   if previous is not None:
    assert previous['aquifer_end_mg_cm2']==aq_start and previous['solute_end_mg_cm2']==start
    assert previous['aquifer_state'][1]==state[1] and previous['aquifer_state'][4]<=state[4] and previous['aquifer_state'][5]<=state[5]
   if domain['heat']==0:
    stocks=row['stock_end_cm'];old=row['stock_start_cm'];flow=row['external_flux_cm'];assert len(stocks)==len(old)==6 and len(flow)==16
    water=sum(stocks)-sum(old)-sum(flow[:7])+sum(flow[7:]);assert abs(water)<=limit,(index,'water',str(water));maxima['water']=max(maxima['water'],abs(water))
   else:
    # Preserve the existing thermal water contract; do not invent a new
    # universal daily total-water criterion from this reader.
    assert Decimal(str(row['integrated_guard_residual_cm'])).is_finite()
   previous=row
 return dict(status='INDEPENDENT_DECIMAL80_SOIL_AQUIFER_STOCK_EXCHANGE_AND_COMPOUND_BUDGET_PASS',max_abs={k:str(v) for k,v in maxima.items()},actual_days_with_nonzero_aquifer_soil_exchange=active_exchange,unchanged_chemical_limit='1e-10',new_thermal_total_water_limit_invented=False,whole_daily_ledger_sha256=SHA(raw))


def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','build-root','output','oracle','preflight']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--platform',choices=['Windows','Ubuntu'],required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 source_raw=(a.inputs/'SOURCE.json').read_bytes();source=json.loads(source_raw);assert len(source['records'])==22
 pref_raw=(a.preflight/'RESULT.json').read_bytes();pref=json.loads(pref_raw)
 assert pref['status'] in ['TWENTY_TWO_CURRENT_AQUIFER_RIA_DOMAINS44_SOURCE_SDK_CLOSURES_OLD_PROGRAMS_EXACT_PASS_NOT_MODEL_QUALIFIED','TWENTY_TWO_CURRENT_AQUIFER_RIA_DOMAINS_SOURCE_SDK_CLOSURES_OLD_PROGRAMS_EXACT_PASS_NOT_MODEL_QUALIFIED']
 assert pref.get('platform','Windows')==a.platform
 assert pref['actual_input_SOURCE_sha256']==SHA(source_raw)
 assert not git('diff','--name-only',pref['actual_source'],head,'--','app','src','tools','reference')
 emissions={(v['case'],v['optimization']):v for v in pref['contexts']}
 assert a.build_root.is_dir() and not any(a.build_root.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_ACTUAL_TWENTY_TWO_FULL35_RIA_AQUIFER_COMPOSITIONS',actual_source=head,platform=a.platform,optimization=a.optimization,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_input_SOURCE_sha256=SHA(source_raw),actual_source_preflight_sha256=SHA(pref_raw),contexts=[],selected_original_days=35,canonical_admission=False)
 save=lambda:(a.output/'BATCH.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save();started=time.perf_counter()
 def run(script,args,label):
  command=[sys.executable,'-B',str(R/'tests/nomacro_drainage'/script),*map(str,args)]
  with (a.output/(label+'.stdout.txt')).open('xb') as stdout,(a.output/(label+'.stderr.txt')).open('xb') as stderr:
   child=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=900)
  child.check_returncode()
 try:
  for index,item in enumerate(source['records'],1):
   case=item['case'];slot='c'+str(index).zfill(2);inputs=a.inputs/case;profile=a.output/'profiles'/slot;profile.parent.mkdir(exist_ok=True)
   for name,v in item['files'].items():assert SHA((inputs/name).read_bytes())==v['actual_sha256']
   run('implicit_ria12_runtime.py',['--input',inputs,'--reference-work',a.reference_work,'--build-root',a.build_root/slot,'--output',profile,'--optimization',a.optimization,'--days',35,'--time-step-policy',item['declared_time_policy']],slot+'-runtime')
   fresh=json.loads((profile/'RESULT.json').read_bytes());assert fresh['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
   assert fresh['actual_source']==fresh['actual_binary_producer_source']==head and fresh['days']==35 and len(fresh['cold'])==3 and fresh['selected']['kind']=='cde_aquifer'
   build=Path(fresh['build_root']);build_raw=(build/'BUILD.json').read_bytes();assert SHA(build_raw)==fresh['actual_BUILD_sha256'];meta=json.loads(build_raw)
   emission=emissions[(case,a.optimization)]['actual_aquifer_emission'];assert meta['identity']['donor_generated']==emission['generated']
   for name,digest in emission['generated'].items():assert SHA((build/name).read_bytes())==digest
   for field,before in [('donor_flags','donor_flags'),('donor_objects','unchanged_donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert meta['identity'][field]==emission[before]
   budgets=budget(profile,fresh['selected']);native=a.output/'native'/slot;native.parent.mkdir(exist_ok=True)
   run('ria12_aquifer_composition_native.py',['--profile',profile,'--reference-work',a.reference_work,'--oracle',a.oracle,'--output',native,'--checkpoint-day',15],slot+'-native')
   checked=json.loads((native/'RESULT.json').read_bytes());assert checked['status']=='ACTUAL_COMPOSED_RIA_AQUIFER_NATIVE_STATE_INPUT_WITNESS_AND_ORIGINAL_READER_CONTROLS_PASS'
   assert checked['actual_binary_producer']==head and checked['actual_BUILD_sha256']==SHA(build_raw)
   q['contexts'].append(dict(case=case,actual_output_slot=slot,actual_original_case=item['actual_original_case'],actual_binary_producer=head,actual_profile_sha256=SHA((profile/'RESULT.json').read_bytes()),actual_BUILD_sha256=SHA(build_raw),actual_native_result_sha256=SHA((native/'RESULT.json').read_bytes()),actual_primary_days=35,actual_exact_cold_windows=3,actual_native_own_positives=checked['actual_native_own_positives'],actual_native_refusals=checked['actual_compiled_native_refusals'],independent_budget=budgets));save()
   assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
   print('ACTUAL_FULL35_COMPOSED_RIA_AQUIFER_COLD_NATIVE_BUDGET_PASS',a.platform,a.optimization,index,case,flush=True)
  assert len(q['contexts'])==22
  q.update(status='TWENTY_TWO_FRESH_FULL35_RIA_AQUIFER_CURRENT_NATIVE_COLD_AND_INDEPENDENT_COMPOUND_BUDGET_PASS',actual_primary_days=770,actual_exact_cold_windows=66,actual_native_own_positives=sum(v['actual_native_own_positives'] for v in q['contexts']),actual_native_refusals=sum(v['actual_native_refusals'] for v in q['contexts']),actual_days_with_nonzero_soil_aquifer_exchange=sum(v['independent_budget']['actual_days_with_nonzero_aquifer_soil_exchange'] for v in q['contexts']))
 except Exception as error:q.update(status='FAILED_ACTUAL_FULL_RIA_AQUIFER_COMPOSITION_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-started;save()
 print(q['status'],a.platform,a.optimization,q['seconds'],flush=True)


if __name__=='__main__':main()
