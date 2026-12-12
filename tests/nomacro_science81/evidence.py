"""Read actual80 admission and immutable81 raw proofs, never run a closed owner."""
import hashlib,io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.current_scope import BASE,QUALIFIED_SOURCE
LOCAL=dict(data='c187cdced33ffc1e5c417e8a372d0f18424ca765',path='integration/nomacro-science81/RAW/SCIENCE81_COMPLETE_LOCAL_POINT_FAMILY_COLD_LIQUID_SKIN_ENERGY_AND_PRESERVATION_V1.zip',sha256='0e9a151fae816dbdf40a0b9b76a2a65147af793a0c56fa3ba44c2ee0ea4b0455')
NATIVE=dict(data='d09d46c813bba79d7d5ce995b4dbc6bed7af63c9',path='integration/nomacro-science81/RAW/SCIENCE81_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip',sha256='734dfeb98cdd458ac04584ae32fa69f13f7a1a7ad24b24ef78917276c38d6134')
def load(ar,name):return json.loads(ar.read(name))
def raw_commit(raw,sha,tree):
 assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()

def canonical80():
 receipt=json.loads(git('show',BASE+':integration/nomacro-science80/CANONICAL_ADMISSION_RECEIPT.json'));code=RetainedArchive(receipt['code_admission_custody'])
 meta=RetainedArchive(dict(data='6c25b1f4e2b12978d29cc12e64c5ea2cdd31c73b',path='integration/nomacro-science80/AUDIT/SCIENCE80_METADATA_SCOPE_V1.zip',sha256='5905a7b41015a89e6704593788662e2c45b8e3c68a897c27f401971a70392b3c'))
 ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca==receipt['actual_code_admission'] and ca['M']==ma['P']=='bbf46b9e73dba645607d971f74d7d886d84e8669' and ma['M']==BASE
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and ca['hard_guard_observed_tool_chunk']=='31f962'
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='e541bd' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT80.bin'),ca[label],ca['actual_tree']);r=load(code,label+'80.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);r=load(meta,'METADATA_'+label+'_SCOPE80_V1.json');assert r.pop('actual_metadata_head')==ma[label] and not r['sealed_code_or_science_owner_executed'];scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert git('rev-parse',ca['M']+'^{tree}').decode().strip()==ca['actual_tree'] and git('rev-parse',BASE+'^{tree}').decode().strip()==ma['actual_tree']
 for cut in meta.manifest['automatic_context_cut'].values():assert not cut['scientific_PASS'] and cut['actual_model_executions_not_inferred']
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 assert ca['original80_first_source_status_guard_refusal_preserved'] and ca['original79_Ubuntu_O2_clock_assertion_job_still_failure'] and ca['original79_first_read_only_Windows_audit_failures_still_failure']
 assert [ca[k] for k in ['empirical_short_fields_first_order','unresolved_short_fields','empirical_long_fields_first_order','unresolved_long_fields']]==[25,11,27,9]
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,all_original_failure_censor_pressure_and_integral_roles_preserved=True,metadata_pending_observation_cut_preserved_without_invented_terminal_or_PASS=True,old_closed_owners_executed=False)

COUNTS=dict(committed_intervals=8,local_cells=16,cold_native_image_pairs=4,actual_one_Newton_water_refusals=2,actual_outer_heat_refusals=2,actual_active_gas_donor_refusals=1,incoming_gas_probe_not_selected=1,exact_direct_retry_images=2,stale_refusals=8,forged_refusals=24)
def bounded_report(r,native):
 assert r['counts']==COUNTS and r['native_actor']==native and len(r['rows'])==8
 for key in ['bounded_cold_liquid_skin_point_family_actual_water_energy_qualified','bounded_actual_rain_infiltration_pond_vapor_runoff_cold_energy_coupling_qualified','bounded_own_one_Newton_outer_heat_active_gas_rollback_qualified','all_original_energy_and_mass_limits_unchanged','first_uncorrected_warm_ghost_full_models_still_unqualified','first_coupled_fixture_compiler_failures_still_failure','original78_O0_nonfinite_guard_SIGFPE_still_failure']:assert r[key] is True
 for key in ['whole_SWAP_energy_qualified','actual_original_frozen_material_transport_qualified','production_B1_heat_defect_established','universal_private_rollback_qualified','runtime_robustness_qualified']:assert r[key] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED' and r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
 for key in ['local_complete_energy','fixed_origin_local_cumulative_energy','column_complete_interval_energy','fixed_origin_global_complete_energy','independent_liquid_skin_complete_energy']:assert 0<=r['maxima'][key]<=1e-5
 for key in ['unchanged_primitive_interface_max','independent_skin_contact_law','actual_skin_interface']:assert 0<=r['maxima'][key]<=1e-5/1024
 for key in ['local_actual_Reference_water','native_vs_inventory_local_water','fixed_origin_global_water','fixed_origin_global_gas']:assert 0<=r['maxima'][key]<=1e-12
 assert r['maxima']['explicit_actual_hydraulic_thermal_inventory_representation']<=1e-12/16 and r['maxima']['independent_full_point_family_boundary_Darcy']<=1e-12/16
 for row in r['rows']:assert row['actual_rain_mass_kg_m2']>0 and row['actual_infiltration_mass_kg_m2']>0 and row['actual_pond_vapor_mass_kg_m2']>0 and row['skin_temperature_C']>0 and row['vapor_enthalpy_J_m2']>0

def selected81():
 local,native=RetainedArchive(LOCAL),RetainedArchive(NATIVE)
 assert local.manifest['bounded_local_point_family_complete_energy_qualified'] and local.manifest['all_original_limits_unchanged'] and local.manifest['affected_default_full_native_image_pairs']==68 and local.manifest['affected_default_stdout_pairs']==18
 # Every local compiler/model/probe/error body remains available with its actual
 # role and identity, including the first probe's nonmacro field error.
 for name in local.manifest['files']:local.read(name)
 for opt in ['O0','O2']:
  r=load(local,'audit/FULL_COUPLED_'+opt+'_READ81_V1.json');bounded_report(r,False);assert r['actual_reader']=='d2eff15840edfcc59d49843aea36ea3e796a48e9' and r['actual_producer']=='696d19ffcc5460c108d85a9402adacebff3ea989'
  retry=load(local,'audit/INTERNAL_RETRY_'+opt+'_READ81_V1.json');assert retry['actual_reader']=='9d4232b885e5ce3e37cb4bef2cffd50f7b160261' and retry['actual_real_Newton_refusals']==1 and retry['actual_backend_calls']==4 and retry['baseline_same_workspace_direct_retry_and_fresh_workspace_witnesses_exact'] and retry['failed_solve_converged_and_gross_receipts_cleared'] and not retry['universal_private_rollback_qualified']
  failed=load(local,'original-internal-probe-refusal-'+opt+'/BUILD.json');assert failed['status']=='FAILED_model' and [e['returncode'] for e in failed['events']]==[0,0,1]
  for route in ['cold78','ice80','warm74']:
   proof=load(local,'audit/AFFECTED_'+route+'_'+opt+'_READ81_V1.json');assert proof['status']=='AFFECTED_ROUTE_ALL_ORIGINAL_OUTPUT_AND_FULL_NATIVE_IMAGES_EXACT' and proof['full_native_image_pairs']==(2 if route=='warm74' else 16)
 controls=load(local,'audit/FULL_READER_CONTROLS_AND_IMAGES81_V1.json');assert len(controls['controls'])==16 and all(r['refused'] for r in controls['controls'])
 mf=native.manifest;assert mf['actual_run']==48955601976 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED_SOURCE and mf['selected_jobs_terminal_success']==4
 for key,value in dict(original_HTTP_packages=4,original_HTTP_members_count=616,actual_compiles=28,actual_links=4,exact_unchanged_same_host_native78_objects_reused=128,actual_model_processes=16,committed_intervals=32,local_cells=64,cold_native_image_pairs=16,actual_one_Newton_water_refusals=8,actual_outer_heat_refusals=8,actual_active_gas_refusals=4,inactive_incoming_gas_probes_NOT_SELECTED=4,exact_direct_retry_images=8,stale_refusals=32,forged_refusals=96,old_policy_native_control_processes_without_model=8,full_native_image_pair_comparisons=96,exact_native_image_pair_comparisons=96,corrupt_native_report_or_custody_controls_refused=28).items():assert mf[key]==value
 models=json.loads(git('show',QUALIFIED_SOURCE+':tests/nomacro_science81/SELECT_NATIVE81.json'))['source_sha256'];assert len(models)==39 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-physical-closure/'+p))==sha
 metadata=[load(native,name) for name in mf['files'] if name.startswith('audit/NATIVE81_ORIGINAL_REST_')]
 completed=[v for v in metadata if v['run']['status']=='completed'];assert completed
 original=completed[-1];run,jobs,arts=original['run'],original['jobs'],original['artifacts'];assert run['head_sha']==QUALIFIED_SOURCE and run['conclusion']=='success' and len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['conclusion']=='success' and j['head_sha']==QUALIFIED_SOURCE for j in jobs['jobs'])
 reports=[];members=0
 for artifact in arts['artifacts']:
  aid=artifact['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==artifact['size_in_bytes'] and 'sha256:'+H(raw)==artifact['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in mf['original_HTTP_members'][str(aid)].items():body=z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];members+=1
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED_SOURCE and b['actual_compiles']==7 and b['actual_links']==1 and b['actual_model_processes']==4
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ81.json'));assert r==load(native,'audit/NATIVE_'+str(aid)+'_FRESH_READ81_V1.json');bounded_report(r,True);assert r['actual_reader']==r['actual_producer']==QUALIFIED_SOURCE
  reports.append(dict(original_artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==616
 images=load(native,'audit/NATIVE_IMAGES81_V1.json');negative=load(native,'audit/NATIVE_NEGATIVE_CONTROLS81_V1.json');assert images['complete_native_image_pairs']==images['exact_native_image_pairs']==96 and images['nonexact_native_image_pairs']==0 and len(negative['controls'])==28 and all(row['refused'] for row in negative['controls'])
 return dict(actual_native_source=QUALIFIED_SOURCE,actual_native_run=48955601976,selected_native_jobs_terminal_success=4,original_HTTP_members_read=616,full_native_image_pair_comparisons=96,exact_native_image_pair_comparisons=96,actual_native_committed_intervals=32,actual_native_local_cells=64,actual_native_own_cold_image_pairs=16,actual_native_one_Newton_water_refusals=8,actual_native_outer_heat_refusals=8,actual_native_active_gas_refusals=4,inactive_incoming_gas_probes_NOT_SELECTED=4,actual_native_direct_retry_images=8,negative_native_report_or_custody_controls_refused=28,local_default_native_image_pairs_exact=68,local_default_stdout_pairs_exact=18,local_same_workspace_real_refusal_reconstruction_qualified=True,reports=reports,all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False)
