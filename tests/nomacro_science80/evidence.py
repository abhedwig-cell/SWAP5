"""Original79 admission and new80 raw evidence; no closed source/science owner."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.evidence import raw_commit
from tests.nomacro_science79.evidence import selected79
BASE='767be3eae732e0d17508a2b74fe7c2e064665ecf'
QUALIFIED_SOURCE='28e16a36305a0bcc5ae5a768d8cc3097d411526f'
def load(ar,name):return json.loads(ar.read(name))
def canonical79():
 receipt=json.loads(git('show',BASE+':integration/nomacro-science79/CANONICAL_ADMISSION_RECEIPT.json'));code=RetainedArchive(receipt['code_admission_custody'])
 meta=RetainedArchive(dict(data='11c4df97a3183e91ef88d2e124a98f210a6e6958',path='integration/nomacro-science79/AUDIT/SCIENCE79_METADATA_SCOPE_V1.zip',sha256='30e2a576a689cadc7bcecce01c64b378635c54060244dae7d7f53807d87d1088'))
 ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca==receipt['actual_code_admission'] and ca['M']==ma['P']=='8f70f6c1f44d280480745aeefec6bfce5fa69bfd' and ma['M']==BASE
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and ca['hard_guard_observed_tool_chunk']=='3b708e'
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='720b7a' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT79.bin'),ca[label],ca['actual_tree']);r=load(code,label+'79.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);r=load(meta,'METADATA_'+label+'_SCOPE79_V1.json');assert r.pop('actual_metadata_head')==ma[label] and not r['sealed_code_or_science_owner_executed'];scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert git('rev-parse',ca['M']+'^{tree}').decode().strip()==ca['actual_tree'] and git('rev-parse',BASE+'^{tree}').decode().strip()==ma['actual_tree']
 for name,cut in meta.manifest['automatic_context_cut'].items():
  assert not cut['scientific_PASS'] and cut['actual_model_executions_not_inferred']
  if name!='METADATA_M_pull_request_LATEST_CONTROL.json':assert cut['all_observed_terminal'] and not cut['pending_ordinary_cancel_202']
  for row in cut['pending_ordinary_cancel_202']:assert row['head_sha']==BASE and row['ordinary_cancel_http_status']==202 and row['role']=='NOT_SELECTED_METADATA_ONLY_NOT_NEW_SCIENTIFIC_PASS'
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 assert ca['original79_Ubuntu_O2_clock_assertion_job_still_failure'] and ca['original79_first_read_only_Windows_audit_failures_still_failure'] and ca['original79_first_diagnostic_parser_refusals_preserved']
 assert [ca[k] for k in ['empirical_short_fields_first_order','unresolved_short_fields','empirical_long_fields_first_order','unresolved_long_fields']]==[25,11,27,9] and not ca['all_short_or_long_fields_resolved_first_order']
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,all_original_failure_censor_pressure_and_integral_roles_preserved=True,metadata_pending_observation_cut_preserved_without_invented_terminal_or_PASS=True,old_closed_owners_executed=False)
COUNTS=dict(committed_intervals=8,local_cells=16,cold_native_image_pairs=4,actual_one_Newton_water_refusals=2,actual_outer_heat_refusals=2,actual_active_gas_donor_refusals=2,exact_direct_retry_images=2,stale_refusals=8,forged_refusals=24)
def bounded_report(r,native):
 assert r['counts']==COUNTS and r['native_actor']==native and len(r['rows'])==8
 for key in ['bounded_pure_ice_surface_snow_sublimation_cold_coupling_qualified','bounded_cold_pure_ice_atmosphere_actual_water_energy_qualified','bounded_own_one_Newton_outer_heat_active_gas_rollback_qualified','all_original_energy_and_mass_limits_unchanged']:assert r[key]
 for key in ['whole_SWAP_energy_qualified','actual_surface_atmosphere_cold_coupling_qualified','actual_dynamic_liquid_surface_cold_coupling_qualified','actual_original_frozen_material_transport_qualified','production_B1_heat_defect_established','universal_private_rollback_qualified','runtime_robustness_qualified']:assert r[key] is False
 assert r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0 and r['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['local_complete_energy','fixed_origin_local_cumulative_energy','surface_mix_energy','surface_sublimation_energy','surface_thermal_energy','surface_full_phase_energy','independent_stored_ice_snow_vapor_skin_energy','column_complete_interval_energy','fixed_origin_global_complete_energy']:assert 0<=r['maxima'][key]<=1e-5
 for key in ['unchanged_primitive_interface_max','independent_skin_contact_law','independent_surface_heat_ownership','actual_skin_interface','surface_sublimation_allocated_heat','surface_remaining_heat_roundoff']:assert 0<=r['maxima'][key]<=1e-5/1024
 for key in ['local_actual_Reference_water','native_vs_inventory_local_water','surface_mix_mass','surface_sublimation_mass','surface_thermal_mass','surface_full_mass','fixed_origin_global_water','fixed_origin_global_gas']:assert 0<=r['maxima'][key]<=1e-12
 assert r['maxima']['explicit_actual_hydraulic_thermal_inventory_representation']<=1e-12/16
 for row in r['rows']:assert row['actual_sublimated_ice_kg_m2']>0 and row['actual_snowfall_kg_m2']>0 and row['stored_surface_ice_kg_m2']>0 and row['skin_temperature_C']<0 and row['vapor_donor_temperature_C']<0 and row['snow_enthalpy_J_m2']<0 and row['vapor_enthalpy_J_m2']>0 and row['liquid_top_advective_J_m2']==0
def selected80():
 pins={name:json.loads(git('show','HEAD:integration/nomacro-science80/'+name)) for name in ['LOCAL_CUSTODY_V1.json','NATIVE_CUSTODY_V1.json']};assert pins['LOCAL_CUSTODY_V1.json']['data']=='18b96a6a23b723c45c6c5cd6c4f465d3647b9a34' and pins['NATIVE_CUSTODY_V1.json']['data']=='381de9b4402afd073fc329b807f6ff11262a572e'
 local,native=[RetainedArchive(pins[n]) for n in pins]
 for opt in ['O0','O2']:
  r=load(local,'audit/LOCAL_'+opt+'_READ80_V1.json');bounded_report(r,False);assert r['actual_reader']=='e9a38b18ebc50057482489ee248d0485856c2129' and r['actual_producer']=='3b879ee0059cdec6b5a50242562c37a211d29ca2'
 assert local.manifest['complete_local_O0_O2_image_pairs']==local.manifest['exact_local_image_pairs']==16 and local.manifest['corrupt_report_controls_refused']==14 and local.manifest['original_reader_inherited_bare_label_corrected_without_numeric_or_model_change']
 mf=native.manifest;assert mf['actual_run']==48940256244 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED_SOURCE and mf['selected_jobs_terminal_success']==4
 for key,value in dict(original_HTTP_packages=4,original_HTTP_members_count=544,actual_compiles=8,actual_links=4,exact_unchanged_physical_objects_reused=152,actual_model_processes=16,actual_Reference_attempts=64,committed_intervals=32,local_cells=64,cold_native_image_pairs=16,actual_one_Newton_water_refusals=8,actual_outer_heat_refusals=8,actual_active_gas_donor_refusals=8,exact_direct_retry_images=8,stale_refusals=32,forged_refusals=96,malformed_input_refusals=24,full_native_image_pair_comparisons=96,exact_native_image_pair_comparisons=96,corrupt_native_report_controls_refused=28).items():assert mf[key]==value
 models=json.loads(git('show','HEAD:tests/nomacro_science80/SELECT_NATIVE80.json'))['source_sha256'];assert len(models)==40 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-physical-closure/'+p))==sha
 run=load(native,'audit/ORIGINAL_RUN80.json');jobs=load(native,'audit/ORIGINAL_JOBS80.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS80.json');assert run['head_sha']==QUALIFIED_SOURCE and run['status']=='completed' and run['conclusion']=='success' and len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['conclusion']=='success' and j['head_sha']==QUALIFIED_SOURCE for j in jobs['jobs'])
 reports=[];members=0
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in mf['original_HTTP_members'][str(aid)].items():b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'];members+=1
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED_SOURCE and b['actual_compiles']==2 and b['actual_model_processes']==4
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ80.json'));assert r==load(native,'audit/FRESH_NATIVE80_'+str(aid)+'.json');bounded_report(r,True);assert r['actual_reader']==r['actual_producer']==QUALIFIED_SOURCE
  reports.append(dict(original_artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==544
 images=load(native,'audit/NATIVE_IMAGES80_V1.json');negative=load(native,'audit/NATIVE_NEGATIVE_CONTROLS80_V1.json');assert images['complete_native_image_pairs']==images['exact_native_image_pairs']==96 and images['nonexact_native_image_pairs']==0 and len(negative['controls'])==28 and all(c['refused'] for c in negative['controls'])
 return dict(actual_native_source=QUALIFIED_SOURCE,actual_native_run=48940256244,selected_native_jobs_terminal_success=4,original_HTTP_members_read=members,full_native_image_pair_comparisons=96,exact_native_image_pair_comparisons=96,actual_native_committed_intervals=32,actual_native_local_cells=64,actual_native_own_cold_image_pairs=16,actual_native_one_Newton_water_refusals=8,actual_native_outer_heat_refusals=8,actual_native_active_gas_refusals=8,actual_native_direct_retry_images=8,negative_native_report_controls_refused=28,reports=reports,all_original_physical_and_primitive_limits_unchanged=True,whole_SWAP_energy_qualified=False)
