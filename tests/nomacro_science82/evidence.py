"""Read immutable actual81 admission and original82 science; no closed owner."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit,selected81
from tests.nomacro_science82.current_scope import BASE,QUALIFIED
PINS={
 'sign':dict(data='c10dadf04eed54382eb326ac8b3eab108e5222fa',path='integration/nomacro-science82/RAW/SCIENCE82_ORIGINAL_FIXED_FLUX_SIGN_PROTOCOL_REFUSAL_V1.zip',sha256='e2fa39ca41b33d4b2148d133b6155fde917782dc6e38c44731ad04f688457ecb'),
 'pilot':dict(data='0bee45813b90cae9847d62be6f93bca88ded826a',path='integration/nomacro-science82/RAW/SCIENCE82_LOCAL_ONE_INTERVAL_MELT_DELIVERY_PILOT_V1.zip',sha256='790320846a81834ef77ea7dc57af31327245a1046dee427975e9f775fb3a6044'),
 'local':dict(data='c60b8a368ace6ac29ae30771aff4852b3ca9ff1f',path='integration/nomacro-science82/RAW/SCIENCE82_LOCAL_PERSISTENT_MELT_DELIVERY_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY_V1.zip',sha256='dfbdb2f5f879760932596459a9839e7f3b91ec8e75957a9cb1f7276b08d2a442'),
 'native':dict(data='bfcbdfd89919852091a8312595cd03976c8377a6',path='integration/nomacro-science82/RAW/SCIENCE82_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip',sha256='809b410d3e2ad7c5f85d0632799497c4a4ddf89e03dfa40a2be2c9caa7fd56b5')}
CODE81=dict(data='04799e5ecd3eb6d43b4053e03151c51a7ea8732f',path='integration/nomacro-science81/AUDIT/SCIENCE81_CODE_ADMISSION_RAW_V1.zip',sha256='53fe9fa3de474e454b80760dfbda6ddd38622a31964af4f90ed1341fe5ab7a1a')
META81=dict(data='71ea4be28947cbbd7b40d32371995bf63e1adc65',path='integration/nomacro-science81/AUDIT/SCIENCE81_METADATA_SCOPE_V1.zip',sha256='0511618dec328fe31dff80a0da076fb3323daba7a545fb8443c295ee60f2a4b1')
COUNTS=dict(committed_intervals=4,local_cells=8,cold_native_image_pairs=2,actual_one_Newton_water_refusals=1,actual_outer_heat_refusals=1,actual_active_gas_donor_refusals=0,exact_direct_retry_images=1,stale_refusals=4,forged_refusals=12)
def load(ar,name):return json.loads(ar.read(name))

def canonical81():
 code,meta=RetainedArchive(CODE81),RetainedArchive(META81);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='aacee5e9b29a0757672f83c8f65526f694ee0b3e' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='758382' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='337d66' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT81.bin'),ca[label],ca['actual_tree']);r=load(code,label+'81.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE81_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 inherited=selected81() # Immutable evidence reader only; never current_scope81/verify81.
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected81_evidence=inherited,old_closed_owners_executed=False,old_owner_HEAD_projected=False,original_pending_automatic_observation_cut_preserved=True)

def bounded_report(r,native):
 assert r['counts']==COUNTS and r['native_actor']==native and len(r['rows'])==4
 assert r['bounded_own_accepted_state_refusal_retry_and_cold_qualified'] and r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
 for key in ['whole_SWAP_energy_qualified','production_B1_heat_defect_established','universal_private_rollback_qualified']:assert r[key] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['local_complete_energy','fixed_origin_local_cumulative_energy','column_complete_interval_energy','fixed_origin_global_complete_energy','surface_full_phase_energy']:assert 0<=r['maxima'][key]<=1e-5
 for key in ['unchanged_primitive_interface_max','independent_skin_contact_law','actual_skin_interface']:assert 0<=r['maxima'][key]<=1e-5/1024
 for key in ['local_actual_Reference_water','native_vs_inventory_local_water','fixed_origin_global_water','fixed_origin_global_gas']:assert 0<=r['maxima'][key]<=1e-12
 for key in ['explicit_actual_hydraulic_thermal_inventory_representation','shared_melt_mass_error','shared_phase_reference_top_mass']:assert 0<=r['maxima'][key]<=1e-12/16
 for row in r['rows']:assert row['skin_temperature_C']==0 and row['stored_surface_ice_kg_m2']>0 and row['actual_snowfall_kg_m2']>0 and row['actual_sublimated_ice_kg_m2']>0 and row['liquid_top_advective_J_m2']==0 and row['vapor_enthalpy_J_m2']>0

def selected82():
 archives={k:RetainedArchive(v) for k,v in PINS.items()}
 for ar in archives.values():
  for name in ar.manifest['files']:ar.read(name)
 sign,pilot,local,native=[archives[k] for k in ['sign','pilot','local','native']]
 failed=load(sign,'original-O0/BUILD.json');assert failed['actual_source']=='b400d1c239090fa68393d240dabf29f55d692825' and failed['status']=='FAILED_OR_CENSORED_frozen_hot' and failed['committed_intervals']==0 and [e['returncode'] for e in failed['events']]==[0,0,1]
 assert sign.manifest['actual_completed_coupling_previews']==16
 pb=load(pilot,'pilot-O0/BUILD.json');assert [e['returncode'] for e in pb['events']]==[0,0,0] and pb['committed_intervals']==1 and pb['status']=='BUILDING_PILOT82'
 assert b'AssertionError' in pilot.read('audit/PILOT_V2_BUILDER82.log') and b'NameError' in pilot.read('audit/PILOT_V2_READ82.log')
 assert local.manifest['full_O0_O2_native_image_pairs']==local.manifest['exact_native_image_pairs']==8
 for opt in ['O0','O2']:
  r=load(local,'audit/PERSISTENT_'+opt+'_READ_V1.json');bounded_report(r,False);assert r['actual_reader']=='c30879bb46a2f7928304f4e4762339f77849ee33' and r['actual_producer']=='95290ea87ec8ae4b46cc9f57803f90ca2cda09e0'
  controls=load(local,'audit/PERSISTENT_'+opt+'_CONTROLS_V1.json');assert len(controls['refused'])==8
 mf=native.manifest;assert mf['actual_run']==48963559067 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 for key,value in dict(original_HTTP_packages=4,original_HTTP_members_count=492,actual_compiles=4,actual_links=4,exact_unchanged_same_host_native81_objects_reused=152,actual_model_processes=8,committed_intervals=16,local_cells=32,cold_native_image_pairs=8,actual_one_Newton_water_refusals=4,actual_outer_heat_refusals=4,incoming_gas_refusal_NOT_SELECTED_INACTIVE=4,exact_direct_retry_images=4,stale_refusals=16,forged_refusals=48,full_native_image_pair_comparisons=48,exact_native_image_pair_comparisons=48,physical_reader_controls_refused=32).items():assert mf[key]==value
 models=json.loads(git('show',QUALIFIED+':tests/nomacro_science82/SELECT_NATIVE82.json'))['source_sha256'];assert len(models)==39 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 for p,sha in models.items():assert H(native.read('actual-physical-closure/'+p))==sha
 run=load(native,'audit/ORIGINAL_RUN82.json');jobs=load(native,'audit/ORIGINAL_JOBS82.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS82.json')
 assert run['head_sha']==QUALIFIED and run['id']==48963559067 and run['status']=='completed' and run['conclusion']=='success'
 assert len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in jobs['jobs'])
 reports=[];members=0
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in mf['original_HTTP_members'][str(aid)].items():body=z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];members+=1
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED and b['actual_compiles']==1 and b['actual_links']==1 and b['actual_model_processes']==2 and b['committed_intervals']==4
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ82.json'));assert r==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_READ82.json');bounded_report(r,True);assert r['actual_reader']==r['actual_producer']==QUALIFIED
  controls=json.loads(z.read('PRODUCER_READER_CONTROLS82.json'));assert controls==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_CONTROLS82.json') and len(controls['refused'])==8
  reports.append(dict(original_artifact=aid,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==492
 fresh=load(native,'audit/FOUR_NATIVE_FRESH_READ82_V1.json');assert fresh['full_native_image_pair_comparisons']==fresh['exact_native_image_pair_comparisons']==48 and len(fresh['comparisons'])==48 and all(v['exact'] for v in fresh['comparisons'])
 return dict(actual_native_source=QUALIFIED,actual_native_run=48963559067,selected_native_jobs_terminal_success=4,original_HTTP_members_read=492,full_native_image_pair_comparisons=48,exact_native_image_pair_comparisons=48,actual_native_committed_intervals=16,actual_native_local_cells=32,actual_native_own_cold_image_pairs=8,actual_native_one_Newton_water_refusals=4,actual_native_outer_heat_refusals=4,incoming_gas_refusal_NOT_SELECTED_INACTIVE=4,actual_native_direct_retry_images=4,reader_physical_mutations_refused=32,local_full_native_O0_O2_pairs_exact=8,original_sign_refusal_no_committed_interval_preserved=True,original_successful_pilot_model_and_trailing_builder_failure_distinguished=True,original_first_reader_NameError_preserved=True,reports=reports,all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False)
