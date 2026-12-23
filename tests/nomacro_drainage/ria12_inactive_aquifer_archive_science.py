"""Independent actual input, program, ledger, cold/native and original-prefix science."""
import hashlib,io,json,re,subprocess,zipfile
from decimal import Decimal,localcontext
from pathlib import Path
from explicit_bottom9_archive_science import ReadView
from historical_tspack_archive_science import ledger
from original_output_files import compare
from ria12_active_state import text_domain
from ria12_temperature_routes_context_archive_science import native
from ria12_temperature_routes_context_science import producer_sources
from ria12_temperature_routes_portable_bootstrap import native_parent
from ria12_inactive_aquifer_inputs import transform
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def input_identity(store,inputs,item,old):
 inventory={}
 for name,record in item['files'].items():
  before=old.get(record['original_member']);raw=store.get(inputs+'/'+name)
  assert SHA(before)==record['original_sha256'] and SHA(raw)==record['actual_sha256']
  if name=='swap.swp':
   expected,edit=transform(before,item['variant']);assert raw==expected and edit==item['literal_inactive_card_edit']
  else:assert raw==before
  inventory[name]=SHA(raw)
 return inventory


def observe(store,location,item,old,old_location):
 profile,build,inputs,controls=[location[k] for k in ['profile','build','inputs','native']]
 inventory=input_identity(store,inputs,item,old)
 raw=store.get(profile+'/RESULT.json');q=json.loads(raw);old_raw=old.get(old_location['archive_profile']+'/RESULT.json');accepted=json.loads(old_raw)
 assert q['status']==accepted['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
 assert q['days']==2 and accepted['days']==35 and len(q['cold'])==1 and q['case']==item['case']
 assert dict(q['input_inventory'])==inventory and dict(accepted['input_inventory'])=={n:v['original_sha256'] for n,v in item['files'].items()}
 body=store.get(inputs+'/swap.swp').decode('cp1252');domain=text_domain(body,True)
 assert q['selected']==accepted['selected']==domain and domain['kind']=='water'
 assert q['time_step_policy']==item['declared_time_policy']==accepted['time_step_policy']
 build_raw=store.get(build+'/BUILD.json');meta=json.loads(build_raw);identity=meta['identity']
 assert SHA(build_raw)==q['actual_BUILD_sha256'] and meta['inputs']==inventory
 assert '-'+q['optimization'] in identity['kernel_flags'] and '-'+q['optimization'] in identity['donor_flags']
 native_domain=identity['original_output']['implicit_ria12_state'];assert native_domain['native_semantic_version']==2
 assert native_domain['native_codec']=='S5RAPW01' and native_domain['actual_pressure_state_or_inputs_normalized'] is False
 for field,digest in producer_sources(q['actual_binary_producer_source']).items():assert native_domain[field]==digest
 old_build=old_location['archive_build'];old_identity=json.loads(old.get(old_build+'/BUILD.json'))['identity']
 assert set(identity['donor_generated'])==set(old_identity['donor_generated'])
 bridges=[]
 for name,digest in identity['donor_generated'].items():
  value=store.get(build+'/'+name);assert SHA(value)==digest;before=old.get(old_build+'/'+name)
  if item['actual_immutable_input_archive'].startswith('HYDRAULIC24_') and name=='ria12_active_native.f90':
   assert native_parent(value)==before;bridges.append(name)
  else:assert value==before,'Changed actual current original program: '+item['case']+' '+name
 for field in ['donor_flags','donor_objects','donor_modules','ttutil_modules','ttutil_library']:assert identity[field]==old_identity[field]
 for role,digest in meta['executable_sha256'].items():
  names=[build+'/day_'+role+suffix for suffix in ['', '.exe'] if build+'/day_'+role+suffix in store.names]
  assert len(names)==1 and SHA(store.get(names[0]))==digest
 daily=store.get(profile+'/trajectory/daily.jsonl');original_daily=old.get(old_location['archive_profile']+'/trajectory/daily.jsonl')
 assert len(daily.splitlines())==2 and len(original_daily.splitlines())==35 and daily.splitlines()==original_daily.splitlines()[:2]
 rows,budgets=ledger(daily,0,2,False)
 with localcontext() as precision:
  precision.prec=80
  flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
  residual=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
  if domain['heat']==0:assert abs(residual)<Decimal('1e-10')
 cold_rows,cold_budget=ledger(store.get(profile+'/own-1/daily.jsonl'),1,2,False)
 assert len(cold_rows)==1
 for actual,expected in zip(cold_rows,rows[1:2]):
  assert actual['revision']==1 and expected['revision']==2 and actual.keys()==expected.keys()
  assert all(actual[k]==expected[k] for k in actual if k!='revision')
 states={}
 for day in [1,2]:
  with zipfile.ZipFile(io.BytesIO(store.get(profile+f'/trajectory/accepted-column-1-day-{day}.zip'))) as current:
   states[day]={name:current.read(name) for name in ['macro.bin','result.end']}
  if day==2:
   with zipfile.ZipFile(io.BytesIO(store.get(profile+'/own-1/accepted-column-1-day-2.zip'))) as cold,zipfile.ZipFile(io.BytesIO(old.get(old_location['archive_profile']+'/trajectory/accepted-column-1-day-2.zip'))) as original:
    for name,value in states[day].items():assert value==cold.read(name)==original.read(name)
 table=re.findall(r'(?mi)^\s*ISUBLAY\s+ISOILLAY\s+HSUBLAY\s+NCOMP\s*\n(.*?)^\* End of table',body,re.S);assert len(table)==1
 nodes=sum(int(line.split('!')[0].split()[3]) for line in table[0].splitlines() if line.split('!')[0].strip())
 controlled=native(store,controls,profile,build,domain,nodes,2)
 assert controlled['actual_binary_producer']==q['actual_binary_producer_source']
 dump=store.get(controls+'/original-reader/original-parameters-and-fixed-cache.bin')
 assert dump==old.get(old_location['archive_native']+'/original-reader/original-parameters-and-fixed-cache.bin')
 assert store.get(controls+'/original-reader/actual_input.swp')==store.get(inputs+'/swap.swp')
 starts=re.findall(r'(?mi)^\s*TSTART\s*=\s*(\d{4}-\d{2}-\d{2})\s*(?:!.*)?$',body);assert len(starts)==1
 outputs=compare(ReadView(store,profile+'/trajectory/original'),ReadView(store,profile+'/own-1/original'),identity['original_output'],1,2,starts[0]);assert outputs
 return dict(status='ACTUAL_INACTIVE_CARD_TWO_DAY_INDEPENDENT_BUDGET_COLD_NATIVE_ORIGINAL_PROGRAM_AND_PREFIX_PASS',case=item['case'],variant=item['variant'],optimization=q['optimization'],actual_binary_producer=q['actual_binary_producer_source'],actual_trajectory_observer=q['actual_source'],actual_profile_sha256=SHA(raw),actual_BUILD_sha256=SHA(build_raw),original_profile_sha256=SHA(old_raw),old_input_and_BUILD_fields_preserved=True,literal_inactive_input_inverse=True,whole_original_two_day_ledger_exact=True,all_cold_physical_fields_and_native_exact=True,budgets=budgets,cold_budgets=cold_budget,measured_primary_water_residual_cm=str(residual),new_thermal_global_water_limit_invented=False,original_user_output_cold_exact=outputs,compiled_native=controlled,complete_existing_M25_native_guard_inverse=bridges,independent_original_RIA_parameter_and_fixed_cache_dump_exact=True,compiler_executions=0,model_executions=0),(daily,states)
