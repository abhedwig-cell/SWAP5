"""Read immutable actual admissions and original model/read-only packages; no closed owner."""
import io,json,zipfile
from collections import Counter
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.evidence import raw_commit
from tests.nomacro_science79.current_scope import BASE,QUALIFIED_SOURCE,MODEL_SOURCE
from tests.nomacro_science78.evidence import selected78
def load(ar,name):return json.loads(ar.read(name))
def canonical78():
 receipt=json.loads(git('show',BASE+':integration/nomacro-science78/CANONICAL_ADMISSION_RECEIPT.json'))
 code=RetainedArchive(receipt['code_admission_custody'])
 meta=RetainedArchive(dict(data='ba2648679a0cfa6a08b751990ce182834f46d66c',path='integration/nomacro-science78/AUDIT/SCIENCE78_METADATA_SCOPE_V1.zip',sha256='d078cb4da2b9144e6575e572e4af800df73f5b373c8177deea2cc8ec70d59213'))
 ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca==receipt['actual_code_admission'] and ca['M']==ma['P']=='aee74d05a621bed247bbac449c876be89963c684' and ma['M']==BASE
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and ca['hard_guard_observed_tool_chunk']=='20d512'
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='7ccb17' and meta.manifest['separate_later_merge_performed'] and meta.manifest['metadata_scopes_evaluated_at_explicit_actual_C_S_M_not_retention_actor']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT78.bin'),ca[label],ca['actual_tree']);r=load(code,label+'78.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);r=load(meta,'METADATA_'+label+'_SCOPE78_V1.json');assert r.pop('actual_metadata_head')==ma[label] and not r['sealed_code_or_science_owner_executed'];scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert git('rev-parse',ca['M']+'^{tree}').decode().strip()==ca['actual_tree'] and git('rev-parse',BASE+'^{tree}').decode().strip()==ma['actual_tree']
 cuts=meta.manifest['automatic_context_cut'];assert len(cuts)==3
 for name,cut in cuts.items():
  assert not cut['scientific_PASS'] and cut['actual_model_executions_not_inferred']
  if name!='METADATA_M_pull_request_LATEST_CONTROL.json':assert cut['all_observed_terminal'] and not cut['pending_ordinary_cancel_202']
  for row in cut['pending_ordinary_cancel_202']:assert row['head_sha']==BASE and row['ordinary_cancel_http_status']==202 and row['role']=='NOT_SELECTED_METADATA_ONLY_NOT_NEW_SCIENTIFIC_PASS'
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED' and ca['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,all_original_failure_censor_pressure_and_integral_roles_preserved=True,metadata_pending_observation_cut_preserved_without_invented_terminal_or_PASS=True,old_closed_owners_executed=False)
EXPECTED={'LOCAL_CUSTODY_V1.json':'1d94fa3f4d3d75efb8fb7bd441cdabab507565c1','FIRST_NATIVE_CUSTODY_V1.json':'301f699e5036949b9dded9f3b114fc88df805029','FIRST_READ_ONLY_CUSTODY_V1.json':'cf372ddea4cab55009f8ec199693d29170949432','NATIVE_CUSTODY_V1.json':'6c7cb5a6cac1da78c77a1f0b5f10d80d1a66c0c0'}
COUNTS=dict(committed_intervals=104,local_cells=208,cold_native_image_pairs=52,actual_one_Newton_water_refusals=0,actual_outer_heat_refusals=0,actual_active_gas_donor_refusals=0,exact_direct_retry_images=0,stale_refusals=104,forged_refusals=312)
def bounded_report(r,native):
 assert r['counts']==COUNTS and r['native_actor']==native and len(r['rows'])==104
 assert r['bounded_cold_bare_atmosphere_actual_water_energy_qualified'] and r['bounded_own_new_grid_process_cold_stale_forged_qualified'] and r['unchanged78_inner_refusal_qualification_reused_as_data_only']
 assert r['all_original_energy_and_mass_limits_unchanged'] and r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
 for key in ['whole_SWAP_energy_qualified','actual_original_frozen_material_transport_qualified','production_B1_heat_defect_established','universal_private_rollback_qualified','runtime_robustness_qualified','absolute_continuum_accuracy_certified']:assert r[key] is False
 for key in ['local_complete_energy','fixed_origin_local_cumulative_energy','column_complete_interval_energy','fixed_origin_global_complete_energy']:assert 0<=r['maxima'][key]<=1e-5
 assert r['maxima']['unchanged_primitive_interface_max']<=1e-5/1024
 for key in ['local_actual_Reference_water','native_vs_inventory_local_water','fixed_origin_global_water','fixed_origin_global_gas']:assert 0<=r['maxima'][key]<=1e-12
 assert r['maxima']['explicit_actual_hydraulic_thermal_inventory_representation']<=1e-12/16
 for row in r['rows']:assert row['actual_evaporated_mass_kg_m2']>0 and row['vapor_enthalpy_J_m2']>1
def temporal_report(t):
 assert len(t['trends'])==72 and t['every_unresolved_field_preserved'] and not t['absolute_continuum_accuracy_certified'] and not t['whole_SWAP_energy_qualified']
 for exposure,resolved,unresolved in [('short',25,11),('long',27,9)]:
  rows=[r for r in t['trends'] if r['exposure']==exposure];assert Counter(r['max_norm_status'] for r in rows)=={'RESOLVED_EMPIRICAL_FIRST_ORDER':resolved,'NOT_RESOLVED':unresolved}
  for r in rows:
   if r['max_norm_fine_difference']<=8*r['max_resolution_floor']:assert r['max_norm_status']=='NOT_RESOLVED'
   for c in r['cells']:
    if c['fine_difference']<=8*c['resolution_floor']:assert c['status']=='NOT_RESOLVED'
 assert not t['empirical_max_norm_first_order_all_short_fields'] and not t['empirical_max_norm_first_order_all_long_fields']
def selected79():
 ars={}
 for name,expected in EXPECTED.items():
  pin=json.loads(git('show','HEAD:integration/nomacro-science79/'+name));assert pin['data']==expected;ars[name]=RetainedArchive(pin)
 local,first,firstro,native=[ars[n] for n in EXPECTED]
 for opt in ['O0','O2']:
  b=load(local,'audit/LOCAL_'+opt+'_BALANCE79_V1.json');t=load(local,'audit/LOCAL_'+opt+'_TEMPORAL79_V1.json');bounded_report(b,False);temporal_report(t)
 assert local.manifest['exact_local_image_pairs']==208 and local.manifest['complete_local_O0_O2_image_pairs']==208
 assert first.manifest['original_jobs_success']==3 and first.manifest['original_jobs_failure']==1 and first.manifest['original_Ubuntu_O2_clock_assertion_job_still_failure'] and first.manifest['all_four_original_build_and_model_steps_terminal_success']
 assert firstro.manifest['compiler_executions']==firstro.manifest['model_executions']==0
 mf=native.manifest;assert mf['actual_model_producer']==MODEL_SOURCE and mf['actual_qualified_reader']==QUALIFIED_SOURCE and mf['qualified_read_only_run']==48935187405 and mf['qualified_read_only_jobs_terminal_success']==4
 assert mf['original_Ubuntu_O2_clock_assertion_job_still_failure'] and mf['first_read_only_Windows_audit_wrapper_failures_preserved'] and mf['compiler_executions']==mf['model_executions']==0
 models=json.loads(git('show','HEAD:tests/nomacro_science79/SELECT_NATIVE79.json'))['source_sha256'];assert len(models)==40 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 model_members=0
 for aid,rows in first.manifest['original_HTTP_members'].items():
  raw=first.read('original-http/'+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in rows.items():b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'];model_members+=1
  build=json.loads(z.read('BUILD.json'));assert build['actual_source']==MODEL_SOURCE and build['source_sha256']==models and build['actual_model_processes']==20 and build['committed_intervals']==104
 assert model_members==1430
 run=load(native,'audit/QUALIFIED_READ_ONLY_ORIGINAL_RUN79.json');jobs=load(native,'audit/QUALIFIED_READ_ONLY_ORIGINAL_JOBS79.json');assert run['head_sha']==QUALIFIED_SOURCE and run['conclusion']=='success' and len(jobs['jobs'])==4 and all(j['conclusion']=='success' for j in jobs['jobs'])
 summary=load(native,'audit/QUALIFIED_NATIVE79_FRESH_ROOT_READ_SUMMARY_V1.json');reports=[];members=0
 for aid,rows in mf['original_HTTP_members'].items():
  raw=native.read('original-read-only-http/'+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,row in rows.items():b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'];members+=1
  c=json.loads(z.read('READ_ONLY_CUSTODY79.json'));assert c['actual_reader']==QUALIFIED_SOURCE and c['actual_model_producer']==MODEL_SOURCE and c['compiler_executions']==c['model_executions']==0 and c['only_Git_and_current_readers_permitted'] and c['original_failed_job_still_failure']
  r=json.loads(z.read('BALANCE79.json'));t=json.loads(z.read('TEMPORAL79.json'));bounded_report(r,True);temporal_report(t)
  assert r['actual_reader']==t['actual_reader']==QUALIFIED_SOURCE and r['actual_producer']==t['actual_producer']==MODEL_SOURCE and t['new_subinterval_balance_report_sha256']==H(z.read('BALANCE79.json'))
  match=[v for v in summary['rows'] if v['read_only_artifact']==int(aid)];assert len(match)==1 and match[0]['all_original_model_members_verified'] and match[0]['LF_normalized_balance_bytes_exact'] and match[0]['each_temporal_report_bound_to_its_own_original_balance_bytes']
  rootb=native.read('audit/QUALIFIED_ROOT_NATIVE79_'+str(c['original_artifact'])+'_BALANCE.json');roott=load(native,'audit/QUALIFIED_ROOT_NATIVE79_'+str(c['original_artifact'])+'_TEMPORAL.json');assert rootb.replace(b'\r\n',b'\n')==z.read('BALANCE79.json').replace(b'\r\n',b'\n') and roott.pop('new_subinterval_balance_report_sha256')==H(rootb);t.pop('new_subinterval_balance_report_sha256');assert t==roott
  reports.append(dict(original_model_artifact=c['original_artifact'],read_only_artifact=int(aid),optimization=r['optimization'],counts=r['counts'],maxima=r['maxima']))
 assert members==28 and len(reports)==4
 dif=load(native,'audit/NATIVE_IMAGE_DIFFERENCES79_V1.json');assert [dif[k] for k in ['complete_native_image_pairs','exact_native_image_pairs','nonexact_native_image_pairs']]==[1248,1164,84] and dif['no_material_header_context_or_origin_differences'] and dif['own_hot_cold_image_pairs_exact_per_original_actor']
 neg=load(native,'audit/NATIVE_NEGATIVE_CONTROLS79_V1.json');assert len(neg['controls'])==20 and all(c['refused'] for c in neg['controls']) and len(neg['clock_controls'])==42
 return dict(actual_original_model_producer=MODEL_SOURCE,actual_qualified_reader=QUALIFIED_SOURCE,original_model_run=48932985153,qualified_read_only_run=48935187405,qualified_read_only_jobs_terminal_success=4,original_model_job_success=3,original_model_job_failure=1,original_model_members_read=model_members,qualified_read_only_members_read=members,complete_native_image_pairs=1248,exact_native_image_pairs=1164,nonexact_native_image_pairs=84,typed_maximum_native_differences=dif['maximum_absolute_typed_differences'],negative_controls_refused=20,independent_clock_controls=42,reports=reports,all_physical_and_primitive_limits_unchanged=True,short_first_order_fields=25,short_unresolved_fields=11,long_first_order_fields=27,long_unresolved_fields=9,all_fields_temporally_qualified=False,whole_SWAP_energy_qualified=False)
