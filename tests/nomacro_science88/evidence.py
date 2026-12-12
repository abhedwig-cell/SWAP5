"""Read exact retained87 admission and actual88 root-point workspace bytes."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science87.evidence import selected87
from tests.nomacro_science88.current_scope import BASE,QUALIFIED
from tests.nomacro_science88.read_workspace88 import validate_images
PINS={'local': {'data': 'b3326ee0001cf974bc662b62fd26f4ef5b4b636a', 'ref': 'refs/heads/codex/nomacro-science88-local-root-point-workspace-data', 'path': 'integration/nomacro-science88/RAW/SCIENCE88_LOCAL_ROOT_DYNAMIC_POINT_SAME_WORKSPACE_RECONSTRUCTION_V1.zip', 'bytes': 778695, 'sha256': '173115315127c2c49eb470e73c7df6fa7902f86e28f9255c60de4de9aeb05d3b', 'logical_files': 328, 'actual_producer': '6bc5eaba82ae4febb322d4aae5996a5b322322a2', 'actual_current_reader': '20e183acb8de53cd94d7feb53321bd822ec92a18', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'native': {'data': '759bb2e1f7ee3f9cb960e8d671555e5a81f27f1a', 'ref': 'refs/heads/codex/nomacro-science88-native-four-data', 'path': 'integration/nomacro-science88/RAW/SCIENCE88_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_ROOT_WORKSPACE_READ_V1.zip', 'bytes': 6216541, 'sha256': 'ed1aacecd6a6f1b982d72ebb91eeb3f8908c7d27478e04b3c6376a9cc242c744', 'logical_files': 90, 'actual_producer': '9ea8eec95400ccb374709105cf60d38c219a02ca', 'actual_independent_reader': '9ea8eec95400ccb374709105cf60d38c219a02ca', 'original_HTTP_members': 440, 'full_diagnostic_image_pair_comparisons': 36, 'exact_diagnostic_image_pair_comparisons': 24, 'all_actual_Git_and_original_nested_member_bytes_read_back': True, 'whole_SWAP_energy_qualified': False}}
CODE87={'data': '21be290c80f8869bf39c882a5c5e082a4f8ffd17', 'ref': 'refs/heads/codex/nomacro-science87-code-admission-data', 'path': 'integration/nomacro-science87/AUDIT/SCIENCE87_CODE_ADMISSION_RAW_V1.zip', 'bytes': 638429, 'sha256': 'def4af32024be173042574adc3548ba55d3070ec15c311d2168e406d5a9fe585', 'logical_files': 257, 'actual_code_M': 'fd4d8fb4eff4258c9755ff6811e74c4c5bcd3f2e', 'actual_C': '02685ad602d529ff6f47e854f1babd9f816b685c', 'actual_S': '8fe94172df89cfb2fbd81fa7779549b3bfc67ca1', 'hard_guard_observed_tool_chunk': 'a10942', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}
META87={'data': '9a55299da50bf1748230d92ff87c77a3d7cdf19e', 'ref': 'refs/heads/codex/nomacro-science87-metadata-scope-data', 'path': 'integration/nomacro-science87/AUDIT/SCIENCE87_METADATA_SCOPE_V1.zip', 'bytes': 90687, 'sha256': 'e0e29699c3156b039938b0d7f5b2c379ce657ea63011e8cd93f5fa5fcee47c17', 'logical_files': 35, 'actual_metadata_M': '3290bedb0d90ef961809f564623807ab9eb84444', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}
COUNTS=dict(actual_backend_calls=4,actual_changed_root_one_Newton_refusals=1,exact_baseline_retry_fresh_pairs=3,exact_base_request_provider_pairs=1,accepted_local_cells_independently_read=2)
def load(a,n):return json.loads(a.read(n))
def canonical87():
 code,meta=RetainedArchive(CODE87),RetainedArchive(META87);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='fd4d8fb4eff4258c9755ff6811e74c4c5bcd3f2e' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='a10942' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='e8a4b7' and meta.manifest['separate_later_merge_performed']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT87.bin'),ca[label],ca['actual_tree']);r=load(code,label+'87.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE87_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED'
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected87_evidence=selected87(),old_closed_owners_executed=False,old_owner_HEAD_projected=False)
def bounded_report(r,native):
 assert r['counts']==COUNTS and r['native_actor']==native
 assert r['actual_root_rates_A_cm_day']==[.001,.002] and r['actual_failed_root_rates_B_cm_day']==[.003,.004]
 assert r['actual_failed_Newton_iterations']==1 and r['actual_failed_backend_headcalc_calls']>=1 and r['actual_failed_observer_status']==6601
 assert [r[k] for k in ['diagnostic_witness_words','base_request_and_provider_words','failed_B_forcing_words']]==[88,136,44]
 assert r['actual_accepted_A_value_packet_cleared_after_failed_B'] and r['same_workspace_direct_retry_without_reset_or_restore'] and r['actual_surface_regime']==2
 assert len(r['actual_surface_mass_kg_m2'])==7 and r['actual_surface_mass_kg_m2'][0]==1 and r['actual_surface_mass_kg_m2'][2]==.001
 assert len(r['actual_point_K'])==2 and all(v>0 for v in r['actual_point_K']) and r['actual_failed_top_flux_cm_day']<0
 for key in ['compiler_executions','model_executions','excluded_pair_actual_selections']:assert r[key]==0
 for key in ['whole_SWAP_energy_qualified','universal_private_rollback_qualified','runtime_robustness_qualified','unmodified_old_heat_periods_repeated']:assert r[key] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['actual_interior_face_product','actual_root_mass_binding','independent_fixed_ice_retention_inventory','independent_full_point_family_Darcy','frozen_point_family_bound_mass','frozen_top_node_K_bound_mass']:assert 0<=r['maxima'][key]<=1e-12/16
 for key in ['local_water_mass_kg_m2','actual_native_vs_inventory_water','whole_soil_column_water_mass_kg_m2','native_integrated_balance_kg_m2','native_rate_balance_kg_m2','native_integrated_vs_inventory_column','native_surface_mass_kg_m2','soil_plus_skin_exterior_mass_kg_m2']:assert 0<=r['maxima'][key]<=1e-12
 assert r['raw_images']['baseline.bin']==r['raw_images']['retry.bin']==r['raw_images']['fresh.bin'] and r['raw_images']['base-before.bin']==r['raw_images']['base-after.bin']
def controls_report(r):
 assert len(r['refused'])==len(set(r['refused']))==47 and r['all_original_source_and_raw_bytes_unchanged']
 assert r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0 and r['whole_SWAP_energy_qualified'] is r['universal_private_rollback_qualified'] is False
def typed_differences(r):
 assert r['affected_profile']=='Ubuntu O2' and r['original_artifact']==16630104864
 assert r['full_diagnostic_pair_comparisons']==36 and r['exact_full_diagnostic_pairs']==24 and r['unequal_full_diagnostic_pairs']==12
 assert r['accepted_witness_different_zero_based_word_offsets']==[19,20,21,22,82,83,84,85] and r['refused_B_different_zero_based_word_offsets']==[25] and len(r['rows'])==12
 assert r['all_other_serialized_words_exact'] and r['serialized_candidate_head_theta_pond_flux_root_surface_point_and_independent_local_mass_fields_exact'] and r['profile_local_baseline_retry_pristine_full_images_exact']
 assert r['source_level_cause']=='NOT_ESTABLISHED' and r['whole_project_cross_opt_bitwise_qualified'] is False and r['original_failed_B_remains_refused']
 for v in r['maximum_accepted_absolute_mass_differences_kg_m2'].values():assert 0<v<=1e-12/16
def physical_bytes(images,layout,report):
 actual=validate_images(images,layout)
 for key,value in actual.items():assert report[key]==value,('actual raw physical witness differs from report',key)
 for name,body in images.items():assert report['raw_images'][name]==dict(bytes=len(body),sha256=H(body))
def selected88():
 local,native=[RetainedArchive(PINS[k]) for k in ['local','native']]
 for ar in [local,native]:
  for name in ar.manifest['files']:ar.read(name)
 lm=local.manifest;assert lm['actual_producer']=='6bc5eaba82ae4febb322d4aae5996a5b322322a2' and lm['actual_current_reader']=='20e183acb8de53cd94d7feb53321bd822ec92a18'
 assert lm['counts']['coherent_reader_controls_refused']==94 and lm['local_cross_optimization_exact']==6
 assert lm['original_reader_import_failures_preserved'] and lm['original_unrounded_rational_equals_quad_assertion_failures_preserved']
 layout=json.loads(git('show',QUALIFIED+':tests/nomacro_science88/WITNESS_LAYOUT_V1.json'));names=['baseline.bin','retry.bin','fresh.bin','base-before.bin','base-after.bin','failed-B.bin']
 for opt in ['O0','O2']:
  r=load(local,'audit/LOCAL_'+opt+'_CONTROLS88_V1-BASELINE.json');bounded_report(r,False);controls_report(load(local,'audit/LOCAL_'+opt+'_CONTROLS88_V1.json'))
  physical_bytes({n:local.read('local-'+opt+'/'+n) for n in names},layout,r)
 mf=native.manifest;assert mf['actual_run']==49006852387 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 facts=dict(original_HTTP_packages=4,original_HTTP_members_count=440,actual_compiles=4,actual_links=4,exact_qualified_same_host_native87_objects_reused=100,actual_model_processes=4,actual_backend_calls=16,actual_changed_root_one_Newton_refusals=4,exact_baseline_retry_pristine_witness_pairs=12,exact_base_request_and_provider_pairs=4,accepted_local_cells_independently_read=8,full_diagnostic_image_pair_comparisons=36,exact_diagnostic_image_pair_comparisons=24,physical_reader_controls_refused=188)
 for k,v in facts.items():assert mf[k]==v,k
 typed=load(native,'audit/ORIGINAL_NATIVE_RESIDUAL_DIFFERENCES88_V1.json');typed_differences(typed);assert typed==mf['original_native_residual_diagnostic_differences']
 run=load(native,'audit/ORIGINAL_RUN88.json');jobs=load(native,'audit/ORIGINAL_JOBS88.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS88.json')
 assert run['head_sha']==QUALIFIED and run['id']==49006852387 and run['conclusion']=='success'
 assert len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==QUALIFIED and j['run_id']==49006852387 and j['conclusion']=='success' for j in jobs['jobs'])
 models=json.loads(git('show',QUALIFIED+':tests/nomacro_science88/SELECT_NATIVE88.json'))['source_sha256'];assert len(models)==26 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 reports=[];members=0;packages={}
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;packages[aid]=z
  for name,row in mf['original_HTTP_members'][str(aid)].items():body=z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];members+=1
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ88.json'));assert r==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_READ88.json');bounded_report(r,True);assert r['actual_reader']==r['actual_producer']==QUALIFIED
  physical_bytes({n:z.read(n) for n in names},layout,r)
  c=json.loads(z.read('PRODUCER_READER_CONTROLS88.json'));assert c==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_CONTROLS88.json');controls_report(c)
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED and b['actual_compiles']==b['actual_links']==b['actual_model_processes']==1 and b['actual_backend_calls']==4 and len(b['reused_objects'])==25
  reports.append(dict(original_artifact=aid,optimization=r['optimization'],maxima=r['maxima'],counts=r['counts']))
 assert members==440
 fresh=load(native,'audit/FOUR_NATIVE_FRESH_READ88_V1.json');assert len(fresh['comparisons'])==36 and fresh['exact_diagnostic_image_pair_comparisons']==24
 for pair in fresh['comparisons']:
  a,b=[packages[pair[k]].read(pair['path']) for k in ['left','right']];changed=[j//8 for j in range(0,len(a),8) if a[j:j+8]!=b[j:j+8]];assert (a==b)==pair['exact'] and changed==pair['different_zero_based_word_offsets']
 return dict(actual_native_source=QUALIFIED,actual_native_run=49006852387,selected_native_jobs_terminal_success=4,original_HTTP_members_read=440,full_diagnostic_image_pair_comparisons=36,exact_diagnostic_image_pair_comparisons=24,unequal_diagnostic_image_pair_comparisons=12,actual_native_backend_calls=16,actual_changed_root_one_Newton_refusals=4,exact_profile_local_baseline_retry_pristine_witness_pairs=12,exact_base_request_and_provider_pairs=4,accepted_local_cells_independently_read=8,reader_physical_corruptions_refused=188,original_reader_import_and_rational_quad_refusals_preserved=True,original_native_residual_diagnostic_differences=typed,unchanged_complete_energy87_qualification_reused=True,native_diagnostic_bitwise_equal_across_profiles=False,all_original_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False,reports=reports)
