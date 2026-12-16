"""Read actual98 admission and complete99 physics; never replay a model or old owner."""
import copy,io,itertools,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science98.evidence import canonical96,selected97,selected98,selected92,unchanged_energy90,diagnostic93
from tests.nomacro_science99.read_full99 import read as full_read,frames
from tests.nomacro_science99.current_scope import BASE,expected_custody

def load(a,n):return json.loads(a.read(n))
def all_members(a):
 for name in a.manifest['files']:a.read(name)

def canonical98():
 p=expected_custody();code,meta=[RetainedArchive(p[k]) for k in ['code98','metadata98']];ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2068 and ma['PR']==2069 and ca['M']==ma['P']=='35f0f8080a2848f063a1436b3b89057ce67dbf7e' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='59d4fa' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and meta.manifest['hard_guard_observed_exit0_tool_chunk']=='155140'
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT98.bin'),ca[label],ca['actual_tree']);r=load(code,label+'98.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);r=load(meta,'METADATA_'+label+'_SCOPE98_V1.json');assert r.pop('actual_metadata_head')==ma[label] and not r['sealed_code_or_science_owner_executed'];scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 # Storage98 uses direct same-name ZIP members, not content-addressed body rows.
 pin=p['operations98'];body=git('show',pin['data']+':'+pin['path']);assert len(body)==pin['bytes'] and H(body)==pin['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,row in mf['files'].items():b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
 for name in ['CODE_PREVIEW_M_pull_request_LATEST_CONTROL.json','METADATA_C_pull_request_LATEST_CONTROL.json','METADATA_C_push_LATEST_CONTROL.json','METADATA_M_push_LATEST_CONTROL.json','METADATA_M_pull_request_LATEST_CONTROL.json']:
  cut=json.loads(z.read('audit/'+name));assert cut['all_observed_terminal'] and all(row['status_before']=='completed' for row in cut['runs'])
 for name in ['CODE_PREVIEW_M_pull_request_LATEST_CONTROL.json','METADATA_M_pull_request_LATEST_CONTROL.json']:assert len(json.loads(z.read('audit/'+name))['runs'])==143
 for a in [code,meta]:all_members(a)
 assert ca['current_selected98']['combined_corrected_callbacks']==60 and ca['current_selected98']['original_full_CLI_periods_censored']==6 and ca['current_selected98']['completed_calendar_days']==0
 assert ca['current_selected98']['six_context_exact_binary_pairs']==435 and ca['current_selected97']['original_heat_inventory_negatives_preserved']==20
 roles=copy.deepcopy(ca['prior_failure_censor_and_unresolved_roles']);roles.update(original98_bounded_prefix=ca['current_selected98'],original98_unselected_PR_FCI107_failure=ca['original98_unselected_PR_FCI107_failure'],original98_unselected_canonical_contexts=ca['original98_unselected_canonical_contexts'],original98_metadata_main_preview_failure=load(meta,'METADATA_M_UNSELECTED_ORIGINAL_FAILURE_ROLE98_V1.json'))
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR']},all_actual_C_genuineS_M_reports_and_raw_commits_read=True,PR_selected_terminal_success=11,canonical_selected_terminal_success=4,original_failure_censor_and_unresolved_roles=roles,unchanged96_admission=canonical96(),closed_source_or_science_owners_executed=False,old_owner_HEAD_projected=False)

class LogicalPath:
 def __init__(self,a,name):self.a,self.name=a,name.rstrip('/')
 def __truediv__(self,name):return LogicalPath(self.a,self.name+'/'+str(name))
 def read_bytes(self):return self.a.read(self.name)
 def read_text(self,encoding='utf8'):return self.read_bytes().decode(encoding)
class MemoryOutput:
 def write_text(self,text):self.text=text
def selected(name):return name.rsplit('/',1)[-1].startswith(('e08-','late99_','accepted-conservative','unpublished-legacy')) or name.rsplit('/',1)[-1]=='result.end'

def selected99():
 p=expected_custody();local,native=[RetainedArchive(p[k]) for k in ['local99','native99']]
 for a in [local,native]:all_members(a)
 lm,nm=local.manifest,native.manifest;assert lm['actual_compiles']==lm['actual_links']==2 and lm['actual_original_model_processes']==6 and lm['accepted_corrected_callbacks']==228 and lm['physical_controls_refused']==76 and lm['original_full_CLI_periods_censored']==0 and lm['completed_calendar_days']==8
 expected=dict(actual_compiles=880,actual_links=8,actual_archive_calls=4,actual_model_processes=12,accepted_corrected_callbacks=456,actual_original_thermal_calls=456,actual_E08_trial_calls=480,actual_E08_positive_calls=468,actual_real_E08_water_refusals=12,physical_controls_refused=152,source_bindings_rederived=456,independent_fresh_controls_refused=152)
 assert nm['actual_original_native_source']=='56d633c3fbaf78b7ca2c353476cf0fdb9558a465' and nm['actual_original_native_run']==49075475873 and nm['native_counts']==expected and nm['original_HTTP_regular_members']==5404
 jobs=load(native,'audit/ORIGINAL_JOBS99.json')['jobs'];assert len(jobs)==4 and all(j['run_id']==49075475873 and j['head_sha']==nm['actual_original_native_source'] and j['status']=='completed' and j['conclusion']=='success' for j in jobs)
 dataset={};reports={};members=0
 for opt in ['O0','O2']:
  ctx='local-'+opt;prefix=ctx+'/results/';dataset[ctx]={n[len(prefix):]:local.read(n) for n in lm['files'] if n.startswith(prefix) and selected(n)}
  sink=MemoryOutput();r=full_read(LogicalPath(local,ctx),sink,expected_producer='d6736f9fe89c933bbaa048efa566df0a32f85f25');old=load(local,'audit/LOCAL_'+opt+'_FULL_ENERGY_NATIVE_CONTINUATION99_V1.json');r.pop('actual_independent_reader_source');assert old.pop('actual_independent_reader_source')=='eae485860c168458dce4f5cb894bfe6a157d381a' and r==old;reports[ctx]=r
 custody=load(native,'audit/ORIGINAL_HTTP_CUSTODY99_V1.json')
 for aid,row in custody['original_artifacts'].items():
  raw=native.read('native-http/'+aid+'.zip');assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,entry in row['original_HTTP_members'].items():b=z.read(name);assert len(b)==entry['bytes'] and H(b)==entry['sha256'];members+=1
  n=json.loads(z.read('NATIVE99.json'));assert n['actual_source']==nm['actual_original_native_source'] and n['all_compiler_products_fresh_current_host'] and not n['historical_compiler_product_ABI_reuse'] and not n['reused_objects'] and n['actual_compiles']==220 and n['actual_links']==2 and n['actual_model_processes']==3
  bm=json.loads(z.read('model/BUILD_EXECUTION99.json'));assert bm['actual_source']==nm['actual_original_native_source'] and bm['original63_manifest_sha256']=='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
  for name,sha in {**bm['compiled_objects'],**bm['module_sha256']}.items():assert H(z.read('model/'+name))==sha
  assert H(z.read('model/original-build/swap-obj/temperature.o'))==bm['original_temperature_object_sha256']
  ctx=row['actual_model_context'];prefix='model/results/';dataset[ctx]={name[len(prefix):]:z.read(name) for name in row['original_HTTP_members'] if name.startswith(prefix) and selected(name)}
  sink=MemoryOutput();r=full_read(zipfile.Path(z,'model/'),sink,expected_producer=nm['actual_original_native_source'],expected_compiles=220,expected_links=2)
  old=json.loads(z.read('PRODUCER_FULL_ENERGY_NATIVE_CONTINUATION99_V1.json'));fresh=load(native,'independent-local-fresh/'+ctx+'/FRESH_FULL_ENERGY_NATIVE_CONTINUATION99_V1.json');assert old==fresh;assert old.pop('actual_independent_reader_source')==nm['actual_original_native_source'];r.pop('actual_independent_reader_source');assert r==old;reports[ctx]=r
 assert members==5404 and len(dataset)==6 and all(len(v)==258 for v in dataset.values())
 pairs=exact=frames_total=frames_exact=0
 for left,right in itertools.combinations(sorted(dataset),2):
  assert dataset[left].keys()==dataset[right].keys()
  for path,body in dataset[left].items():
   other=dataset[right][path];pairs+=1;exact+=int(body==other);name=path.rsplit('/',1)[-1]
   if name.startswith(('accepted-conservative','unpublished-legacy')):
    magic=9901 if name.startswith('accepted') else 9900;a,b=frames(body,magic),frames(other,magic);assert len(a)==len(b)
    for x,y in zip(a,b):size=144+136*34;frames_total+=1;frames_exact+=int(body[x['offset']:x['offset']+size]==other[y['offset']:y['offset']+size])
 comparison=nm['six_context_comparison'];assert (pairs,exact,frames_total,frames_exact)==(3870,2726,3420,2364) and comparison['total_whole_binary_pairs']==pairs and comparison['exact_whole_binary_pairs']==exact and comparison['total_trace_frame_pairs']==frames_total and comparison['exact_trace_frame_pairs']==frames_exact and comparison['source_level_difference_cause']=='NOT_ESTABLISHED'
 assert not comparison['unpaired_different_schedule_files'] and not comparison['unpaired_trace_frames'] and comparison['different_fields']
 for r in reports.values():
  assert r['count']==38 and r['completed_calendar_days']==4 and r['original_configured_CLI_periods_normally_completed']==3 and not r['full_CLI_periods_censored'] and r['scoped_state_words']==352 and r['scoped_direct_retry_cases']==3
  assert r['native_restart']['restart_mass_stock_jump_kg_m2']==r['native_restart']['restart_energy_stock_jump_J_cm2']==0 and all(v['exact'] for v in r['uninterrupted_vs_native_cold_endpoint'].values())
 failed=nm['original_failed_native_attempt'];assert failed['source']=='445ef2fc3bee69df3bf9db76c4a274c86c6148c5' and failed['run']==49075201300 and len(failed['jobs'])==4 and failed['original_artifacts']==0
 for j in failed['jobs']:assert not j['actual_compiler_calls_reached'] and not j['actual_model_calls_reached'] and '5bab54599c3519c1' in load(native,'audit/'+j['original_full_decoded_log'])['content']
 return dict(actual_original_native_source=nm['actual_original_native_source'],actual_original_native_run=49075475873,original_native_jobs_terminal_success=4,original_HTTP_members_read=5404,local_counts={k:lm[k] for k in ['actual_compiles','actual_links','actual_original_model_processes','actual_original_thermal_calls','actual_E08_trial_calls','actual_E08_positive_calls','actual_real_E08_water_refusals','accepted_corrected_callbacks','original_full_CLI_periods_censored','completed_calendar_days','physical_controls_refused']},native_counts=expected,six_context_selected_binary_pairs=pairs,six_context_exact_binary_pairs=exact,six_context_unequal_binary_pairs=pairs-exact,selected_trace_frame_pairs=frames_total,selected_exact_trace_frame_pairs=frames_exact,selected_unequal_trace_frame_pairs=frames_total-frames_exact,source_level_difference_cause='NOT_ESTABLISHED',all_original_unequal_bytes_and_typed_difference_inventory_preserved=True,all_original_and_fresh_reports_equal_after_only_actual_reader_identity=True,all_original_and_fresh_report_bodies_preserved=True,all_six_context_full_energy_and_native_continuation_independently_reaudited=True,combined_corrected_callbacks=684,combined_unpublished_original_conduction_inventory_negatives_preserved=684,combined_E08_trial_calls=720,combined_E08_positive_calls=702,combined_real_E08_water_refusals=18,combined_scoped_refusal_direct_retry_cases=18,scoped_state_words=352,all_scoped_refusal_and_retry_images_and_complete_direct_retry_exact=True,all_same_host_native_cold_endpoint_fields_exact=True,all_native_cold_initial_stock_jumps_zero=True,maximum_cell_energy_residual_J_cm2=max(c['maximum_cell_energy_residual_J_cm2'] for r in reports.values() for c in r['cases']),maximum_fixed_origin_energy_residual_J_cm2=max(r['maximum_combined_hot_cold_fixed_original_energy_residual_J_cm2'] for r in reports.values()),maximum_cell_mass_residual_kg_m2=max(c['maximum_cell_mass_residual_kg_m2'] for r in reports.values() for c in r['cases']),maximum_fixed_origin_mass_residual_kg_m2=max(r['maximum_combined_hot_cold_fixed_original_mass_residual_kg_m2'] for r in reports.values()),maximum_rational_reference_temperature_difference_C=max(c['maximum_rational_reference_temperature_difference_C'] for r in reports.values() for c in r['cases']),local_physical_controls_refused=76,native_producer_physical_controls_refused=152,independent_fresh_native_physical_controls_refused=152,total_physical_controls_refused=380,original_configured_CLI_periods_normally_completed=18,completed_calendar_days=24,distinct_simulated_calendar_days=2,original_full_CLI_periods_censored=0,original_failed_native_attempt=failed,unchanged_prior_campaigns_reexecuted=0,full_original_project_energy_corrected=False,production_default_B1_patch_selected=False,universal_private_rollback_qualified=False,universal_cross_host_or_optimization_bitwise_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0)
