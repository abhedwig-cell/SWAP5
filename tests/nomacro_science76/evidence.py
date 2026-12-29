"""Immutable75 actual admission and original76 native temporal evidence as data."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science75.evidence import archive,load,raw_commit
from tests.nomacro_science76.current_scope import BASE,QUALIFIED_SOURCE
CODE=dict(data='d742db6a1f0ca045d550acaefd5c7f244208af0d',path='integration/nomacro-science75/AUDIT/SCIENCE75_CODE_ADMISSION_RAW_V1.zip',sha256='aa0348f7fcf17ce349ae0b7fec06033b749149a5a063894180e6925e83b60bcd')
META=dict(data='d9fdb08a93aa5aa17614afa97dbf42f7c3bc26ac',path='integration/nomacro-science75/AUDIT/SCIENCE75_METADATA_SCOPE_V1.zip',sha256='1009babfa1d4a04015a94f1c7443743dd9812f05595765cd3204012e3e575b44')
EXPECTED={'SHORT_CUSTODY_V1.json':'d68c85f69d5526f02131447d75ffa26fc11d53cb','LONG_CUSTODY_V1.json':'a0ab0667ded2cb70987a3a299181436a3c03c897','NATIVE_CUSTODY_V1.json':'f9692b4b22a49629ef66be8cf41d07c11c8bc450'}
def canonical75():
 code=archive(CODE);meta=archive(META);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 receipt=json.loads(git('show',BASE+':integration/nomacro-science75/CANONICAL_ADMISSION_RECEIPT.json'))
 assert receipt['actual_code_admission']==ca and ca['M']==ma['P']=='8ea30ac0d6478cac420abffab91eea7a7cb04587' and ma['M']==BASE
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert ca['premerge_guard_observed_zero_exit_before_separate_merge_call'] and ca['hard_guard_observed_tool_chunk']=='7ee05e'
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='87b821' and meta.manifest['separate_later_merge_performed']
 for key in ['bounded_frozen_profile_energy_qualified','bounded_own_inner_water_and_heat_rollback_qualified','affected_warm_original34_O0_O2_preserved','original_default_B1_heat_source_unchanged','original71_failed_Windows_O2_job_still_failure','three_original_sanitizer_compiler_censors_still_censored','two_first73_process_censors_still_censored','original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word','later_native74_energy_integral_low_words_explicitly_preserved','original75_first_compile_failure_preserved','original75_first_low_word_control_assertion_failure_preserved']:assert ca[key]
 assert ca['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and ca['historical_scientific_equivalence']=='NOT_QUALIFIED'
 for key in ['whole_SWAP_energy_qualified','runtime_robustness_qualified','universal_private_rollback_qualified','original_B1_heat_defect_established','production_default_heat_repair_selected','native_whole_project_cross_opt_bitwise_qualified']:assert ca[key] is False
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT75.bin'),ca[label],ca['actual_tree'])
  r=load(code,label+'75.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree'])
  r=load(meta,'METADATA_'+label+'_SCOPE75_V1.json');assert r.pop('actual_metadata_head')==ma[label]
  assert not r['sealed_code_or_science_owner_executed'] and r['compiler_executions']==r['model_executions']==0;scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert git('rev-parse',ca['M']+'^{tree}').decode().strip()==ca['actual_tree'] and git('rev-parse',BASE+'^{tree}').decode().strip()==ma['actual_tree']
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,all_original_failure_censor_pressure_and_integral_roles_preserved=True,old_closed_owners_executed=False)
def report(r,scale):
 assert r['duration_scale']==scale and r['native_actor'] and r['actual_reader']==r['actual_producer']==QUALIFIED_SOURCE
 assert r['selected_complete_energy_and_local_mass_balances_qualified'] and r['selected_active_gas_donor_refusal_and_direct_retry_qualified']
 assert r['counts']==dict(new_hot_intervals=42 if scale==10 else 39,targeted_cold_replay_intervals=1,reused_coarse_intervals_without_model_execution=0 if scale==10 else 3,independently_read_intervals=43,local_cells=86,actual_active_gas_donor_refusals=4,exact_direct_retry_images=4)
 assert r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
 assert not r['absolute_continuum_accuracy_certified'] and not r['whole_SWAP_energy_qualified'] and r['historical_scientific_equivalence']=='NOT_QUALIFIED'
 assert r['unresolved_temporal_fields']==(['infiltration:ice','extraction:ice'] if scale==1 else []) and r['selected_full_endpoint_temporal_first_order_trend_qualified']==(scale==10)
 energy={'local_complete_energy','local_cumulative_complete_energy','column_complete_interval_energy','column_cumulative_complete_energy'}
 fractions={'caloric_u0_rounding':1e-5/64,'caloric_u1_rounding':1e-5/64,'interface_energy_consistency':1e-5/1024,'fixed_rate_interior_contact':1e-5/1024,'complete_exterior_energy':1e-5/64,'phase_caloric_representation':1e-5/64}
 assert len(r['maxima'])==22
 for key,value in r['maxima'].items():assert 0<=value<=(1e-5 if key in energy else fractions.get(key,1e-12)),(key,value)
 for scenario,fields in r['temporal_comparisons'].items():
  for field,v in fields.items():
   if scale==1 and field=='ice':assert not v['resolved_above_eight_times_floor'] and not v['qualified_for_selected_case']
   else:assert v['resolved_above_eight_times_floor'] and v['first_order_window_pass'] and v['qualified_for_selected_case'] and 1.75<=v['observed_ratio']<=2.25
def selected76():
 ars={}
 for name,expected in EXPECTED.items():
  pin=json.loads(git('show','HEAD:integration/nomacro-science76/'+name));assert pin['data']==expected;ars[name]=archive(pin)
 short,long,native=[ars[n] for n in EXPECTED]
 assert short.manifest['whole_SWAP_energy_qualified'] is False and not short.manifest['full_endpoint_temporal_qualification'] and short.manifest['ice_temporal_differences_still_unresolved_for_both_scenarios']
 assert long.manifest['selected_long_full_endpoint_empirical_first_order_trend_qualified'] and long.manifest['short_ice_temporal_differences_still_unresolved']
 mf=native.manifest;assert mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED_SOURCE and mf['run']==48915992804
 expected=dict(original_HTTP_packages=4,original_inner_files=1568,actual_compiles=8,actual_links=8,exact_physical_objects_reused=240,actual_model_processes=52,actual_Reference_attempts=396,new_committed_intervals=332,old_coarse_intervals_read_without_replay=12,independently_read_intervals=344,independently_read_local_cells=688,actual_incoming_gas_donor_refusals=32,exact_direct_retry_images=32,complete_native_image_pairs=996,exact_native_image_pairs=996)
 for key,value in expected.items():assert mf[key]==value
 selection=json.loads(git('show','HEAD:tests/nomacro_science76/SELECT_NATIVE76.json'))
 for driver,models in selection['source_sha256'].items():
  assert len(models)==31 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
  cohort='long' if 'long_' in driver else 'short'
  for p,sha in models.items():assert H(native.read('actual-'+cohort+'-physical-closure/'+p))==sha
 for p in ['tests/nomacro_science76/build76.py','tests/nomacro_science76/read76.py','tests/nomacro_science76/native_cache76.py','tests/nomacro_science76/READ_CRITERIA_V1.json']:assert git('show','HEAD:'+p)==native.read('actual-producer-and-reader-source/'+p)
 http=load(native,'audit/ORIGINAL_ARTIFACTS76.json');run=load(native,'audit/ORIGINAL_RUN76.json');jobs=load(native,'audit/ORIGINAL_JOBS76.json')
 assert run['head_sha']==QUALIFIED_SOURCE and run['status']=='completed' and run['conclusion']=='success' and len(jobs['jobs'])==len(http['artifacts'])==4
 assert all(j['conclusion']=='success' for j in jobs['jobs']);reports=[];members=0
 for artifact in http['artifacts']:
  aid=artifact['id'];body=native.read('original-http/'+str(aid)+'.zip');assert len(body)==artifact['size_in_bytes'] and 'sha256:'+H(body)==artifact['digest']
  z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  for info in z.infolist():
   if not info.is_dir():assert z.read(info.filename)==native.read('native-'+str(aid)+'/'+info.filename);members+=1
  for cohort,scale in [('short',1),('long',10)]:
   r=json.loads(z.read(cohort+'/PRODUCER_INDEPENDENT_READ76.json'));assert r==load(native,'audit/FRESH_NATIVE76_'+str(aid)+'_'+cohort.upper()+'.json');report(r,scale)
   reports.append(dict(artifact=aid,cohort=cohort,optimization=r['optimization'],counts=r['counts'],maxima=r['maxima'],temporal_comparisons=r['temporal_comparisons'],unresolved=r['unresolved_temporal_fields']))
 assert members==1568
 controls=load(native,'audit/NATIVE_IMAGES_AND_CONTROLS76_V1.json');assert len(controls['pairs'])==6 and controls['actual_pairs']==controls['exact_pairs']==996
 assert len(controls['controls'])==4 and all(c['refused'] for c in controls['controls'][:3]) and controls['controls'][3]['greater_than_1000_energy_budgets']
 return dict(actual_native_producer=QUALIFIED_SOURCE,actual_native_run=mf['run'],selected_terminal_success=4,original_HTTP_members_read=members,full_image_pair_comparisons=996,all_996_selected_image_pairs_exact=True,all_original_fixed_limits_unchanged=True,short_ice_still_unresolved=True,long_endpoint_temporal_empirical_first_order_trend_resolved=True,absolute_continuum_accuracy_certified=False,reports=reports,whole_SWAP_energy_qualified=False,**expected)
