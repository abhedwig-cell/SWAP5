"""Read actual admitted96 and original97/98 physics bytes, never closed owners."""
import copy,io,itertools,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science96.evidence import selected92,unchanged_energy90,diagnostic93
from tests.nomacro_science97.prefix97 import audit as strict97
from tests.nomacro_science98.read_callback98 import frames,bind,legacy_check,origin_gate,images
from tests.nomacro_science96.read_actual96 import audit as sensible
from tests.nomacro_science98.current_scope import BASE,expected_custody
def load(a,n):return json.loads(a.read(n))
def all_members(a):
 for name in a.manifest['files']:a.read(name)
def canonical96():
 p=expected_custody();code,meta,ops=[RetainedArchive(p[k]) for k in ['code96','metadata96','operations96']];ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2066 and ma['PR']==2067 and ca['M']==ma['P']=='7fad0f2a29708b50320c45db5af8d254c68bd919' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='85450c' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and meta.manifest['hard_guard_observed_exit0_tool_chunk']=='464a22'
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT96.bin'),ca[label],ca['actual_tree']);r=load(code,label+'96.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);r=load(meta,'METADATA_'+label+'_SCOPE96_V1.json');assert r.pop('actual_metadata_head')==ma[label] and not r['sealed_code_or_science_owner_executed'];scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 for name in ['CODE_PREVIEW_M_pull_request_LATEST_CONTROL.json','METADATA_C_pull_request_LATEST_CONTROL.json','METADATA_C_push_LATEST_CONTROL.json','METADATA_M_push_LATEST_CONTROL.json','METADATA_M_pull_request_LATEST_CONTROL.json']:
  cut=load(ops,'audit/'+name);assert cut['all_observed_terminal'] and all(row['status_before']=='completed' for row in cut['runs'])
 for name in ['CODE_PREVIEW_M_pull_request_LATEST_CONTROL.json','METADATA_M_pull_request_LATEST_CONTROL.json']:assert len(load(ops,'audit/'+name)['runs'])==143
 for a in [code,meta]:all_members(a)
 assert ca['current_selected95']['strict_inventory_failure_frames_local']==244 and ca['current_selected95']['strict_inventory_failure_frames_native']==488 and ca['current_selected95']['unequal_frame_pairs']==864
 assert ca['current_selected96']['actual_real_water_refusals_preserved']==18 and not ca['current_selected96']['full_original_project_energy_corrected']
 roles=copy.deepcopy(ca['prior_failure_and_unresolved_roles']);roles['actual94_admission_and_original_context_roles']=ca['actual_retained_canonical94'];roles['original95_actual_water_heat_roles']=ca['current_selected95'];roles['original96_bounded_correction_and_original_water_refusals']=ca['current_selected96'];roles['original96_unselected_canonical_contexts']=ca['original96_unselected_canonical_contexts']
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR']},all_actual_C_genuineS_M_reports_and_raw_commits_read=True,PR_selected_terminal_success=11,canonical_selected_terminal_success=4,original_failure_censor_and_unresolved_roles=roles,all_original95_864_unequal_frames_and96_water_refusals_preserved=True,closed_source_or_science_owners_executed=False,old_owner_HEAD_projected=False)
def selected97():
 a=RetainedArchive(expected_custody()['local97']);all_members(a);m=a.manifest;assert m['actual_compiles']==4 and m['actual_links']==m['actual_model_processes']==2 and m['accepted_callbacks']==m['original_heat_inventory_negatives_preserved']==20 and m['physical_controls_refused']==16 and m['original_full_CLI_periods_censored']==2 and m['completed_original_calendar_days']==0
 reports=[];images97=[]
 for opt in ['O0','O2']:
  raw=a.read('local-'+opt+'/results/accepted-water-heat97.bin');r=strict97(raw);assert r==load(a,'local-'+opt+'/INDEPENDENT_BALANCE_READ97_V1.json');fresh=load(a,'audit/LOCAL_'+opt+'_FRESH_READ_AND_CONTROLS97_V1.json');assert fresh['model']==r and fresh['count']==8;reports.append(r);images97.append(raw)
 assert images97[0]==images97[1]
 return dict(actual_original_model_source=m['status']['actual_model_producer'],actual_independent_reader=m['status']['actual_independent_reader'],actual_compiles=4,actual_links=2,actual_original_model_processes=2,accepted_callbacks=20,completed_calendar_days=0,original_full_CLI_periods_censored=2,original_heat_inventory_negatives_preserved=20,physical_controls_refused=16,maximum_cell_mass_residual_kg_m2=max(r['maximum_cell_mass_residual_kg_m2'] for r in reports),maximum_fixed_origin_mass_residual_kg_m2=max(r['maximum_fixed_origin_mass_residual_kg_m2'] for r in reports),local_O0_O2_whole_prefix_exact=True,separate_native97_baseline_campaign_executed=False,whole_SWAP_energy_qualified=False,compiler_executions=0,model_executions=0)
def selected98():
 p=expected_custody();local,native=[RetainedArchive(p[k]) for k in ['local98','native98']]
 for a in [local,native]:all_members(a)
 lm,nm=local.manifest,native.manifest;assert lm['actual_compiles']==lm['actual_links']==lm['actual_original_model_processes']==2 and lm['actual_E08_trial_calls']==24 and lm['actual_real_E08_water_refusals']==2 and lm['physical_controls_refused']==24
 assert nm['actual_original_native_source']=='4206538249d78db3b801ae22702fc100ab48a324' and nm['actual_original_native_run']==49070010033 and nm['original_jobs_terminal_success']==4 and nm['original_HTTP_regular_members']==4368
 expected=dict(actual_compiles=880,actual_links=8,actual_archive_calls=4,actual_model_processes=4,accepted_corrected_callbacks=40,actual_original_thermal_calls=40,actual_E08_trial_calls=48,actual_E08_positive_calls=44,actual_real_E08_water_refusals=4,physical_controls_refused=48,source_bindings_rederived=40,independent_fresh_controls_refused=48);assert nm['native_counts']==expected
 jobs=load(native,'audit/ORIGINAL_JOBS98.json')['jobs'];assert len(jobs)==4 and all(j['run_id']==49070010033 and j['head_sha']==nm['actual_original_native_source'] and j['conclusion']=='success' and j['status']=='completed' for j in jobs)
 custody=load(native,'audit/ORIGINAL_HTTP_CUSTODY98_V1.json');dataset={};reports={};members=0
 for opt in ['O0','O2']:
  ctx='local-'+opt;prefix=ctx+'/results/';dataset[ctx]={n[len(prefix):]:local.read(n) for n in local.manifest['files'] if n.startswith(prefix) and n.endswith('.bin')};reports[ctx]=load(local,'audit/LOCAL_'+opt+'_FRESH_BALANCE_STATE_CONTROLS98_V1.json');assert reports[ctx]['actual_model_producer']=='68259efeda17cee06d9924415d616ffd4484d6b8' and reports[ctx]['actual_independent_reader_source']=='1f4338a93b3f43303129404c967f9cf289cb6478'
 for aid,row in custody['original_artifacts'].items():
  raw=native.read('native-http/'+aid+'.zip');assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,entry in row['original_HTTP_members'].items():body=z.read(name);assert len(body)==entry['bytes'] and H(body)==entry['sha256'];members+=1
  n=json.loads(z.read('NATIVE98.json'));assert n['actual_source']==nm['actual_original_native_source'] and n['all_compiler_products_fresh_current_host'] and n['historical_compiler_product_ABI_reuse'] is False and n['reused_objects']=={} and n['actual_compiles']==220 and n['actual_links']==2 and n['actual_model_processes']==1
  b=json.loads(z.read('model/BUILD_EXECUTION98.json'));assert b['actual_source']==nm['actual_original_native_source'] and b['original63_manifest_sha256']=='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
  for name,sha in {**b['compiled_objects'],**b['module_sha256']}.items():assert H(z.read('model/'+name))==sha
  assert H(z.read('model/original-build/swap-obj/temperature.o'))==b['original_temperature_object_sha256']
  ctx=row['actual_model_context'];prefix='model/results/';dataset[ctx]={name[len(prefix):]:z.read(name) for name in row['original_HTTP_members'] if name.startswith(prefix) and name.endswith('.bin')};r=json.loads(z.read('PRODUCER_BALANCE_STATE_CONTROLS98_V1.json'));assert r==load(native,'independent-local-fresh/'+ctx+'/FRESH_BALANCE_STATE_CONTROLS98_V1.json') and r['actual_model_producer']==r['actual_independent_reader_source']==nm['actual_original_native_source'];reports[ctx]=r
 assert members==4368 and len(dataset)==6 and all(len(values)==29 for values in dataset.values())
 normalized=[]
 for ctx,r in reports.items():
  assert r['optimization']==ctx.rsplit('-',1)[1] and r['count']==12 and r['actual_original_frame_bindings_rederived']==10 and r['scoped_state']['words']==352 and r['actual_real_E08_water_refusals']==1
  v=copy.deepcopy(r)
  for key in ['actual_model_producer','actual_independent_reader_source','optimization']:v.pop(key)
  normalized.append(v)
 assert all(v==normalized[0] for v in normalized)
 pairs=exact=0
 for left,right in itertools.combinations(sorted(dataset),2):
  assert dataset[left].keys()==dataset[right].keys()
  for name,body in dataset[left].items():pairs+=1;assert body==dataset[right][name];exact+=1
 assert pairs==exact==435;v=dataset['local-O0'];current=frames(v['accepted-conservative-water-heat98.bin'],9801);legacy=frames(v['unpublished-legacy-conduction98.bin'],9800);original=reports['local-O0'];origin=None;maximum_energy=maximum_mass=0.
 for k,(f,l) in enumerate(zip(current,legacy)):
  req=v['e08-request98-'+str(k).zfill(3)+'.bin'];res=v['e08-result98-'+str(k).zfill(3)+'.bin'];stock,result=bind(f,req,res,k);row=sensible(req,res)
  if origin is None:origin=stock
  e,m=origin_gate(origin,stock,result['T1']);maximum_energy=max(maximum_energy,abs(float(e)));maximum_mass=max(maximum_mass,abs(float(m)));row.update(actual_callback=k+1,fixed_origin_energy_residual_J_cm2=float(e),fixed_origin_mass_residual_kg_m2=float(m));assert row==original['reports'][k] and legacy_check(l)==original['unpublished_original_conductive_candidates'][k]
 state=images(*[v[n] for n in ['late98_BEFORE.bin','late98_AFTER_BAD.bin','late98_AFTER_RETRY.bin','late98_VALID_CANDIDATE.bin','late98_RETRY_CANDIDATE.bin','e08-result98-004.bin']],current[4],current[3]);assert state==original['scoped_state']
 negative=sensible(v['late98_BAD_REQUEST.bin'],v['late98_BAD_RESULT.bin']);assert negative==original['negative_actual_E08_mass_trial'] and negative['actual_E08_status']==2 and not negative['produced']
 assert maximum_energy==original['maximum_fixed_origin_energy_residual_J_cm2'] and maximum_mass==original['maximum_fixed_origin_mass_residual_kg_m2']
 return dict(actual_original_native_source=nm['actual_original_native_source'],actual_original_native_run=49070010033,original_native_jobs_terminal_success=4,original_HTTP_members_read=4368,local_counts={k:lm[k] for k in ['actual_compiles','actual_links','actual_original_model_processes','actual_original_thermal_calls','actual_E08_trial_calls','actual_E08_positive_calls','actual_real_E08_water_refusals','accepted_corrected_callbacks','original_full_CLI_periods_censored','completed_calendar_days','physical_controls_refused']},native_counts=expected,all_actual_original_native_products_fresh_current_host=True,historical_cross_host_compiler_product_ABI_reuse=False,six_context_selected_binary_pairs=435,six_context_exact_binary_pairs=435,six_context_unequal_binary_pairs=0,selected_trace_frame_pairs=300,selected_exact_trace_frame_pairs=300,selected_unequal_trace_frame_pairs=0,all_normative_reports_equal_after_only_actual_producer_reader_optimization_identities=True,all_original_and_fresh_report_bodies_preserved=True,all_unique_corrected_and_unpublished_legacy_frames_independently_reaudited=True,combined_corrected_callbacks=60,combined_original_thermal_task2_calls=60,combined_E08_trial_calls=72,combined_E08_positive_calls=66,combined_real_E08_water_refusals=6,combined_unpublished_original_conduction_inventory_negatives_preserved=60,scoped_state_words=352,combined_scoped_refusal_direct_retry_cases=6,all_scoped_refusal_and_retry_image_bytes_exact=True,all_unpublished_valid_candidate_and_direct_retry_result_bytes_exact=True,maximum_cell_energy_residual_J_cm2=original['maximum_cell_energy_residual_J_cm2'],maximum_fixed_origin_energy_residual_J_cm2=maximum_energy,maximum_cell_mass_residual_kg_m2=original['maximum_cell_mass_residual_kg_m2'],maximum_fixed_origin_mass_residual_kg_m2=maximum_mass,maximum_rational_reference_temperature_difference_C=original['maximum_rational_reference_temperature_difference_C'],local_physical_controls_refused=24,native_producer_physical_controls_refused=48,independent_fresh_native_physical_controls_refused=48,total_physical_controls_refused=120,within_interval_accumulated_prefix_drift_controls_preserved=True,original_full_CLI_periods_censored=6,completed_calendar_days=0,original_unchanged95_94_92_90_campaigns_reexecuted=0,full_original_project_energy_corrected=False,production_default_B1_patch_selected=False,universal_private_rollback_qualified=False,declared_fixed_pore_gas_not_historical_airflow_calibration=True,mechanical_pressure_work_Darcy_dissipation_kinetic_gravitational_energy_outside_declared_sensible_model=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0)
