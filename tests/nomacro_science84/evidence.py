"""Read immutable actual83 admission and original84 science; no closed owner."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science83.evidence import selected83
from tests.nomacro_science84.current_scope import BASE,QUALIFIED
PINS={'pilot': {'data': '68489e53dea82728e43c2cd01e084c1068195513', 'ref': 'refs/heads/codex/nomacro-science84-local-mixed-retention-pilot-data', 'path': 'integration/nomacro-science84/RAW/SCIENCE84_LOCAL_ONE_INTERVAL_MIXED_PHASE_RETENTION_EXPORT_PILOT_V1.zip', 'bytes': 1242944, 'sha256': '52cf2a68540b536b771e1591f4edb1ae6f7cfe314ab2a29d50b8c87eba19c715', 'logical_files': 170, 'actual_producer': '2cea116c8d8fd3187ac68675eeb4d4473b6c2378', 'actual_first_reader': 'd3b3d1c2f5d07c94dd8b415dd5dbdc92e2262fc7', 'actual_controls_reader': '6150fd0ef42df41bb9265961fa103a5230ec3dc2', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'local': {'data': '452f8434558c56336e935827d045a166921655c8', 'ref': 'refs/heads/codex/nomacro-science84-local-persistent-data', 'path': 'integration/nomacro-science84/RAW/SCIENCE84_LOCAL_PERSISTENT_MIXED_PHASE_RETENTION_AND_COOLING_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY_V1.zip', 'bytes': 2218931, 'sha256': 'd871dc0bf7d9ae29005a244162ce5e9c5afb952b0b50d72eb25634f4376691d8', 'logical_files': 331, 'actual_producer': 'aaab629db070ff424302f84eed0c85f536205faf', 'actual_first_reader': '5fa1b86f80e7fd55b0215abffe97beaffd8ea8e6', 'actual_current_reader': '25151f1e52c226fa136c335ede115e813bd4c7b4', 'actual_controls_reader': '25151f1e52c226fa136c335ede115e813bd4c7b4', 'whole_SWAP_energy_qualified': False, 'all_actual_Git_and_original_member_bytes_read_back': True}, 'native': {'data': 'efd4e5fb19a22aac2f442ab3b8c14944fdfef2b1', 'ref': 'refs/heads/codex/nomacro-science84-native-four-data', 'path': 'integration/nomacro-science84/RAW/SCIENCE84_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip', 'bytes': 9951833, 'sha256': 'eed951e954ebbbf32c1ac91a951427095b6f8a352630acf385afaee81127e625', 'logical_files': 115, 'actual_producer': 'b05e9e9df724479d052b68ef3c7c825e8935228c', 'actual_independent_reader': 'b05e9e9df724479d052b68ef3c7c825e8935228c', 'original_HTTP_members': 492, 'all_actual_Git_and_original_nested_member_bytes_read_back': True, 'whole_SWAP_energy_qualified': False}}
CODE83={'data': '9691a99d31488318d500a2bf00a3222ab4dea9ef', 'path': 'integration/nomacro-science83/AUDIT/SCIENCE83_CODE_ADMISSION_RAW_V1.zip', 'sha256': '29b0136ca47b7d4fef76b669292dca0c039358f6fbfe64270385389440ffcb14'}
META83={'data': '2315782dc5d5dceb72cbab001f089d0a19bfdb7c', 'path': 'integration/nomacro-science83/AUDIT/SCIENCE83_METADATA_SCOPE_V1.zip', 'sha256': 'b85d807acc7b41df63d92fd398e3b473abdca9968e47ef9359f60eeff3505c01'}
COUNTS={'committed_intervals': 3, 'local_cells': 6, 'cold_native_image_pairs': 2, 'actual_one_Newton_water_refusals': 1, 'actual_outer_heat_refusals': 1, 'actual_active_gas_donor_refusals': 1, 'exact_direct_retry_images': 1, 'stale_refusals': 3, 'forged_refusals': 9}

def load(ar,name):return json.loads(ar.read(name))

def canonical83():
 code,meta=RetainedArchive(CODE83),RetainedArchive(META83);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='dd131b0f18d3e96d7481f02e8947584aab6153c6' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='d7387c' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='0aaa47' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT83.bin'),ca[label],ca['actual_tree']);r=load(code,label+'83.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE83_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['prior_failure_and_unresolved_roles']['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 inherited=selected83() # Immutable evidence reader only; never current_scope83/verify83.
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected83_evidence=inherited,old_closed_owners_executed=False,old_owner_HEAD_projected=False,original_pending_automatic_observation_cut_preserved=True)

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
 for row in r['rows']:
  assert row['stored_surface_liquid_kg_m2']>0 and row['stored_surface_ice_kg_m2']>0 and row['skin_temperature_C']==0
  assert row['existing_retention_ratio']==.001 and row['phase_equations_selected'] is True and row['liquid_top_advective_J_m2']==0
  if row['step']==1:
   assert row['mode']=='hot' and row['actual_liquid_export_kg_m2']>0 and row['liquid_export_donor_temperature_C']==0
   assert row['actual_snowfall_kg_m2']>0 and row['actual_sublimated_ice_kg_m2']>0 and row['vapor_donor_temperature_C']<0
  else:
   assert row['step']==2 and row['actual_liquid_export_kg_m2']==row['actual_snowfall_kg_m2']==row['actual_sublimated_ice_kg_m2']==0
   assert row['liquid_export_donor_temperature_C'] is row['vapor_donor_temperature_C'] is None

def controls_report(c):
 assert len(c['refused'])==19 and c['inactive_snow_and_zero_mass_export_donors_not_used_as_physical_zero'] and c['full_physical_report_unchanged_when_inactive_donor_values_unknown']
 assert c['compiler_executions']==c['model_executions']==c['excluded_pair_actual_selections']==0 and c['whole_SWAP_energy_qualified'] is False
def selected84():
 archives={k:RetainedArchive(v) for k,v in PINS.items()}
 for ar in archives.values():
  for name in ar.manifest['files']:ar.read(name)
 pilot,local,native=[archives[k] for k in ['pilot','local','native']]
 assert pilot.manifest['actual_producer']=='2cea116c8d8fd3187ac68675eeb4d4473b6c2378'
 assert b'AssertionError: MELT_ITERATION_1' in local.read('audit/PERSISTENT_O0_READ84_V1.stderr')
 assert local.manifest['actual_first_reader']=='5fa1b86f80e7fd55b0215abffe97beaffd8ea8e6' and local.manifest['actual_current_reader']=='25151f1e52c226fa136c335ede115e813bd4c7b4'
 assert local.manifest['first_pilot_native_pairs_exact']==2 and local.manifest['inactive_donor_unknown_positive_controls']==2
 assert local.manifest['full_O0_O2_native_image_pairs']==local.manifest['exact_native_image_pairs']==6
 for opt in ['O0','O2']:
  r=load(local,'audit/PERSISTENT_'+opt+'_READ84_V3.json');bounded_report(r,False);assert r['actual_reader']=='25151f1e52c226fa136c335ede115e813bd4c7b4' and r['actual_producer']=='aaab629db070ff424302f84eed0c85f536205faf'
  controls=load(local,'audit/PERSISTENT_'+opt+'_CONTROLS84_V1.json');controls_report(controls)
 mf=native.manifest;assert mf['actual_run']==48977320835 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 for key,value in dict(original_HTTP_packages=4,original_HTTP_members_count=492,actual_compiles=4,actual_links=4,exact_unchanged_same_host_native81_objects_reused=152,actual_model_processes=8,committed_intervals=12,local_cells=24,cold_native_image_pairs=8,actual_one_Newton_water_refusals=4,actual_outer_heat_refusals=4,actual_active_gas_donor_refusals=4,exact_direct_retry_images=4,stale_refusals=12,forged_refusals=36,full_native_image_pair_comparisons=36,exact_native_image_pair_comparisons=36,physical_reader_controls_refused=76).items():assert mf[key]==value
 assert mf['inactive_donor_unknown_positive_controls']==4
 models=json.loads(git('show',QUALIFIED+':tests/nomacro_science84/SELECT_NATIVE84.json'))['source_sha256'];assert len(models)==39 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-physical-closure/'+p))==sha
 run=load(native,'audit/ORIGINAL_RUN84.json');jobs=load(native,'audit/ORIGINAL_JOBS84.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS84.json')
 assert run['head_sha']==QUALIFIED and run['id']==48977320835 and run['status']=='completed' and run['conclusion']=='success'
 assert len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in jobs['jobs'])
 reports=[];members=0
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in mf['original_HTTP_members'][str(aid)].items():body=z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];members+=1
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED and b['actual_compiles']==1 and b['actual_links']==1 and b['actual_model_processes']==2 and b['committed_intervals']==3
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ84.json'));assert r==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_READ84.json');bounded_report(r,True);assert r['actual_reader']==r['actual_producer']==QUALIFIED
  controls=json.loads(z.read('PRODUCER_READER_CONTROLS84.json'));assert controls==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_CONTROLS84.json') ;controls_report(controls)
  reports.append(dict(original_artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==492
 fresh=load(native,'audit/FOUR_NATIVE_FRESH_READ84_V1.json');assert fresh['full_native_image_pair_comparisons']==fresh['exact_native_image_pair_comparisons']==36 and len(fresh['comparisons'])==36 and all(v['exact'] for v in fresh['comparisons'])
 return dict(actual_native_source=QUALIFIED,actual_native_run=48977320835,selected_native_jobs_terminal_success=4,original_HTTP_members_read=492,full_native_image_pair_comparisons=36,exact_native_image_pair_comparisons=36,actual_native_committed_intervals=12,actual_native_local_cells=24,actual_native_own_cold_image_pairs=8,actual_native_one_Newton_water_refusals=4,actual_native_outer_heat_refusals=4,actual_active_gas_donor_refusals=4,actual_native_direct_retry_images=4,reader_physical_mutations_refused=76,local_full_native_O0_O2_pairs_exact=6,inactive_snow_and_export_donors_not_promoted_to_physical_zeros=True,original84_strict_parser_retry_trace_refusal_preserved=True,reports=reports,all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False)
