"""Read original coupled RIA/aquifer evidence without compiler or model execution."""
from decimal import Decimal,localcontext
import hashlib,io,json,re,struct,subprocess,zipfile
from pathlib import Path
from explicit_bottom9_archive_science import ReadView
from historical_tspack_archive_science import ledger
from original_output_files import compare
from ria12_active_native_layout import layout
from ria12_temperature_routes_context_archive_science import native as ria_native
from ria12_aquifer_composition_inputs import replace_token
from ria12_active_state import text_domain
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()
KEYS=['DAQUIF','POROS','KFSAT','DECSAT','CDRAINI']


def input_identity(store,root,item,original):
 inventory={}
 assert item['scientific_role']=='CONTROLLED_ORIGINAL_PARAMETER_COMPOSITION_NOT_A_NEW_FIELD_SOIL_DATASET'
 for name,record in item['files'].items():
  raw=store.get(root+'/'+name);before=original.get(record['original_member'])
  assert SHA(raw)==record['actual_sha256'] and SHA(before)==record['original_sha256']
  restored=raw
  if name=='swap.swp':
   for edit in reversed(item['literal_edits']):
    position=edit['offset'];old=bytes.fromhex(edit['before_hex']);new=bytes.fromhex(edit['after_hex'])
    assert restored[position:position+len(new)]==new
    restored=restored[:position]+old+restored[position+len(new):]
   for key in KEYS:
    pattern=rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)'
    assert len(re.findall(pattern,before))==1 and re.findall(pattern,before)==re.findall(pattern,raw)
  assert restored==before
  inventory[name]=SHA(raw)
 assert sum(record['changed'] for record in item['files'].values())==1
 return inventory


def mass(rows):
 """Independent stock/transfer equations, including cumulative compound balance."""
 maxima={key:Decimal(0) for key in ['soil','aquifer','compound','capacity','cumulative_compound']}
 limit=Decimal('1e-10');exchange_days=0;previous=None;external_total=Decimal(0)
 with localcontext() as precision:
  precision.prec=80
  initial=rows[0]['solute_start_mg_cm2']+rows[0]['aquifer_start_mg_cm2']
  for row in rows:
   soil0,soil1=row['solute_start_mg_cm2'],row['solute_end_mg_cm2']
   aq0,aq1=row['aquifer_start_mg_cm2'],row['aquifer_end_mg_cm2']
   ledger=row['solute_ledger_mg_cm2'];aquifer=row['aquifer_ledger_mg_cm2'];state=row['aquifer_state']
   assert len(ledger)==9 and len(aquifer)==3 and len(state)==7 and ledger[0]==soil1
   assert state[0]>=0 and state[1]>0 and aq0>=0 and aq1>=0 and state[2]==aq1
   assert state[4]>=0 and state[5]>=0 and state[6]>=0 and state[6]==int(state[6])
   rain,irrig,bottom,soil_to_aquifer,soil_decay,root=ledger[2:8]
   incoming,surface,aq_decay=aquifer
   assert incoming==soil_to_aquifer
   exchange_days+=int(incoming!=0)
   soil_flux=rain+irrig+bottom-soil_to_aquifer-soil_decay-root
   aq_flux=incoming-surface-aq_decay
   external=rain+irrig+bottom-soil_decay-root-surface-aq_decay
   external_total+=external
   errors={'soil':soil1-soil0-soil_flux,'aquifer':aq1-aq0-aq_flux,
           'compound':soil1+aq1-soil0-aq0-external,
           'capacity':state[0]*state[1]-aq1,
           'cumulative_compound':soil1+aq1-initial-external_total}
   for key,value in errors.items():
    assert value.is_finite() and abs(value)<=limit,(row['day'],key,str(value))
    maxima[key]=max(maxima[key],abs(value))
   if previous:
    assert previous['solute_end_mg_cm2']==soil0 and previous['aquifer_end_mg_cm2']==aq0
    assert previous['aquifer_state'][1]==state[1]
    assert previous['aquifer_state'][4]<=state[4] and previous['aquifer_state'][5]<=state[5]
   previous=row
 return dict(max_abs={k:str(v) for k,v in maxima.items()},actual_nonzero_exchange_days=exchange_days,unchanged_chemical_limit='1e-10')


def aquifer_layout(raw,body,domain,nodes,row):
 assert raw[:8]==b'S5RAQC01' and raw.count(b'S5AQIN01')==1
 position=raw.index(b'S5AQIN01');assert struct.unpack_from('<4i',raw,position+8)==(1,5,1,5)
 values=[]
 for key in KEYS:
  tokens=re.findall(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',body)
  assert len(tokens)==1;values.append(float(tokens[0].decode().replace('D','e').replace('d','e')))
 bits=struct.pack('<5d',*values)
 assert raw[position+24:position+64]==raw[position+64:position+104]==bits
 ria=layout(raw,domain,nodes);assert ria['parameter_offset']==position+104
 header=struct.pack('<14i',*([1,nodes,0,1,1,0,1]*2));assert raw.count(header)==1
 domain_position=raw.index(header);state_position=48+8*(nodes+2)
 state=struct.unpack_from('<6dq',raw,state_position)
 assert list(state[:6])==[float(v) for v in row['aquifer_state'][:6]] and state[6]==int(row['aquifer_state'][6])
 return position,domain_position,state_position,state,bits


def native(store,prefix,profile,build,inputs,domain,nodes):
 raw_record=store.get(prefix+'/RESULT.json');q=json.loads(raw_record)
 assert q['status']=='ACTUAL_COMPOSED_RIA_AQUIFER_NATIVE_STATE_INPUT_WITNESS_AND_ORIGINAL_READER_CONTROLS_PASS'
 assert q['model_days']==q['model_executions']==q['compiler_executions']==0 and q['actual_checkpoint_day']==15
 assert q['actual_BUILD_sha256']==SHA(store.get(build+'/BUILD.json'))
 checked_ria=ria_native(store,prefix+'/ria',profile,build,domain,nodes,15)
 assert q['actual_RIA_control_result']==json.loads(store.get(prefix+'/ria/RESULT.json'))
 checkpoint=store.get(profile+'/trajectory/accepted-column-1-day-15.zip');assert SHA(checkpoint)==q['original_checkpoint_sha256']
 with zipfile.ZipFile(io.BytesIO(checkpoint)) as z:raw=z.read('macro.bin')
 row=[json.loads(line) for line in store.get(profile+'/trajectory/daily.jsonl').splitlines() if json.loads(line)['day']==15][0]
 body=store.get(inputs+'/swap.swp');position,domain_position,state_position,state,bits=aquifer_layout(raw,body,domain,nodes,row)
 assert [position,domain_position,state_position]==[q['actual_input_binding_position'],q['actual_aquifer_domain_position'],q['actual_original_aquifer_state_position']]
 assert SHA(bits)==q['actual_aquifer_input_bits_sha256']
 expected={}
 for index in range(5):
  for paired in [0,1]:
   value=bytearray(raw)
   for offset in [position+24,position+64] if paired else [position+24]:value[offset+index*8]^=1
   expected['input-'+str(index)+'-'+str(paired)]=bytes(value)
 for index in range(7):
  value=bytearray(raw)
  for offset in [domain_position,domain_position+28]:
   original=struct.unpack_from('<i',value,offset+index*4)[0];struct.pack_into('<i',value,offset+index*4,original+1)
  expected['domain-'+str(index)]=bytes(value)
 for index in range(6):
  value=bytearray(raw);struct.pack_into('<Q',value,state_position+index*8,0x7ff8000000000001);expected['nonfinite-'+str(index)]=bytes(value)
 for index,new in [(0,-1.),(1,state[1]+1.),(2,state[2]+1.),(4,-1.),(5,-1.)]:
  value=bytearray(raw);struct.pack_into('<d',value,state_position+index*8,new);expected['invalid-'+str(index)]=bytes(value)
 value=bytearray(raw);struct.pack_into('<q',value,state_position+48,-1);expected['invalid-limits']=bytes(value)
 expected['missing-input-binding']=raw[:position]+raw[position+104:]
 assert len(expected)==30 and len(q['refusals'])==30 and {v['attack'] for v in q['refusals']}==set(expected)
 def startup(record,original,positive=False):
  root=prefix+'/aq/'+record['attack'];stdout=store.get(root+'/donor.stdout');stderr=store.get(root+'/donor.stderr')
  assert SHA(stdout)==record['actual_stdout_sha256'] and SHA(stderr)==record['actual_stderr_sha256']
  assert b'HYBRID_DAY_RETURN' not in stdout
  if positive:assert record['returncode'] in (0,100) and not stderr and b'HYBRID_READY' in stdout
  else:assert record['returncode'] not in (0,100) and b'ERROR STOP' in stderr and b'HYBRID_READY' not in stdout
  mutant=store.get(root+'/origin/macro.bin');assert mutant==original
  return root
 own=q['genuine_own_positive'];assert own['attack']=='own-positive';own_root=startup(own,raw,True)
 prepared=store.get(own_root+'/original/swap.swp')
 for key in KEYS:
  pattern=rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)'
  assert re.findall(pattern,prepared)==re.findall(pattern,body)
 assert store.get(prefix+'/ria/original-reader/actual_input.swp')==body
 for record in q['refusals']:
  mutant=expected[record['attack']];assert SHA(mutant)==record['mutant_sha256'];startup(record,mutant)
 assert len(q['input_refusals'])==5 and {v['original_input_key'] for v in q['input_refusals']}==set(KEYS)
 for record in q['input_refusals']:
  root=startup(record,raw);key=record['original_input_key']
  tokens=re.findall(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',prepared);assert len(tokens)==1
  new={'DAQUIF':b'111.0','POROS':b'0.5','KFSAT':b'0.3','DECSAT':b'2.0','CDRAINI':b'0.3'}[key]
  changed,_=replace_token(prepared,key,tokens[0],new);assert store.get(root+'/original/swap.swp')==changed
 count=checked_ria['compiled_native_refusals']+35
 assert q['actual_compiled_native_refusals']==count and q['actual_native_own_positives']==2
 return dict(actual_result_sha256=SHA(raw_record),actual_compiled_native_refusals=count,actual_native_own_positives=2,actual_binary_producer=q['actual_binary_producer'],all30_native_mutants_independently_reconstructed=True,five_foreign_original_inputs_literal=True,original_RIA_reader=checked_ria)


def physical(store,profile,build,inputs,domain,nodes):
 q=json.loads(store.get(profile+'/RESULT.json'));meta=json.loads(store.get(build+'/BUILD.json'))
 assert q['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED' and q['days']==35 and len(q['cold'])==3
 assert SHA(store.get(build+'/BUILD.json'))==q['actual_BUILD_sha256']
 owner=meta['identity']['original_output'];assert owner['native_codec']=='S5RAQC01' and owner['aquifer_output'] is True
 assert owner['aquifer_owner']['step_policy']=='original-aquifer-loss-limited-forward-euler-v1'
 assert owner['aquifer_owner']['safety_factor']==0.9
 assert owner['aquifer_owner']['helper_canonical_sha256']=='260e6c62d8bfa285c36c357e3cda57b46a25b43df2dc1408125c7c1592350823'
 for name,digest in meta['identity']['donor_generated'].items():assert SHA(store.get(build+'/'+name))==digest
 for field in ['kernel_flags','donor_flags']:assert '-'+q['optimization'] in meta['identity'][field]
 rows,budgets=ledger(store.get(profile+'/trajectory/daily.jsonl'),0,35,True)
 with localcontext() as precision:
  precision.prec=80
  flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
  water=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
  if domain['heat']==0:assert abs(water)<=Decimal('1e-10')
 starts=re.findall(rb'(?m)^\s*TSTART\s*=\s*(\d{4}-\d{2}-\d{2})\s*(?:!.*)?$',store.get(inputs+'/swap.swp'));assert len(starts)==1
 cold=[];parameters=fixed=None
 for low,high in [(1,3),(15,17),(33,35)]:
  values,control=ledger(store.get(profile+'/own-'+str(low)+'/daily.jsonl'),low,high,True)
  for revision,(actual,expected) in enumerate(zip(values,rows[low:high]),1):
   assert actual.keys()==expected.keys() and actual['revision']==revision and expected['revision']==expected['day']
   assert all(actual[k]==expected[k] for k in actual if k!='revision')
  native={}
  with zipfile.ZipFile(io.BytesIO(store.get(profile+'/trajectory/accepted-column-1-day-'+str(high)+'.zip'))) as warm,zipfile.ZipFile(io.BytesIO(store.get(profile+'/own-'+str(low)+'/accepted-column-1-day-'+str(high)+'.zip'))) as restart:
   for name in ['macro.bin','result.end']:
    raw=warm.read(name);assert raw==restart.read(name);native[name]=SHA(raw)
   current=layout(warm.read('macro.bin'),domain,nodes)
   if parameters is None:parameters=current['parameter_bits'];fixed=current['fixed_cache']
   assert current['parameter_bits']==parameters and current['fixed_cache']==fixed
  outputs=compare(ReadView(store,profile+'/trajectory/original'),ReadView(store,profile+'/own-'+str(low)+'/original'),owner,low,high,starts[0].decode());assert outputs
  cold.append(dict(first=low,last=high,all_physical_fields_exact=True,complete_native_exact=native,budgets=control,original_output_exact=outputs))
 return dict(status='INDEPENDENT_ORIGINAL_COUPLED_FULL35_WATER_SOIL_COLD_NATIVE_PASS',budgets=budgets,full_period_water_residual_cm=str(water),NoHeat_original_limit='1e-10' if domain['heat']==0 else None,new_thermal_global_water_limit_invented=False,cold=cold,original_BUILD_fields_rewritten=False)


def context(store,profile,build,inputs,controls,item,original):
 inventory=input_identity(store,inputs,item,original);body=store.get(inputs+'/swap.swp');domain=text_domain(body.decode('cp1252'),True)
 assert domain['kind']=='cde_aquifer' and domain['drainage']==1 and domain['snow']==0
 raw=store.get(profile+'/RESULT.json');q=json.loads(raw);meta=json.loads(store.get(build+'/BUILD.json'))
 assert q['selected']==domain and q['case']==item['case'] and q['time_step_policy']==item['declared_time_policy']
 assert dict(q['input_inventory'])==meta['inputs']==inventory
 daily=store.get(profile+'/trajectory/daily.jsonl');decimal_rows=[json.loads(line,parse_float=Decimal) for line in daily.splitlines()]
 assert len(decimal_rows)==35 and [v['day'] for v in decimal_rows]==list(range(1,36))
 balances=mass(decimal_rows)
 for role,digest in meta['executable_sha256'].items():
  candidates=[build+'/day_'+role+suffix for suffix in ['', '.exe'] if build+'/day_'+role+suffix in store.names]
  assert len(candidates)==1 and SHA(store.get(candidates[0]))==digest
 table=re.findall(rb'(?mi)^\s*ISUBLAY\s+ISOILLAY\s+HSUBLAY\s+NCOMP\s*\n(.*?)^\* End of table',body,re.S);assert len(table)==1
 nodes=sum(int(line.split(b'!')[0].split()[3]) for line in table[0].splitlines() if line.split(b'!')[0].strip())
 physical_report=physical(store,profile,build,inputs,domain,nodes)
 for low,high in [(1,3),(15,17),(33,35)]:
  cold=[json.loads(line,parse_float=Decimal) for line in store.get(profile+'/own-'+str(low)+'/daily.jsonl').splitlines()];mass(cold)
  assert len(cold)==high-low
  for label in ['trajectory','own-'+str(low)]:
   with zipfile.ZipFile(io.BytesIO(store.get(profile+'/'+label+'/accepted-column-1-day-'+str(high)+'.zip'))) as z:
    aquifer_layout(z.read('macro.bin'),body,domain,nodes,decimal_rows[high-1])
 checked=native(store,controls,profile,build,inputs,domain,nodes)
 assert checked['actual_binary_producer']==q['actual_binary_producer_source']
 return dict(status='INDEPENDENT_ORIGINAL_FULL35_COMPOSED_RIA_AQUIFER_INPUT_BUDGET_COLD_NATIVE_PASS_NOT_ADMITTED',case=item['case'],optimization=q['optimization'],actual_binary_producer=q['actual_binary_producer_source'],actual_trajectory_observer=q['actual_source'],actual_profile_sha256=SHA(raw),actual_BUILD_sha256=SHA(store.get(build+'/BUILD.json')),physical=physical_report,independent_compound_mass=balances,compiled_native=checked,primary_days=35,exact_cold_windows=3,compiler_executions=0,model_executions=0)
