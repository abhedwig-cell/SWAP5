"""Read immutable actual85 admission and original86 root workspace science; no closed owner."""
import io,json,struct,zipfile
from fractions import Fraction as F
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science85.evidence import selected85
from tests.nomacro_science86.current_scope import BASE,QUALIFIED
PINS={'local': {'data': 'b531d04a286dfd206740a442109c2e66b8047510', 'ref': 'refs/heads/codex/nomacro-science86-local-root-workspace-data', 'path': 'integration/nomacro-science86/RAW/SCIENCE86_LOCAL_ACTIVE_ROOT_SAME_WORKSPACE_RECONSTRUCTION_V1.zip', 'bytes': 702349, 'sha256': '4ae7cf636b969cd1869458db4cbbe6cd1cc09ca88c5f9fa70c6c54801f85f983', 'logical_files': 271, 'actual_producer': '602bb0cfb5390c13d201dca0fc4690267bf9fe95', 'actual_first_failed_reader': 'f1842f6c2134c91735f504652b3466ba6c0d8a10', 'actual_first_corrected_reader': '94ca6294b609c57b7c19e690eaa935aaaa15bb71', 'actual_current_reader': 'ac82ac5af5302a7991dbdbda7accdc86249f189b', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'native': {'data': 'ac72f96376ecff4d332d532cfaf6fa9447eba392', 'ref': 'refs/heads/codex/nomacro-science86-native-four-data', 'path': 'integration/nomacro-science86/RAW/SCIENCE86_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_ROOT_WORKSPACE_READ_V1.zip', 'bytes': 5804548, 'sha256': '747936f8f6222ee4397708014119cf329a36626cd00a2f10eb8c29955b7451c7', 'logical_files': 96, 'actual_producer': 'c8edbe105964aecb8dabcecd825c0bb63317db54', 'actual_independent_reader': 'c8edbe105964aecb8dabcecd825c0bb63317db54', 'original_HTTP_members': 432, 'full_diagnostic_image_pair_comparisons': 36, 'exact_diagnostic_image_pair_comparisons': 27, 'all_actual_Git_and_original_nested_member_bytes_read_back': True, 'whole_SWAP_energy_qualified': False}}
CODE85={'data': '327fdf60a14a4a65a38f2369d91e9893549d1dab', 'path': 'integration/nomacro-science85/AUDIT/SCIENCE85_CODE_ADMISSION_RAW_V1.zip', 'sha256': '83c29df4cbe9944eebbd8cd5c4fd35cc1406f36d6af5e9d8353a47eb79723c42'}
META85={'data': '37a609ecec538053b176ad58fe264bb1fa63ba4a', 'path': 'integration/nomacro-science85/AUDIT/SCIENCE85_METADATA_SCOPE_V1.zip', 'sha256': '579b5a962c32a733ef23f061d5c97648c828114a137933f8351a2d306b8eb373'}
COUNTS=dict(actual_backend_calls=4,actual_changed_root_one_Newton_refusals=1,exact_baseline_retry_fresh_pairs=3,exact_base_request_provider_pairs=1,accepted_local_cells_independently_read=2)
def load(ar,name):return json.loads(ar.read(name))

def canonical85():
 code,meta=RetainedArchive(CODE85),RetainedArchive(META85);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='053c97f841d845cdab968447938b727b41d2a88c' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='f6a8ec' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='06d8a3' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT85.bin'),ca[label],ca['actual_tree']);r=load(code,label+'85.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE85_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['prior_failure_and_unresolved_roles']['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 inherited=selected85() # Immutable evidence reader only; never current_scope85/verify85.
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected85_evidence=inherited,old_closed_owners_executed=False,old_owner_HEAD_projected=False,original_pending_automatic_observation_cut_preserved=True)


def bounded_report(r,native):
 assert r['counts']==COUNTS and r['native_actor']==native
 assert r['actual_root_rates_A_cm_day']==[.001,.002] and r['actual_failed_root_rates_B_cm_day']==[.003,.004]
 assert len(r['actual_root_mass_kg_m2'])==2 and all(v>0 for v in r['actual_root_mass_kg_m2'])
 assert r['actual_failed_backend_headcalc_calls']>=1 and r['actual_failed_Newton_iterations']==1 and r['actual_failed_observer_status']==6601
 assert r['diagnostic_witness_words']==63 and r['base_request_and_provider_words']==110 and r['failed_B_forcing_words']==14
 assert r['actual_accepted_A_value_packet_cleared_after_failed_B'] and r['same_workspace_direct_retry_without_reset_or_restore']
 for key in ['compiler_executions','model_executions','excluded_pair_actual_selections']:assert r[key]==0
 for key in ['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','unmodified_old_heat_periods_repeated']:assert r[key] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['actual_interior_face_product','actual_root_mass_binding','independent_fixed_ice_retention_inventory']:assert 0<=r['maxima'][key]<=1e-12/16
 for key in ['local_water_mass_kg_m2','actual_native_vs_inventory_water','whole_column_water_mass_kg_m2','native_integrated_balance_kg_m2','native_rate_balance_kg_m2','native_integrated_vs_inventory_column']:assert 0<=r['maxima'][key]<=1e-12
 assert set(r['raw_images'])=={'baseline.bin','retry.bin','fresh.bin','base-before.bin','base-after.bin','failed-B.bin'}
 assert r['raw_images']['baseline.bin']==r['raw_images']['retry.bin']==r['raw_images']['fresh.bin'] and r['raw_images']['base-before.bin']==r['raw_images']['base-after.bin']

def controls_report(r):
 assert len(r['refused'])==len(set(r['refused']))==27 and r['all_original_source_and_raw_bytes_unchanged']
 assert r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0 and r['whole_SWAP_energy_qualified'] is r['universal_private_rollback_qualified'] is False

def typed_differences(r):
 assert r['affected_profile']=='Ubuntu O2' and r['original_artifact']==16623976048
 assert r['full_diagnostic_pair_comparisons']==36 and r['exact_full_diagnostic_pairs']==27 and r['unequal_full_diagnostic_pairs']==9
 assert r['different_zero_based_word_offsets']==[17,18,19,59,60] and len(r['rows'])==9
 assert r['all_other_serialized_words_exact'] and r['serialized_candidate_head_theta_flux_root_and_independent_local_mass_fields_exact'] and r['profile_local_baseline_retry_pristine_full_images_exact']
 assert r['source_level_cause']=='NOT_ESTABLISHED' and r['whole_project_cross_opt_bitwise_qualified'] is False
 assert r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0 and r['whole_SWAP_energy_qualified'] is False
 for v in r['maximum_absolute_mass_differences_kg_m2'].values():assert 0<v<=1e-12/16

def selected86():
 archives={k:RetainedArchive(v) for k,v in PINS.items()}
 for ar in archives.values():
  for name in ar.manifest['files']:ar.read(name)
 local,native=archives['local'],archives['native'];lm=local.manifest
 assert lm['actual_producer']=='602bb0cfb5390c13d201dca0fc4690267bf9fe95' and lm['actual_first_failed_reader']=='f1842f6c2134c91735f504652b3466ba6c0d8a10'
 assert lm['actual_first_corrected_reader']=='94ca6294b609c57b7c19e690eaa935aaaa15bb71' and lm['actual_current_reader']=='ac82ac5af5302a7991dbdbda7accdc86249f189b'
 failure=load(local,'audit/FIRST_READER86_FAILURE_CUSTODY_V1.json');assert failure['original_observed_exit_code']==1 and failure['original_observed_tool_chunk']=='5ca14a' and failure['additional_model_executions']==failure['additional_compiler_executions']==0 and failure['original_decoded_tool_observation_and_recaptured_stderr_not_conflated']
 assert H(local.read('audit/FIRST_READER86_UNCHANGED_RECAPTURE.stderr'))==failure['recaptured_stderr_sha256']=='78a59a147b4ec0864fedd4c828de47f4981fe1f8dd9ed407fb17a3f0e8e04d97'
 assert b'AssertionError: (0, 22)' in local.read('audit/FIRST_READER86_UNCHANGED_RECAPTURE.stderr')
 assert lm['exact_full_O0_O2_diagnostic_pairs']==6 and lm['physical_reader_controls_refused']==54 and lm['original_first_reader_literal_promotion_refusal_preserved']
 for opt in ['O0','O2']:
  r=load(local,'audit/LOCAL_'+opt+'_READ86_V3.json');bounded_report(r,False);assert r['actual_reader']==lm['actual_current_reader'] and r['actual_producer']==lm['actual_producer']
  controls_report(load(local,'audit/LOCAL_'+opt+'_CONTROLS86_V3.json'))
 mf=native.manifest;assert mf['actual_run']==48990438879 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 for key,value in dict(original_HTTP_packages=4,original_HTTP_members_count=432,actual_compiles=4,actual_links=4,exact_qualified_same_host_native85_objects_reused=100,actual_model_processes=4,actual_backend_calls=16,actual_changed_root_one_Newton_refusals=4,exact_baseline_retry_pristine_witness_pairs=12,exact_base_request_and_provider_pairs=4,accepted_local_cells_independently_read=8,full_diagnostic_image_pair_comparisons=36,exact_diagnostic_image_pair_comparisons=27,physical_reader_controls_refused=108).items():assert mf[key]==value
 assert mf['native_diagnostic_bitwise_equal_across_profiles'] is False and mf['diagnostic_images_not_restart_envelopes']
 typed=load(native,'audit/ORIGINAL_NATIVE_RESIDUAL_DIFFERENCES86_V1.json');assert typed==mf['original_native_residual_diagnostic_differences'];typed_differences(typed)
 models=json.loads(git('show',QUALIFIED+':tests/nomacro_science86/SELECT_NATIVE86.json'))['source_sha256'];assert len(models)==26 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-physical-closure/'+p))==sha
 run=load(native,'audit/ORIGINAL_RUN86.json');jobs=load(native,'audit/ORIGINAL_JOBS86.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS86.json')
 assert run['head_sha']==QUALIFIED and run['id']==48990438879 and run['status']=='completed' and run['conclusion']=='success'
 assert len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in jobs['jobs'])
 reports=[];members=0;packages={}
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;packages[aid]=z
  for name,row in mf['original_HTTP_members'][str(aid)].items():b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'];members+=1
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED and b['actual_compiles']==b['actual_links']==b['actual_model_processes']==1 and b['actual_backend_calls']==4 and len(b['reused_objects'])==25
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ86.json'));assert r==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_READ86.json');bounded_report(r,True);assert r['actual_reader']==r['actual_producer']==QUALIFIED
  controls=json.loads(z.read('PRODUCER_READER_CONTROLS86.json'));assert controls==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_CONTROLS86.json');controls_report(controls)
  reports.append(dict(original_artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==432
 fresh=load(native,'audit/FOUR_NATIVE_FRESH_READ86_V1.json');assert fresh['full_diagnostic_image_pair_comparisons']==36 and fresh['exact_diagnostic_image_pair_comparisons']==27 and len(fresh['comparisons'])==36
 unequal=[v for v in fresh['comparisons'] if not v['exact']];assert len(unequal)==9
 for pair in unequal:
  a,b=[packages[pair[k]].read(pair['path']) for k in ['left','right']];assert len(a)==len(b)==63*8
  changed=[j//8 for j in range(0,len(a),8) if a[j:j+8]!=b[j:j+8]];assert changed==pair['different_zero_based_word_offsets']==[17,18,19,59,60]
  assert pair['left']==16623976048 and pair['right'] in [16623451671,16623342570,16623208538]
 return dict(actual_native_source=QUALIFIED,actual_native_run=48990438879,selected_native_jobs_terminal_success=4,original_HTTP_members_read=432,full_diagnostic_image_pair_comparisons=36,exact_diagnostic_image_pair_comparisons=27,unequal_diagnostic_image_pair_comparisons=9,actual_native_backend_calls=16,actual_changed_root_one_Newton_refusals=4,exact_profile_local_baseline_retry_pristine_witness_pairs=12,exact_base_request_and_provider_pairs=4,accepted_local_cells_independently_read=8,reader_physical_corruptions_refused=108,all_prior_SRC_app_reference_bodies_literal=True,unchanged_complete_energy85_qualification_reused=True,original86_first_reader_literal_promotion_refusal_preserved=True,original_native_residual_diagnostic_differences=typed,diagnostic_images_not_restart_envelopes=True,native_diagnostic_bitwise_equal_across_profiles=False,all_original_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False,reports=reports)
