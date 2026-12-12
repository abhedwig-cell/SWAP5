"""Read actual76 admissions and original77 native cold-bare evidence as data."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science75.evidence import archive,load,raw_commit
from tests.nomacro_science77.current_scope import BASE,QUALIFIED_SOURCE
CODE=dict(data='b9208e90dc175b34c8c4cc0c4c79966e652e9211',path='integration/nomacro-science76/AUDIT/SCIENCE76_CODE_ADMISSION_RAW_V1.zip',sha256='2e8b7cb77176e4375c8370134a4dfdf774b088242bb625be98ffee60f012d471')
META=dict(data='4fea828371079039b5dc6e58bfbd33451cbe68ec',path='integration/nomacro-science76/AUDIT/SCIENCE76_METADATA_SCOPE_V1.zip',sha256='3fc3e66c2ad5f12fb98877da7a03dd16edd8158904f7fcf973d8993644cd2c93')
EXPECTED={'FIRST_FAILURE_CUSTODY_V1.json':'b8d326ce1a6a4ba0352b275cf5e3d2ab156f9ba4','LOCAL_CUSTODY_V1.json':'6c3f62bb14642d803d9f8978de7f7bc15943e944','NATIVE_CUSTODY_V1.json':'a5f4fc48dcf1deb1669a49adf494896609975d84'}
COUNTS=dict(committed_intervals=8,local_cells=16,cold_native_image_pairs=4,actual_one_Newton_water_refusals=2,actual_outer_heat_refusals=2,actual_active_gas_donor_refusals=2,exact_direct_retry_images=2,stale_refusals=8,forged_refusals=24)
def canonical76():
 code=archive(CODE);meta=archive(META);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 receipt=json.loads(git('show',BASE+':integration/nomacro-science76/CANONICAL_ADMISSION_RECEIPT.json'))
 assert receipt['actual_code_admission']==ca and ca['M']==ma['P']=='0b0a11d9b408cdefbcd4bfd1f11dab1c32270f37' and ma['M']==BASE
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert ca['premerge_guard_observed_zero_exit_before_separate_merge_call'] and ca['hard_guard_observed_tool_chunk']=='505483'
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='19a0dd' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 for key in ['bounded_temporal_profile_energy_qualified','bounded_long_empirical_endpoint_first_order_trend_qualified','short_ice_temporal_difference_still_unresolved','bounded_active_gas_donor_rollback_qualified','original_default_B1_heat_source_unchanged','original71_failed_Windows_O2_job_still_failure','three_original_sanitizer_compiler_censors_still_censored','two_first73_process_censors_still_censored','original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word','later_native74_energy_integral_low_words_explicitly_preserved','original75_first_compile_failure_preserved','original75_first_low_word_control_assertion_failure_preserved']:assert ca[key]
 assert ca['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and ca['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['whole_SWAP_energy_qualified','runtime_robustness_qualified','universal_private_rollback_qualified','original_B1_heat_defect_established','production_default_heat_repair_selected','native_whole_project_cross_opt_bitwise_qualified','absolute_continuum_accuracy_certified']:assert ca[key] is False
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT76.bin'),ca[label],ca['actual_tree'])
  r=load(code,label+'76.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree'])
  r=load(meta,'METADATA_'+label+'_SCOPE76_V1.json');assert r.pop('actual_metadata_head')==ma[label]
  assert not r['sealed_code_or_science_owner_executed'] and r['compiler_executions']==r['model_executions']==0;scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert git('rev-parse',ca['M']+'^{tree}').decode().strip()==ca['actual_tree'] and git('rev-parse',BASE+'^{tree}').decode().strip()==ma['actual_tree']
 cuts=meta.manifest['automatic_context_cut'];assert set(cuts)=={'METADATA_C_pull_request_LATEST_CONTROL.json','METADATA_M_push_LATEST_CONTROL.json','METADATA_M_pull_request_LATEST_CONTROL.json'}
 for name,cut in cuts.items():
  assert not cut['scientific_PASS'] and cut['actual_model_executions_not_inferred']
  if name!='METADATA_M_pull_request_LATEST_CONTROL.json':assert cut['all_observed_terminal'] and not cut['pending_ordinary_cancel_202']
  for row in cut['pending_ordinary_cancel_202']:assert row['head_sha']==BASE and row['ordinary_cancel_http_status']==202 and row['role']=='NOT_SELECTED_METADATA_ONLY_NOT_NEW_SCIENTIFIC_PASS'
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,all_original_failure_censor_pressure_and_integral_roles_preserved=True,metadata_auto_context_observed_cut_preserved_without_invented_terminal_or_PASS=True,old_closed_owners_executed=False)
def bounded_report(r,native):
 assert r['status']=='BOUNDED77_ACTUAL_REFERENCE_FROZEN_BARE_ATMOSPHERE_COMPLETE_LOCAL_AND_GLOBAL_READ_PASS' and r['counts']==COUNTS
 assert r.get('native_actor',False)==native and r['bounded_cold_bare_atmosphere_actual_water_energy_qualified'] and r['bounded_own_one_Newton_outer_heat_active_gas_rollback_qualified']
 assert r['all_original_energy_and_mass_limits_unchanged'] and r['original_first_O0_O2_radiation_unit_failures_still_failure'] and r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
 for key in ['whole_SWAP_energy_qualified','actual_dynamic_surface_mass_cold_coupling_qualified','actual_original_frozen_material_transport_qualified','production_B1_heat_defect_established','universal_private_rollback_qualified','runtime_robustness_qualified']:assert r[key] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED' and len(r['rows'])==8
 for key in ['local_complete_energy','fixed_origin_local_cumulative_energy','column_complete_interval_energy','fixed_origin_global_complete_energy']:assert 0<=r['maxima'][key]<=1e-5
 assert r['maxima']['unchanged_primitive_interface_max']<=1e-5/1024 and r['maxima']['independent_full_local_interface_sum']<=2e-5/1024+1e-12
 for key in ['independent_atmosphere_component','independent_atmosphere_total','independent_skin_contact_law','independent_empty_skin_closure','actual_skin_interface','actual_interior_conductance_law']:assert 0<=r['maxima'][key]<=1e-5/1024
 for key in ['local_actual_Reference_water','native_vs_inventory_local_water','local_phase_1_mass','fixed_origin_local_phase_1_mass','local_phase_2_mass','fixed_origin_local_phase_2_mass','fixed_origin_global_water','fixed_origin_global_gas']:assert 0<=r['maxima'][key]<=1e-12
 for key in ['explicit_actual_hydraulic_thermal_inventory_representation','independent_piecewise_phase_0','independent_piecewise_phase_1','independent_piecewise_phase_2','independent_actual_liquid_head_reproduction','independent_actual_reference_head_reproduction','actual_hydraulic_phase_total_inventory','actual_phase_ice_inventory']:assert 0<=r['maxima'][key]<=1e-12/16
def selected77():
 ars={}
 for name,expected in EXPECTED.items():
  pin=json.loads(git('show','HEAD:integration/nomacro-science77/'+name));assert pin['data']==expected;ars[name]=archive(pin)
 first,local,native=[ars[n] for n in EXPECTED]
 assert first.manifest['original_O0_O2_first_fixture_failures_still_failure'] and first.manifest['original_helper_runtime_inventory_assertion_still_failure'] and first.manifest['actual_model_processes']==2 and first.manifest['committed_intervals']==0
 assert local.manifest['original_reader_per_primitive_bound_misapplied_to_sum_assertion_still_failure'] and local.manifest['corrected_reader_uses_derived_measured_sum_not_changed_physical_or_primitive_limits']
 for opt in ['O0','O2']:
  r=load(local,'audit/LOCAL_'+opt+'_READ77_V1.json');bounded_report(r,False)
  assert r['actual_producer']=='68992eca85da973aba68c780dc6d3c7f82802190' and r['actual_reader']=='1c19427b6720d70f102fe9764a8e70579111885e'
  assert b"'independent_full_local_interface', 1.3400668433531797e-08, 9.765625e-09" in local.read('audit/ORIGINAL_READER_INTERFACE77_'+opt+'.stderr')
 mf=native.manifest;assert mf['actual_run']==48922593414 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED_SOURCE and mf['selected_jobs_terminal_success']==4
 expected=dict(original_HTTP_packages=4,original_HTTP_members_count=540,actual_compiles=8,actual_links=4,exact_unchanged_physical_objects_reused=152,actual_model_processes=16,actual_Reference_attempts=64,committed_intervals=32,local_cells=64,cold_native_image_pairs=16,actual_one_Newton_water_refusals=8,actual_outer_heat_refusals=8,actual_active_gas_donor_refusals=8,exact_direct_retry_images=8,stale_refusals=32,forged_refusals=96,full_native_image_pair_comparisons=96,exact_native_image_pair_comparisons=96)
 for key,value in expected.items():assert mf[key]==value
 for key in ['bounded_cold_bare_atmosphere_actual_water_energy_qualified','bounded_own_one_Newton_outer_heat_active_gas_rollback_qualified','all_original_physical_and_primitive_limits_unchanged','original_first_O0_O2_radiation_unit_failures_still_failure','original_first_reader_sum_bound_assertion_still_failure','original71_runtime_failure_unresolved','old72_pressure_and74_integral_differences_preserved','short76_ice_temporal_difference_still_unresolved']:assert mf[key]
 selection=json.loads(git('show','HEAD:tests/nomacro_science77/SELECT_NATIVE77.json'));models=selection['source_sha256'];assert len(models)==40
 assert {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-physical-closure/'+p))==sha
 for p in ['tests/nomacro_science77/build77.py','tests/nomacro_science77/native_build77.py','tests/nomacro_science77/read77.py','tests/nomacro_science77/READ_CRITERIA_V1.json']:assert git('show','HEAD:'+p)==native.read('actual-producer-and-reader-source/'+p)
 http=load(native,'audit/ORIGINAL_ARTIFACTS77.json');run=load(native,'audit/ORIGINAL_RUN77.json');jobs=load(native,'audit/ORIGINAL_JOBS77.json')
 assert run['head_sha']==QUALIFIED_SOURCE and run['status']=='completed' and run['conclusion']=='success' and len(jobs['jobs'])==len(http['artifacts'])==4 and all(j['conclusion']=='success' for j in jobs['jobs'])
 reports=[];members=0
 for artifact in http['artifacts']:
  aid=artifact['id'];body=native.read('original-http/'+str(aid)+'.zip');assert len(body)==artifact['size_in_bytes'] and 'sha256:'+H(body)==artifact['digest']
  z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  for name,row in mf['original_HTTP_members'][str(aid)].items():
   b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'] and row['nested_member']==name and row['original_HTTP_member']=='original-http/'+str(aid)+'.zip';members+=1
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ77.json'));assert r==load(native,'audit/FRESH_NATIVE77_'+str(aid)+'.json');bounded_report(r,True)
  assert r['actual_reader']==r['actual_producer']==QUALIFIED_SOURCE
  reports.append(dict(artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==540
 audit=load(native,'audit/NATIVE_IMAGES_AND_CONTROLS77_V1.json');assert len(audit['pairs'])==6 and audit['complete_native_image_pairs']==audit['exact_native_image_pairs']==96
 assert len(audit['controls'])==4
 for entry in audit['controls']:assert all(c['refused'] for c in entry['controls'][:3]) and entry['controls'][3]['greater_than_1000_energy_budgets']
 return dict(actual_native_producer=QUALIFIED_SOURCE,actual_native_run=mf['actual_run'],selected_terminal_success=4,original_HTTP_members_read=members,all_96_selected_image_pairs_exact=True,all_original_physical_and_primitive_limits_unchanged=True,original_first_fixture_and_reader_failures_preserved=True,bounded_cold_bare_atmosphere_energy_and_own_inner_rollback_qualified=True,reports=reports,whole_SWAP_energy_qualified=False,**expected)
