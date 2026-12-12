"""Read immutable actual84 admission and original85 root science; no closed owner."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science84.evidence import selected84
from tests.nomacro_science85.current_scope import BASE,QUALIFIED
PINS={'pilot': {'data': '8070b598d8181c3664e606731216bf6c750a59d8', 'ref': 'refs/heads/codex/nomacro-science85-local-frozen-root-port-pilot-data', 'path': 'integration/nomacro-science85/RAW/SCIENCE85_LOCAL_ONE_INTERVAL_FROZEN_ROOT_PORT_ENERGY_PILOT_V1.zip', 'bytes': 1342499, 'sha256': '503427bb7cb92b1639c1a72a58294aad3355df08ee42986ae3d5b7d3e3fbb16c', 'logical_files': 184, 'actual_producer': 'bef07a8f146c231d6fc9c544ad81a72f7a5058c4', 'actual_first_reader': '4cc6f0f2792ea00890ece1bdadd6396183688a56', 'actual_controls_reader': '56ccc770738565dbe5de09221df15daf454e1abe', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'local': {'data': '03f1f8853444ffe5a170a4db5f0645e1d66ae506', 'ref': 'refs/heads/codex/nomacro-science85-local-persistent-data', 'path': 'integration/nomacro-science85/RAW/SCIENCE85_LOCAL_PERSISTENT_FROZEN_ROOT_RETENTION_AND_COOLING_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY_V1.zip', 'bytes': 2350476, 'sha256': 'fcd9a8179cd7b95cc7cdb71d2dbb5f02e2318f7a2feb6d3dfffadfc1785c3638', 'logical_files': 337, 'actual_producers': {'O0': '1f4f146a55abfbd6bfaa1cfde926f30d3df8961e', 'O2': '68979d71dde8b94019c2d63e1a3b39169369d1e9'}, 'actual_first_reader': '68979d71dde8b94019c2d63e1a3b39169369d1e9', 'actual_current_reader': 'aa3586db7e01e3d35c3c34ab7f4aeab1670261f6', 'actual_controls_reader': 'aa3586db7e01e3d35c3c34ab7f4aeab1670261f6', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'native': {'data': '8239a4c475412895edcdf8dde8a37a400a2633ae', 'ref': 'refs/heads/codex/nomacro-science85-native-four-data', 'path': 'integration/nomacro-science85/RAW/SCIENCE85_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip', 'bytes': 10245526, 'sha256': 'c7da22acbfdd768a665834e5a619882497906b5d2cb0d7f466d22a841ed614c0', 'logical_files': 122, 'actual_producer': 'dfa4d14c64d96a7a7c286faa287fa10cc9b994dd', 'actual_independent_reader': 'dfa4d14c64d96a7a7c286faa287fa10cc9b994dd', 'original_HTTP_members': 508, 'all_actual_Git_and_original_nested_member_bytes_read_back': True, 'whole_SWAP_energy_qualified': False}}
CODE84={'data': '365091543108fa84f0365e27a0a098d08d643a73', 'path': 'integration/nomacro-science84/AUDIT/SCIENCE84_CODE_ADMISSION_RAW_V1.zip', 'sha256': '3cde76e95d72510dac94c9968db546fceda3b5873210a76699cee2af2f832374'}
META84={'data': 'e5c077c45d27d6d255bc799bbd535e1bbea6725d', 'path': 'integration/nomacro-science84/AUDIT/SCIENCE84_METADATA_SCOPE_V1.zip', 'sha256': 'df5890a970a823c02d1d938860fceeb69802f5cf490ef2ce5605a4e32f45acee'}
COUNTS={'committed_intervals': 3, 'local_cells': 6, 'cold_native_image_pairs': 2, 'actual_one_Newton_water_refusals': 1, 'actual_outer_heat_refusals': 1, 'actual_active_gas_donor_refusals': 1, 'exact_direct_retry_images': 1, 'stale_refusals': 3, 'forged_refusals': 9}

def load(ar,name):return json.loads(ar.read(name))

def canonical84():
 code,meta=RetainedArchive(CODE84),RetainedArchive(META84);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='352d0e35a7033a8b73c0b4d9f861cf5400afa0da' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='f16dea' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='640243' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT84.bin'),ca[label],ca['actual_tree']);r=load(code,label+'84.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE84_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['prior_failure_and_unresolved_roles']['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 inherited=selected84() # Immutable evidence reader only; never current_scope84/verify84.
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected84_evidence=inherited,old_closed_owners_executed=False,old_owner_HEAD_projected=False,original_pending_automatic_observation_cut_preserved=True)

def bounded_report(r,native):
 assert r['counts']==COUNTS and r['native_actor']==native and len(r['rows'])==3
 assert r['bounded_own_accepted_state_refusal_retry_and_cold_qualified'] and r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
 for key in ['whole_SWAP_energy_qualified','production_B1_heat_defect_established','universal_private_rollback_qualified']:assert r[key] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['local_complete_energy','fixed_origin_local_cumulative_energy','column_complete_interval_energy','fixed_origin_global_complete_energy','surface_full_phase_energy']:assert 0<=r['maxima'][key]<=1e-5
 for key in ['unchanged_primitive_interface_max','independent_skin_contact_law','actual_skin_interface']:assert 0<=r['maxima'][key]<=1e-5/1024
 for key in ['local_actual_Reference_water','native_vs_inventory_local_water','fixed_origin_global_water','fixed_origin_global_gas']:assert 0<=r['maxima'][key]<=1e-12
 for key in ['explicit_actual_hydraulic_thermal_inventory_representation','shared_melt_mass_error','shared_phase_reference_top_mass']:assert 0<=r['maxima'][key]<=1e-12/16
 for key in ['independent_existing_retention_law','independent_phase_drain_mass']:assert 0<=r['maxima'][key]<=1e-12/16
 assert 0<=r['maxima']['independent_phase_drain_energy']<=1e-5
 assert r['actual_incoming_gas_refusal_roles']==['ACTUAL_ACTIVE_INCOMING_GAS_DONOR_REFUSAL']
 assert r['same_actual_solve_observer_binding_controls_refused']==4 and r['additional_solves_for_observer_controls']==0
 for key in ['actual_root_provider_mass_receipt','actual_root_liquid_caloric_port']:assert 0<=r['maxima'][key]<=1e-12/16
 for row in r['rows']:
  assert row['actual_root_rates_cm_day']==[.001,.002] and row['old75_same_actual_root_request_refused'] is True
  assert len(row['actual_root_sink_kg_m2'])==len(row['outgoing_root_liquid_enthalpy_J_m2'])==2
  assert all(m>0 for m in row['actual_root_sink_kg_m2']) and all(h< -1e-5 for h in row['outgoing_root_liquid_enthalpy_J_m2'])
  assert row['stored_surface_liquid_kg_m2']>0 and row['stored_surface_ice_kg_m2']>0 and row['skin_temperature_C']==0
  assert row['existing_retention_ratio']==.001 and row['phase_equations_selected'] is True and row['liquid_top_advective_J_m2']==0
  if row['step']==1:
   assert row['mode']=='hot' and row['actual_liquid_export_kg_m2']>0 and row['liquid_export_donor_temperature_C']==0
   assert row['actual_snowfall_kg_m2']>0 and row['actual_sublimated_ice_kg_m2']>0 and row['vapor_donor_temperature_C']<0
  else:
   assert row['step']==2 and row['actual_liquid_export_kg_m2']==row['actual_snowfall_kg_m2']==row['actual_sublimated_ice_kg_m2']==0
   assert row['liquid_export_donor_temperature_C'] is row['vapor_donor_temperature_C'] is None

def controls_report(c):
 assert len(c['refused'])==38 and c['inactive_snow_and_zero_mass_export_donors_not_used_as_physical_zero'] and c['full_physical_report_unchanged_when_inactive_donor_values_unknown']
 assert c['compiler_executions']==c['model_executions']==c['excluded_pair_actual_selections']==0 and c['whole_SWAP_energy_qualified'] is False

def selected85():
 archives={k:RetainedArchive(v) for k,v in PINS.items()}
 for ar in archives.values():
  for name in ar.manifest['files']:ar.read(name)
 pilot,local,native=[archives[k] for k in ['pilot','local','native']]
 assert pilot.manifest['actual_producer']=='bef07a8f146c231d6fc9c544ad81a72f7a5058c4'
 assert b'ModuleNotFoundError: No module named' in local.read('audit/PERSISTENT_O0_READ85_V1.stderr')
 assert local.manifest['actual_first_reader']=='68979d71dde8b94019c2d63e1a3b39169369d1e9' and local.manifest['actual_current_reader']=='aa3586db7e01e3d35c3c34ab7f4aeab1670261f6'
 assert local.manifest['first_pilot_native_pairs_exact']==2 and local.manifest['inactive_donor_unknown_positive_controls']==2
 assert local.manifest['full_O0_O2_native_image_pairs']==local.manifest['exact_native_image_pairs']==6
 for opt in ['O0','O2']:
  r=load(local,'audit/PERSISTENT_'+opt+'_READ85_V3.json');bounded_report(r,False);assert r['actual_reader']=='aa3586db7e01e3d35c3c34ab7f4aeab1670261f6' and r['actual_producer']==local.manifest['actual_producers'][opt]
  controls=load(local,'audit/PERSISTENT_'+opt+'_CONTROLS85_V3.json');controls_report(controls)
 mf=native.manifest;assert mf['actual_run']==48984498870 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 for key,value in dict(original_HTTP_packages=4,original_HTTP_members_count=508,actual_compiles=8,actual_links=4,exact_unchanged_same_host_native81_objects_reused=152,actual_model_processes=8,committed_intervals=12,local_cells=24,cold_native_image_pairs=8,actual_one_Newton_water_refusals=4,actual_outer_heat_refusals=4,actual_active_gas_donor_refusals=4,exact_direct_retry_images=4,stale_refusals=12,forged_refusals=36,full_native_image_pair_comparisons=36,exact_native_image_pair_comparisons=36,physical_reader_controls_refused=152).items():assert mf[key]==value
 assert mf['inactive_donor_unknown_positive_controls']==4
 models=json.loads(git('show',QUALIFIED+':tests/nomacro_science85/SELECT_NATIVE85.json'))['source_sha256'];assert len(models)==40 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-physical-closure/'+p))==sha
 run=load(native,'audit/ORIGINAL_RUN85.json');jobs=load(native,'audit/ORIGINAL_JOBS85.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS85.json')
 assert run['head_sha']==QUALIFIED and run['id']==48984498870 and run['status']=='completed' and run['conclusion']=='success'
 assert len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in jobs['jobs'])
 reports=[];members=0
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in mf['original_HTTP_members'][str(aid)].items():body=z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];members+=1
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED and b['actual_compiles']==2 and b['actual_links']==1 and b['actual_model_processes']==2 and b['committed_intervals']==3
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ85.json'));assert r==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_READ85.json');bounded_report(r,True);assert r['actual_reader']==r['actual_producer']==QUALIFIED
  controls=json.loads(z.read('PRODUCER_READER_CONTROLS85.json'));assert controls==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_CONTROLS85.json') ;controls_report(controls)
  reports.append(dict(original_artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==508
 fresh=load(native,'audit/FOUR_NATIVE_FRESH_READ85_V1.json');assert fresh['full_native_image_pair_comparisons']==fresh['exact_native_image_pair_comparisons']==36 and len(fresh['comparisons'])==36 and all(v['exact'] for v in fresh['comparisons'])
 return dict(actual_native_source=QUALIFIED,actual_native_run=48984498870,selected_native_jobs_terminal_success=4,original_HTTP_members_read=508,full_native_image_pair_comparisons=36,exact_native_image_pair_comparisons=36,actual_native_committed_intervals=12,actual_native_local_cells=24,actual_native_own_cold_image_pairs=8,actual_native_one_Newton_water_refusals=4,actual_native_outer_heat_refusals=4,actual_active_gas_donor_refusals=4,actual_native_direct_retry_images=4,reader_physical_mutations_refused=152,local_full_native_O0_O2_pairs_exact=6,inactive_snow_and_export_donors_not_promoted_to_physical_zeros=True,original85_reader_import_failure_preserved=True,same_actual_solve_observer_binding_controls_refused=16,additional_solves_for_observer_controls=0,reports=reports,all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False)
