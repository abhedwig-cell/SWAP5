"""Read actual86 admission and actual87 source-bound energy/model/read-only bytes."""
import io,json,struct,zipfile
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science86.evidence import selected86
from tests.nomacro_science87.current_scope import BASE,QUALIFIED,MODEL_SOURCE
PINS={'pilot': {'data': 'df7753e5465c28e6d0538fa41b9aabfab08a3721', 'ref': 'refs/heads/codex/nomacro-science87-local-root-point-pilot-data-v2', 'path': 'integration/nomacro-science87/RAW/SCIENCE87_LOCAL_ONE_INTERVAL_ROOT_DYNAMIC_FROZEN_SURFACE_COMPLETE_ENERGY_PILOT_V1.zip', 'bytes': 1507352, 'sha256': 'dcadb755abec32702d869f9441867906c2ec1dcb77f7bd170b28209a5e871c5a', 'logical_files': 213, 'actual_producer': '73a722ccfc0e96c4004ae66239bbec0faf238ed9', 'actual_first_reader': '23119dc054ed64139fb7101177ff4ea93cc204ab', 'actual_current_reader': '0b268fc78c5193e1a1456de6d99e3d283954dcc4', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'local': {'data': 'aa2f71e868e7ad8aa1ea3b9102d04e6e83b1353c', 'ref': 'refs/heads/codex/nomacro-science87-local-persistent-root-point-data', 'path': 'integration/nomacro-science87/RAW/SCIENCE87_LOCAL_PERSISTENT_ROOT_DYNAMIC_FROZEN_SURFACE_COMPLETE_ENERGY_CHAINED_COLD_AND_REAL_REFUSAL_RETRY_V1.zip', 'bytes': 2469335, 'sha256': '4ac7741c18c35cbac11260f20b9eda188641ade100b49c0fbc9bd565fd090dc8', 'logical_files': 430, 'actual_producer': '224a1cb41eb62609701825f3498cd1a81f850871', 'actual_first_reader': 'ec6422b5fe155422bd5331dd2ca8922733b83293', 'actual_current_reader': 'ea2e4dcc3454e1e6ef8b4a04f44643a11c3bba5a', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'native': {'data': '3c593d55e16e8b10432d32bad1dc24d09ca04890', 'ref': 'refs/heads/codex/nomacro-science87-native-four-qualified-data', 'path': 'integration/nomacro-science87/RAW/SCIENCE87_FOUR_ORIGINAL_NATIVE_MODELS_AND_CORRECTED_READ_ONLY_HOST_QUALIFICATION_V1.zip', 'bytes': 175928, 'sha256': '106a64406295d2b3a30dbd4c7b1019b5501d1039c24d355fa92506a288249b7c', 'logical_files': 155, 'actual_original_model_source': '7c66ccd7c478dd05b52efdec02e3c267051b7370', 'actual_corrected_readonly_source': '69cb8290d14f19854e458eb278897e7e2add7948', 'original_native_jobs_remain_failure': True, 'corrected_host_readonly_jobs_terminal_success': 4, 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_nested_member_bytes_read_back': True}}
CODE86={'data': '54c7e4d3d9536a5132e5c9f40e0cb13b67f4cf90', 'path': 'integration/nomacro-science86/AUDIT/SCIENCE86_CODE_ADMISSION_RAW_V1.zip', 'sha256': '681f74415a61000bf3ee3a8acf06528827d8fdf7778439e5e7037c867adf0b6a'}
META86={'data': 'a59e15a45dcd298bfed8d529bda5b1eccc54e8b6', 'path': 'integration/nomacro-science86/AUDIT/SCIENCE86_METADATA_SCOPE_V1.zip', 'sha256': 'b8db1402cf674eb05305739140d5d7871d55d0630bad0833e33f80839ac4f1a8'}
COUNTS=dict(committed_intervals=10,local_cells=20,cold_native_image_pairs=8,actual_one_Newton_water_refusals=2,actual_outer_heat_refusals=2,actual_active_gas_donor_refusals=2,incoming_gas_probe_not_selected=0,exact_direct_retry_images=2,stale_refusals=10,forged_refusals=30)
def load(ar,name):return json.loads(ar.read(name))
def canonical86():
 code,meta=RetainedArchive(CODE86),RetainedArchive(META86);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='bd9f3f07b48bb0857fb73cee4497e0fd58866c2f' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='43a917' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='1180a5' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT86.bin'),ca[label],ca['actual_tree']);r=load(code,label+'86.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE86_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['prior_failure_and_unresolved_roles']['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 inherited=selected86() # Immutable evidence reader only; never current_scope85/verify85.
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected86_evidence=inherited,old_closed_owners_executed=False,old_owner_HEAD_projected=False,original_pending_automatic_observation_cut_preserved=True)



def bounded_report(r,native):
 assert r['counts']==COUNTS and r.get('native_actor',False)==native and r['same_actual_solve_observer_bindings_refused']==12 and r['additional_solver_or_heat_calls_for_observer_controls']==0
 assert r['all_original_energy_and_mass_limits_unchanged'] and r['original_default_B1_heat_source_unchanged'] and r['own_hot_chained_cold_native_images_exact']
 assert r['bounded_persistent_combined_root_point_complete_energy_qualified'] and r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
 for key in ['whole_SWAP_energy_qualified','actual_original_frozen_material_transport_qualified','production_B1_heat_defect_established','universal_private_rollback_qualified','runtime_robustness_qualified','native_four_qualified']:assert r[key] is False,key
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED' and len(r['rows'])==10
 for key in ['local_actual_Reference_water','native_vs_inventory_local_water','actual_surface_native_mass_balance','actual_surface_extensive_mass_balance','local_phase_1_mass','local_phase_2_mass','fixed_origin_global_water','fixed_origin_global_gas']:assert 0<=r['maxima'][key]<=1e-12,key
 for key in ['actual_root_provider_mass_receipt','actual_root_liquid_caloric_port','explicit_actual_hydraulic_thermal_inventory_representation','independent_full_point_family_boundary_Darcy']:assert 0<=r['maxima'][key]<=1e-12/16,key
 for key in ['local_complete_energy','column_complete_interval_energy','fixed_origin_global_complete_energy','fixed_origin_local_cumulative_energy']:assert 0<=r['maxima'][key]<=1e-5,key
 for key in ['independent_liquid_skin_complete_energy','unchanged_primitive_interface_max']:assert 0<=r['maxima'][key]<=1e-5/1024,key
 for row in r['rows']:
  assert row['actual_root_rates_cm_day']==[.001,.002] and all(v>0 for v in row['actual_root_sink_kg_m2']) and row['old81_and85_same_actual_combined_request_refused']
  assert len(row['outgoing_root_liquid_enthalpy_J_m2'])==2 and all(abs(v)>0 for v in row['outgoing_root_liquid_enthalpy_J_m2'])

def controls_report(r,native):
 assert len(r['refused'])==36 and r['all_original_source_and_raw_bytes_unchanged'] and r['full_baseline_report_exact_after_controls']
 assert r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0 and r['whole_SWAP_energy_qualified'] is r['universal_private_rollback_qualified'] is False
 if native:assert r['positive_control_reports_kept_in_memory']

def readonly_receipt(r):
 assert r['actual_reader']==QUALIFIED and r['actual_original_producer']==MODEL_SOURCE
 assert r['original_native_jobs_remain_failure'] and r['original_regular_members_read_and_unchanged']==151 and r['corrected_physical_recovery_and_cold_controls_refused']==36
 assert r['only_explicit_Git_children_permitted'] and r['observed_child_commands']
 allowed={'show','status','diff','rev-parse','ls-tree','cat-file','for-each-ref','merge-base','fetch'}
 assert all(Path(cmd[0]).name.lower() in ['git','git.exe'] and cmd[1] in allowed for cmd in r['observed_child_commands'])
 assert r['compiler_executions']==r['model_executions']==r['new_heat_periods']==r['excluded_pair_actual_selections']==0
 assert r['corrected_immutable_directory_guard_tested_with_output_inside_input_directory'] and r['only_declared_new_control_output_added']
 d=r['original'];assert d['original_profile_matches_current_host'] and d['original_job_conclusion']=='failure' and d['original_final_control_inventory_step']=='failure' and d['original_model_and_independent_read_steps']=='success'

def selected87():
 ars={k:RetainedArchive(p) for k,p in PINS.items()}
 for ar in ars.values():
  for name in ar.manifest['files']:ar.read(name)
 pilot,local,native=[ars[k] for k in ['pilot','local','native']];pm,lm,nm=[a.manifest for a in [pilot,local,native]]
 assert pm['actual_producer']=='73a722ccfc0e96c4004ae66239bbec0faf238ed9' and pm['physical_reader_controls_refused']==22 and pm['committed_intervals']==1 and pm['actual_compiles']==2 and pm['exact_qualified85_objects_reused']==39
 refusal=load(pilot,'audit/FIRST_PILOT_RETAINER_LOCATOR_REFUSAL87_V1.json');assert refusal['observed_exit_code']==1 and refusal['all_original_member_readback'] is False and refusal['scientific_qualification_from_this_retention_attempt'] is False
 failed=git('show',refusal['data']+':'+refusal['path']);assert len(failed)==refusal['bytes'] and H(failed)==refusal['sha256'] and zipfile.ZipFile(io.BytesIO(failed)).testzip() is None
 assert lm['actual_producer']=='224a1cb41eb62609701825f3498cd1a81f850871' and lm['actual_compiles']==3 and lm['actual_links']==2 and lm['actual_model_processes']==12 and lm['committed_intervals']==20 and lm['independent_local_cells']==40
 assert lm['exact_qualified85_objects_reused']==78 and lm['exact_qualified_pilot_O0_observer_reused']==1 and lm['physical_reader_controls_refused']==72 and lm['exact_own_hot_chained_cold_native_image_pairs']==16
 assert lm['full_O0_O2_native_image_pair_comparisons']==lm['exact_full_O0_O2_native_image_pairs']==20 and lm['exact_original_pilot_O0_before_and_accepted_images']==2
 for opt in ['O0','O2']:
  r=load(local,'audit/PERSISTENT_'+opt+'_READ87_V1.json');bounded_report(r,False);controls_report(load(local,'audit/PERSISTENT_'+opt+'_CONTROLS87_V1.json'),False)
  assert r['actual_producer']==lm['actual_producer'] and r['actual_reader']==lm['actual_first_independent_reader']
 assert nm['actual_original_model_source']==MODEL_SOURCE and nm['actual_corrected_readonly_source']==QUALIFIED and nm['actual_original_model_run']==48998246720 and nm['actual_corrected_readonly_run']==49000086788
 facts=dict(original_selected_native_jobs_terminal_failure=4,original_selected_native_jobs_terminal_success=0,original_model_steps_terminal_success=4,original_independent_full_energy_read_steps_terminal_success=4,corrected_selected_host_readonly_jobs_terminal_success=4,original_HTTP_members_count=604,corrected_readonly_HTTP_members_count=12,actual_original_compiles=8,actual_original_links=4,exact_qualified_native85_objects_reused=156,actual_original_model_processes=24,committed_original_intervals=40,independent_local_cells=80,exact_profile_local_hot_chained_cold_native_image_pairs=32,actual_same_solve_observer_bindings_refused=48,corrected_physical_reader_controls_refused=144,full_cross_profile_native_image_pair_comparisons=120,exact_full_cross_profile_native_image_pairs=120)
 for key,value in facts.items():assert nm[key]==value,key
 assert nm['original_final_control_inventory_failures_preserved'] and nm['corrected_readonly_compiler_executions']==nm['corrected_readonly_model_executions']==nm['corrected_readonly_new_heat_periods']==0
 models=json.loads(git('show',QUALIFIED+':tests/nomacro_science87/SELECT_NATIVE87.json'))['source_sha256'];assert len(models)==41 and models==json.loads(git('show',MODEL_SOURCE+':tests/nomacro_science87/SELECT_NATIVE87.json'))['source_sha256']
 assert {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-qualified-physical-closure-Git-LF/'+p))==sha
 run=load(native,'audit/ORIGINAL_READONLY_RUN87.json');jobs=load(native,'audit/ORIGINAL_READONLY_JOBS87.json');arts=load(native,'audit/ORIGINAL_READONLY_ARTIFACTS87.json')
 assert run['id']==49000086788 and run['head_sha']==QUALIFIED and run['conclusion']=='success' and len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in jobs['jobs'])
 reports=[];seen=set();count=0
 for a in arts['artifacts']:
  aid=a['id'];assert a['workflow_run']['head_sha']==QUALIFIED and a['workflow_run']['repository_id']==a['workflow_run']['head_repository_id']==1357193305
  raw=native.read('corrected-readonly-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in nm['corrected_readonly_HTTP_members'][str(aid)].items():b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'];count+=1
  names={Path(n).name:n for n in z.namelist() if not n.endswith('/')};r=json.loads(z.read(names['CURRENT_INDEPENDENT_READ87.json']));c=json.loads(z.read(names['CORRECTED_CURRENT_CONTROLS87.json']));receipt=json.loads(z.read(names['READ_ONLY87_RESULT.json']))
  bounded_report(r,True);controls_report(c,True);readonly_receipt(receipt);assert r['actual_reader']==c['actual_reader']==receipt['actual_reader']==QUALIFIED and r['actual_producer']==MODEL_SOURCE
  desc=receipt['original'];old=desc['original_artifact'];oid=old['id'];seen.add(oid)
  assert desc['original_job_conclusion']=='failure' and desc['original_model_and_independent_read_steps']=='success' and desc['original_final_control_inventory_step']=='failure' and desc['original_profile_matches_current_host']
  assert receipt['original_native_jobs_remain_failure'] and receipt['only_explicit_Git_children_permitted'] and receipt['observed_child_commands'] and all(Path(cmd[0]).name.lower() in ['git','git.exe'] for cmd in receipt['observed_child_commands'])
  assert receipt['compiler_executions']==receipt['model_executions']==receipt['new_heat_periods']==0 and receipt['corrected_physical_recovery_and_cold_controls_refused']==36 and receipt['corrected_immutable_directory_guard_tested_with_output_inside_input_directory']
  original=native.read('original-http/'+str(oid)+'.zip');assert len(original)==old['size_in_bytes'] and 'sha256:'+H(original)==old['digest'];oz=zipfile.ZipFile(io.BytesIO(original));assert oz.testzip() is None
  for name,row in nm['original_HTTP_members'][str(oid)].items():b=oz.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
  before=json.loads(oz.read('PRODUCER_READER_CONTROLS87-BASELINE.json'));after=json.loads(oz.read('PRODUCER_READER_CONTROLS87-AFTER.json'));first=json.loads(oz.read('PRODUCER_INDEPENDENT_READ87.json'));assert first==before==after
  aa,bb=dict(first),dict(r);assert aa.pop('actual_reader')==MODEL_SOURCE and bb.pop('actual_reader')==QUALIFIED and aa==bb
  reports.append(dict(original_model_artifact=oid,corrected_readonly_artifact=aid,profile=old['name'],counts=r['counts'],maxima=r['maxima']))
 assert len(seen)==4 and count==12 and sum(len(nm['original_HTTP_members'][str(a)]) for a in seen)==604
 unit=json.loads(git('show','HEAD:integration/nomacro-science87/ORIGINAL_SOIL_HEAT_UNIT_LABEL_ERROR_V1.json'));assert unit['actual_source_soil_heat_values']==[500,-200,300] and unit['all_original_independent_readers_used_integrated_J_per_m2'] and unit['incorrectly_labelled_500W_per_m2_soil_power_condition']=='NOT_SELECTED_NOT_QUALIFIED'
 for key in ['source_model_inputs_changed','physical_equations_changed','mass_or_energy_limits_changed','numerical_results_changed','production_B1_heat_defect_established','whole_SWAP_energy_qualified']:assert unit[key] is False
 return dict(actual_original_model_source=MODEL_SOURCE,actual_original_model_run=48998246720,actual_corrected_readonly_source=QUALIFIED,actual_corrected_readonly_run=49000086788,original_native_jobs_terminal_failure=4,original_native_jobs_terminal_success=0,original_model_and_independent_read_steps_terminal_success=4,corrected_host_readonly_jobs_terminal_success=4,original_HTTP_members_read=604,corrected_readonly_HTTP_members_read=12,native_primary_intervals=40,native_independent_local_cells=80,native_exact_own_hot_chained_cold_image_pairs=32,native_corrected_physical_controls_refused=144,native_same_actual_solve_observer_bindings_refused=48,additional_solver_or_heat_calls_for_observer_controls=0,full_native_state_image_pair_comparisons=120,exact_full_native_state_image_pair_comparisons=120,actual_soil_heat_J_m2_per_cell_per_interval=[500,-200,300],original_mistyped_500W_condition='NOT_SELECTED_NOT_QUALIFIED',original_pilot_refusal_roles_preserved=True,original_native_inventory_control_failures_preserved=True,earlier86_native_residual_differences_not_promoted=True,all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_rollback_qualified=False,runtime_robustness_qualified=False,reports=reports)
