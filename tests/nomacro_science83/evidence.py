"""Read immutable actual82 admission and original83 science; no closed owner."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science82.evidence import selected82
from tests.nomacro_science83.current_scope import BASE,QUALIFIED
PINS={'pilot': {'data': '07b5d4b92048ea4ca2800b5c45c52ea9e0b22bff', 'ref': 'refs/heads/codex/nomacro-science83-local-exhaustion-pilot-data', 'path': 'integration/nomacro-science83/RAW/SCIENCE83_LOCAL_ONE_INTERVAL_ICE_EXHAUSTION_WARM_MELT_PILOT_V1.zip', 'bytes': 1256191, 'sha256': '9fe76023510ef4b96103648af3d4233c09ab73868adedc2d83ea2fad035d53f1', 'logical_files': 173, 'actual_producer': 'a4b96d12e89cd0c3778f835d553df241f5e454bc', 'actual_first_reader': '42602c951dbfd5b019016a8e0f48a2ae2fca952e', 'actual_controls_reader': '6ebce729bdc102377575af79a4be2db473cf263b', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'local': {'data': 'd2028c0faab99def970764f6d3c9cdeeaf704ecf', 'ref': 'refs/heads/codex/nomacro-science83-local-persistent-data', 'path': 'integration/nomacro-science83/RAW/SCIENCE83_LOCAL_PERSISTENT_WARM_ICE_EXHAUSTION_TO_BARE_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY_V1.zip', 'bytes': 2205645, 'sha256': '24f7cef3b70594da2967a56a043bceb7e8fbafbb0d61ad0e1a8b7774084771de', 'logical_files': 316, 'actual_producer': 'eb23531e0255005980b8c7dd77fdd76f14c447a0', 'actual_first_reader': 'ccb705924fd7e15a8aa36096f0b94e863c60e002', 'actual_controls_reader': '8c89b50538c1a2984e30822417d612ec6afbbd0f', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'native': {'data': '1d110cef96295fb419730b1d77a6079706ffd337', 'ref': 'refs/heads/codex/nomacro-science83-native-four-data', 'path': 'integration/nomacro-science83/RAW/SCIENCE83_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip', 'bytes': 9955185, 'sha256': '4400f01275cb153706591a49628438009cb5338a4731ec3039c7cce6673e2410', 'logical_files': 118, 'actual_producer': '2112cef84ecb44d2d50c469cf6e6d1ba9fa6adc9', 'actual_independent_reader': '2112cef84ecb44d2d50c469cf6e6d1ba9fa6adc9', 'original_HTTP_members': 492, 'all_actual_Git_and_original_nested_member_bytes_read_back': True, 'whole_SWAP_energy_qualified': False}}
CODE82={'data': 'fd2660257a888e6f8c6d3b3cfcb9fd1e9598a2dc', 'path': 'integration/nomacro-science82/AUDIT/SCIENCE82_CODE_ADMISSION_RAW_V1.zip', 'sha256': '6e63e25fb550c1cde0d06da794385eb2cc4c0590526c9a8e47ef4661ee8eacfe'}
META82={'data': '68b9003f2fc931647db5cf7a70699c385f3cdf6c', 'path': 'integration/nomacro-science82/AUDIT/SCIENCE82_METADATA_SCOPE_V1.zip', 'sha256': '9127269dc47dc5fccbd928000b05da72c278b82200fdd0554e5ab2c5883af2d9'}
COUNTS={'committed_intervals': 3, 'local_cells': 6, 'cold_native_image_pairs': 2, 'actual_one_Newton_water_refusals': 1, 'actual_outer_heat_refusals': 1, 'actual_active_gas_donor_refusals': 1, 'exact_direct_retry_images': 1, 'stale_refusals': 3, 'forged_refusals': 9}

def load(ar,name):return json.loads(ar.read(name))

def canonical82():
 code,meta=RetainedArchive(CODE82),RetainedArchive(META82);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='0640ef53bdee92e4154599238b5960fc52a3f00e' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='6ecb4f' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='963133' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT82.bin'),ca[label],ca['actual_tree']);r=load(code,label+'82.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE82_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['prior_failure_and_unresolved_roles']['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 inherited=selected82() # Immutable evidence reader only; never current_scope82/verify82.
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected82_evidence=inherited,old_closed_owners_executed=False,old_owner_HEAD_projected=False,original_pending_automatic_observation_cut_preserved=True)

def bounded_report(r,native):
 assert r['counts']==COUNTS and r['native_actor']==native and len(r['rows'])==3
 assert r['bounded_own_accepted_state_refusal_retry_and_cold_qualified'] and r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
 for key in ['whole_SWAP_energy_qualified','production_B1_heat_defect_established','universal_private_rollback_qualified']:assert r[key] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['local_complete_energy','fixed_origin_local_cumulative_energy','column_complete_interval_energy','fixed_origin_global_complete_energy','surface_full_phase_energy']:assert 0<=r['maxima'][key]<=1e-5
 for key in ['unchanged_primitive_interface_max','independent_skin_contact_law','actual_skin_interface']:assert 0<=r['maxima'][key]<=1e-5/1024
 for key in ['local_actual_Reference_water','native_vs_inventory_local_water','fixed_origin_global_water','fixed_origin_global_gas']:assert 0<=r['maxima'][key]<=1e-12
 for key in ['explicit_actual_hydraulic_thermal_inventory_representation','shared_melt_mass_error','shared_phase_reference_top_mass']:assert 0<=r['maxima'][key]<=1e-12/16
 for row in r['rows']:
  assert row['stored_surface_ice_kg_m2']==row['stored_surface_energy_J_m2']==0 and row['accepted_surface_temperature_available'] is False
  if row['phase_equations_selected']:
   assert row['mode']=='hot' and row['step']==1 and row['actual_warm_melt_kg_m2']>0 and row['actual_warm_melt_donor_C']>0
   assert row['actual_internal_warm_melt_enthalpy_J_m2']==row['liquid_top_advective_J_m2']>1e-5
   assert row['actual_snowfall_kg_m2']>0 and row['actual_sublimated_ice_kg_m2']>0 and row['vapor_donor_temperature_C']<0
  else:
   assert row['step']==2 and row['actual_warm_melt_donor_C'] is None and row['vapor_donor_temperature_C'] is None
   assert row['actual_warm_melt_kg_m2']==row['liquid_top_advective_J_m2']==row['actual_snowfall_kg_m2']==row['actual_sublimated_ice_kg_m2']==0

def controls_report(c):
 assert len(c['refused'])==12 and c['inactive_phase_unknown_records_not_used_as_physical_zero'] and c['full_physical_report_unchanged_when_inactive_phase_values_unknown']
 assert c['compiler_executions']==c['model_executions']==c['excluded_pair_actual_selections']==0 and c['whole_SWAP_energy_qualified'] is False

def selected83():
 archives={k:RetainedArchive(v) for k,v in PINS.items()}
 for ar in archives.values():
  for name in ar.manifest['files']:ar.read(name)
 pilot,local,native=[archives[k] for k in ['pilot','local','native']]
 assert pilot.manifest['actual_producer']=='a4b96d12e89cd0c3778f835d553df241f5e454bc'
 assert local.manifest['first_pilot_native_pairs_exact']==2 and local.manifest['inactive_phase_unknown_positive_controls']==2
 assert local.manifest['full_O0_O2_native_image_pairs']==local.manifest['exact_native_image_pairs']==6
 for opt in ['O0','O2']:
  r=load(local,'audit/PERSISTENT_'+opt+'_READ83_V1.json');bounded_report(r,False);assert r['actual_reader']=='ccb705924fd7e15a8aa36096f0b94e863c60e002' and r['actual_producer']=='eb23531e0255005980b8c7dd77fdd76f14c447a0'
  controls=load(local,'audit/PERSISTENT_'+opt+'_CONTROLS83_V1.json');controls_report(controls)
 mf=native.manifest;assert mf['actual_run']==48971524120 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 for key,value in dict(original_HTTP_packages=4,original_HTTP_members_count=492,actual_compiles=4,actual_links=4,exact_unchanged_same_host_native81_objects_reused=152,actual_model_processes=8,committed_intervals=12,local_cells=24,cold_native_image_pairs=8,actual_one_Newton_water_refusals=4,actual_outer_heat_refusals=4,actual_active_gas_donor_refusals=4,exact_direct_retry_images=4,stale_refusals=12,forged_refusals=36,full_native_image_pair_comparisons=36,exact_native_image_pair_comparisons=36,physical_reader_controls_refused=48).items():assert mf[key]==value
 assert mf['inactive_phase_unknown_positive_controls']==4
 models=json.loads(git('show',QUALIFIED+':tests/nomacro_science83/SELECT_NATIVE83.json'))['source_sha256'];assert len(models)==39 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-physical-closure/'+p))==sha
 run=load(native,'audit/ORIGINAL_RUN83.json');jobs=load(native,'audit/ORIGINAL_JOBS83.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS83.json')
 assert run['head_sha']==QUALIFIED and run['id']==48971524120 and run['status']=='completed' and run['conclusion']=='success'
 assert len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in jobs['jobs'])
 reports=[];members=0
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in mf['original_HTTP_members'][str(aid)].items():body=z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];members+=1
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED and b['actual_compiles']==1 and b['actual_links']==1 and b['actual_model_processes']==2 and b['committed_intervals']==3
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ83.json'));assert r==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_READ83.json');bounded_report(r,True);assert r['actual_reader']==r['actual_producer']==QUALIFIED
  controls=json.loads(z.read('PRODUCER_READER_CONTROLS83.json'));assert controls==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_CONTROLS83.json') ;controls_report(controls)
  reports.append(dict(original_artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==492
 fresh=load(native,'audit/FOUR_NATIVE_FRESH_READ83_V1.json');assert fresh['full_native_image_pair_comparisons']==fresh['exact_native_image_pair_comparisons']==36 and len(fresh['comparisons'])==36 and all(v['exact'] for v in fresh['comparisons'])
 return dict(actual_native_source=QUALIFIED,actual_native_run=48971524120,selected_native_jobs_terminal_success=4,original_HTTP_members_read=492,full_native_image_pair_comparisons=36,exact_native_image_pair_comparisons=36,actual_native_committed_intervals=12,actual_native_local_cells=24,actual_native_own_cold_image_pairs=8,actual_native_one_Newton_water_refusals=4,actual_native_outer_heat_refusals=4,actual_active_gas_donor_refusals=4,actual_native_direct_retry_images=4,reader_physical_mutations_refused=48,local_full_native_O0_O2_pairs_exact=6,inactive_phase_unknowns_not_promoted_to_physical_zeros=True,reports=reports,all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False)
