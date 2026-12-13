"""Actual previous admission plus new raw energy reads; no model, compiler or closed owner."""
import copy,io,itertools,json,zipfile
from functools import lru_cache
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science99.read_full99 import frames
from tests.nomacro_science100.read_profiles100 import read_profile
from tests.nomacro_science101.read_heat101 import read as heat_read
from tests.nomacro_science101.current_scope import BASE,expected_custody

def load(a,n):return json.loads(a.read(n))
def all_members(a):
 for name in a.manifest['files']:a.read(name)
@lru_cache(maxsize=16)
def archive(data,path,sha):return RetainedArchive(dict(data=data,path=path,sha256=sha))
def ar(pin):return archive(pin['data'],pin['path'],pin['sha256'])
class LogicalPath:
 def __init__(self,a,name):self.a,self.name=a,name.rstrip('/')
 def __truediv__(self,name):return LogicalPath(self.a,self.name+'/'+str(name))
 def read_bytes(self):
  if self.name in self.a.manifest['files']:return self.a.read(self.name)
  row=self.a.manifest['external_provider_product_locators'][self.name];body=ar(row['custody']).read(row['logical_member'])
  if 'nested_zip_member' in row:body=zipfile.ZipFile(io.BytesIO(body)).read(row['nested_zip_member'])
  assert len(body)==row['bytes'] and H(body)==row['sha256'];return body
 def read_text(self,encoding='utf8'):return self.read_bytes().decode(encoding).replace('\r\n','\n').replace('\r','\n')
class MemoryOutput:
 def write_text(self,text):self.text=text
def same_report(current,original):
 a,b=copy.deepcopy(current),copy.deepcopy(original);a.pop('actual_independent_reader_source');b.pop('actual_independent_reader_source');assert a==b,'Raw energy reread differs after only actual reader identity'

def canonical99():
 p=expected_custody();code,meta=[ar(p[k]) for k in ['code99','metadata99']];ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca['PR']==2070 and ma['PR']==2071 and ca['M']==ma['P']=='812438de3eb5513a79926e4110c0d7f2fd02088d' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='12d281' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and meta.manifest['hard_guard_observed_exit0_tool_chunk']=='92bf3b';reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT99.bin'),ca[label],ca['actual_tree']);r=load(code,label+'99.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);r=load(meta,'METADATA_'+label+'_SCOPE99_V1.json');assert r.pop('actual_metadata_head')==ma[label] and not r['sealed_code_or_science_owner_executed'];scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 for a in [code,meta]:all_members(a)
 source_HTTP_reports=0
 for phase,pin in code.manifest['source_HTTP_custody'].items():
  body=git('show',pin['data']+':'+pin['path']);assert len(body)==pin['bytes'] and H(body)==pin['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;head=ca['S'] if phase=='PR' else ca['M']
  for name in z.namelist():
   b=z.read(name)
   if not name.endswith('.zip'):continue
   nested=zipfile.ZipFile(io.BytesIO(b));assert nested.testzip() is None
   for n in nested.namelist():
    raw=nested.read(n)
    if not n.endswith('.json'):continue
    try:v=json.loads(raw)
    except (ValueError,UnicodeDecodeError):continue
    if isinstance(v,dict) and v.get('actual_head')==head and 'current_selected99' in v:
     assert v['actual_tree']==ca['actual_tree'] and v.get('scope',v.get('source_scope'))['actual_head']==head and v['current_selected99']['six_context_unequal_binary_pairs']==1144;source_HTTP_reports+=1
 assert source_HTTP_reports>=4
 for key,count in [('combined_corrected_callbacks',684),('combined_real_E08_water_refusals',18),('six_context_unequal_binary_pairs',1144),('selected_unequal_trace_frame_pairs',1056),('original_full_CLI_periods_censored',0)]:assert ca['current_selected99'][key]==count
 roles=copy.deepcopy(ca['prior_failure_censor_and_unresolved_roles']);roles.update(original99_unselected_PR_contexts=ca['original99_unselected_PR_contexts'],original99_unselected_canonical_contexts=ca['original99_unselected_canonical_contexts'],original99_metadata_unselected_contexts=meta.manifest['automatic_context_cut'])
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR']},all_actual_C_genuineS_M_reports_and_raw_commits_read=True,PR_selected_terminal_success=11,canonical_selected_terminal_success=4,original_source_HTTP_reports_read=source_HTTP_reports,original_failure_censor_and_unresolved_roles=roles,reused_bounded_science99=ca['current_selected99'],reused_bounded_science98=ca['reused_bounded_science98'],reused_bounded_strict97=ca['reused_bounded_strict97'],reused_bounded_science92=ca['reused_bounded_science92'],reused_bounded_energy90=ca['reused_bounded_energy90'],bounded_readonly_diagnostic93=ca['bounded_readonly_diagnostic93'],closed_source_or_science_owners_executed=False,old_owner_HEAD_projected=False)

def selected(name,which):return name.rsplit('/',1)[-1].startswith(('e08-','late'+str(which)+'_','accepted-conservative','unpublished-legacy')) or name.rsplit('/',1)[-1]=='result.end'
def comparisons(dataset,which):
 pairs=exact=frame_pairs=exact_frames=0
 for left,right in itertools.combinations(sorted(dataset),2):
  assert dataset[left].keys()==dataset[right].keys()
  for path,body in dataset[left].items():
   other=dataset[right][path];pairs+=1;exact+=int(body==other);name=path.rsplit('/',1)[-1]
   if name.startswith(('accepted-conservative','unpublished-legacy')):
    magic=(9901 if name.startswith('accepted') else 9900) if which==100 else (10101 if name.startswith('accepted') else 10100);a,b=frames(body,magic),frames(other,magic);assert len(a)==len(b)
    for x,y in zip(a,b):size=144+136*34;frame_pairs+=1;exact_frames+=int(body[x['offset']:x['offset']+size]==other[y['offset']:y['offset']+size])
 return dict(binary_pairs=pairs,exact_binary_pairs=exact,unequal_binary_pairs=pairs-exact,trace_frame_pairs=frame_pairs,exact_trace_frame_pairs=exact_frames,unequal_trace_frame_pairs=frame_pairs-exact_frames,source_level_difference_cause='NOT_ESTABLISHED')

def selected100():
 p=expected_custody();local,native=[ar(p[k]) for k in ['local100','native100']];cust=load(native,'audit/ORIGINAL_HTTP_CUSTODY100_V1.json');dataset={};reports=[];members=0
 for opt in ['O0','O2']:
  ctx='local-'+opt;prefix=ctx+'/';dataset[ctx]={n[len(prefix):]:local.read(n) for n in local.manifest['files'] if n.startswith(prefix) and '/results/' in n and selected(n,99)}
  for case in [0,2]:
   sink=MemoryOutput();r=read_profile(LogicalPath(local,ctx+'/case'+str(case)),sink);old=load(local,'audit/LOCAL_'+opt+'_CASE'+str(case)+'_FULL_ENERGY100_V1.json');same_report(r,old);reports.append(r)
 for aid,row in cust['original_artifacts'].items():
  raw=native.read('native-http/'+aid+'.zip');assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;ctx=row['actual_model_context'];n=json.loads(z.read('NATIVE100.json'));assert n['actual_source']=='51ca827601a4304a46be5872abf39ce099c961ba' and n['new_compiles']==n['new_links']==0 and n['actual_model_processes']==6
  for name,e in row['original_HTTP_members'].items():b=z.read(name);assert len(b)==e['bytes'] and H(b)==e['sha256'];members+=1
  dataset[ctx]={name:z.read(name) for name in row['original_HTTP_members'] if '/results/' in name and selected(name,99)}
  for case in [0,2]:
   sink=MemoryOutput();r=read_profile(zipfile.Path(z,'case'+str(case)+'/'),sink,expected_driver_source=n['actual_source']);old=json.loads(z.read('PRODUCER_CASE'+str(case)+'_FULL_ENERGY100_V1.json'));fresh=load(native,'independent-local-fresh/'+ctx+'/FRESH_CASE'+str(case)+'_FULL_ENERGY100_V1.json');assert old==fresh;same_report(r,old);reports.append(r)
 assert members==2500 and len(dataset)==6 and len(reports)==12 and all(len(d)==516 for d in dataset.values());c=comparisons(dataset,100);assert (c['binary_pairs'],c['exact_binary_pairs'],c['trace_frame_pairs'],c['exact_trace_frame_pairs'])==(7740,5452,6840,4728)
 for case in [0,2]:q=load(native,'audit/FRESH_NATIVE_AND_SIX_CONTEXT_CASE'+str(case)+'_COMPARISON100_V1.json');assert q['unequal_whole_binary_pairs']==1144 and q['unequal_trace_frame_pairs']==1056 and q['source_level_difference_cause']=='NOT_ESTABLISHED'
 for a in [local,native]:all_members(a)
 assert all(r['count']==39 and r['scoped_state_words']==352 and r['full_CLI_periods_censored']==0 for r in reports)
 return dict(status='SIX_CONTEXT100_ADDITIONAL_FULL_ORIGINAL_PROFILES_REAUDITED_WITH_UNCHANGED_MATH',**c,accepted_callbacks=1368,normal_original_CLI_periods_completed=36,calendar_execution_days=48,distinct_simulated_calendar_days=2,new_compiles=0,new_links=0,model_processes=36,physical_and_original_fresh_controls=780,reuse_descriptor_controls=34,real_water_refusals=36,scoped_direct_retry_cases=36,original_unpublished_inventory_negatives_by_profile={'0':0,'2':684},all_original_and_fresh_reports_equal_after_only_actual_reader_identity=True,all_unequal_bytes_and_original_readonly_failures_preserved=True,whole_SWAP_energy_qualified=False,compiler_executions=0,model_executions=0)

def selected101():
 p=expected_custody();local,native=[ar(p[k]) for k in ['local101','native101']];cust=load(native,'audit/CURRENT_ORIGINAL_HTTP_CUSTODY101_V1.json');failed=load(native,'audit/FAILED_ORIGINAL_HTTP_CUSTODY101_V1.json');dataset={};reports=[];members=failed_members=0
 for opt in ['O0','O2']:
  ctx='local-'+opt;prefix=ctx+'/results/';dataset[ctx]={n[len(prefix):]:local.read(n) for n in local.manifest['files'] if n.startswith(prefix) and selected(n,101)};sink=MemoryOutput();r=heat_read(LogicalPath(local,ctx),sink);old=load(local,'audit/LOCAL_'+opt+'_FULL_PRESCRIBED_ENERGY101_V1.json');same_report(r,old);reports.append(r)
 for aid,row in cust['original_artifacts'].items():
  raw=native.read('native-http/CURRENT/'+aid+'.zip');assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;ctx=row['actual_model_context'];n=json.loads(z.read('NATIVE101.json'));assert n['actual_source']=='f3086c668cfa3f73d7bbf1c08ce18d8cc49d0936' and n['actual_compiles']==n['actual_links']==1 and n['actual_model_processes']==6 and n['current_native_compiler_runtime_image_and_original_product_bytes_verified'] and not n['unverified_archival_ABI_reuse']
  for name,e in row['original_HTTP_members'].items():b=z.read(name);assert len(b)==e['bytes'] and H(b)==e['sha256'];members+=1
  prefix='model/results/';dataset[ctx]={name[len(prefix):]:z.read(name) for name in row['original_HTTP_members'] if name.startswith(prefix) and selected(name,101)};sink=MemoryOutput();r=heat_read(zipfile.Path(z,'model/'),sink,expected_source=n['actual_source']);old=json.loads(z.read('PRODUCER_FULL_PRESCRIBED_ENERGY101_V1.json'));fresh=load(native,'independent-local-fresh/'+ctx+'/FRESH_FULL_PRESCRIBED_ENERGY101_V1.json');assert old==fresh;same_report(r,old);reports.append(r)
 for aid,row in failed['original_artifacts'].items():
  raw=native.read('native-http/FAILED/'+aid+'.zip');assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,e in row['original_HTTP_members'].items():b=z.read(name);assert len(b)==e['bytes'] and H(b)==e['sha256'];failed_members+=1
  assert row['summary']['actual_new_compiles']==row['summary']['actual_new_links']==row['summary']['actual_model_processes']==0 and not any(x in row['original_HTTP_members'] for x in ['NATIVE101.json','model/BUILD101.json','model/original_heat_callback101.o','model/original101-prescribed-heat.exe'])
 for job in [150987581590,150987581848,150987581858,150987581879]:assert "NameError: name 'version' is not defined" in load(native,'audit/ORIGINAL_FAILED_NATIVE101_'+str(job)+'.json')['content']
 assert members==3108 and failed_members==544 and len(dataset)==6 and len(reports)==6 and all(len(d)==534 for d in dataset.values());c=comparisons(dataset,101);assert (c['binary_pairs'],c['exact_binary_pairs'],c['trace_frame_pairs'],c['exact_trace_frame_pairs'])==(8010,5690,6840,4728);record=load(native,'audit/FRESH_NATIVE_AND_SIX_CONTEXT_COMPARISON101_V1.json');assert record['unequal_whole_binary_pairs']==2320 and record['source_level_difference_cause']=='NOT_ESTABLISHED'
 for a in [local,native]:all_members(a)
 assert all(r['count']==108 and r['scoped_state_words']==352 and r['actual_real_water_refusals']==r['actual_real_heat_refusals']==6 for r in reports)
 return dict(status='SIX_CONTEXT101_ORIGINAL_PRESCRIBED_HEAT_FULL_SENSIBLE_ENERGY_NATIVE_COLD_AND_TWO_REAL_REFUSALS_REAUDITED',**c,accepted_callbacks=1368,normal_original_CLI_periods_completed=36,calendar_execution_days=48,distinct_simulated_calendar_days=2,new_compiles=6,new_links=6,model_processes=36,physical_and_original_fresh_controls=1080,reuse_descriptor_controls=34,real_water_refusals=36,real_missing_heat_refusals=36,scoped_direct_retry_cases=36,original_unpublished_inventory_negatives=1368,maximum_cell_energy_residual_J_cm2=max(c['maximum_cell_energy_residual_J_cm2'] for r in reports for q in r['profiles'] for c in q['cases']),maximum_fixed_original_origin_energy_residual_J_cm2=max(q['maximum_combined_hot_cold_energy_residual_J_cm2'] for r in reports for q in r['profiles']),original_four_native_shared_driver_failures_preserved=True,original_failed_compiles=0,original_failed_links=0,original_failed_models=0,original_failed_compiler_identity_queries_executed=True,original_local_preflight_and_readonly_clock_failures_preserved=True,all_original_and_fresh_reports_equal_after_only_actual_reader_identity=True,all_unequal_serialized_bytes_preserved=True,whole_SWAP_energy_qualified=False,compiler_executions=0,model_executions=0)
