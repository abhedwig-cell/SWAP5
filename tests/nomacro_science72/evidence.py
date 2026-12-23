"""Read retained evidence at original actors; never execute a closed owner."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science72.current_scope import BASE,CANONICAL70,tree

def retained_read(a,name):
 row=a.manifest['files'][name]
 if 'member' in row:return a.read(name)
 assert 'retained_data' not in row
 body=a.original.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];a.read_rows[name]=row
 return body
def read_all(pin):
 a=RetainedArchive(pin)
 for name in a.manifest['files']:retained_read(a,name)
 return a
def own(name,expected):
 pin=json.loads(git('show','HEAD:integration/nomacro-science72/'+name));assert pin['data']==expected
 return read_all(pin)
def selected72():
 local=own('LOCAL_ORIGINAL_PROFILE_CUSTODY_V1.json','bcd1c39ba03bd14e0acd1221c634b548d2c3a98d')
 preservation=own('AFFECTED_PRESERVATION_CUSTODY_V1.json','e753bbe7eb936eba24c740a7856c94d2b3e2cbe8')
 native=own('NATIVE_ORIGINAL_HTTP_CUSTODY_V1.json','d33ecd69c61b61a100ecc9c78915cb98e1232bc1')
 first=own('FIRST_INNER64_REFUSAL_CUSTODY_V1.json','1a2f6bbf3f08830251dec33cc2d1e34fada663a5')
 assert first.manifest['result']['status']=='ORIGINAL_INNER64_COUPLING_REFUSAL_NOT_QUALIFIED'
 assert first.manifest['result']['accepted_intervals']==0 and not first.manifest['result']['whole_SWAP_energy_qualified']
 for o in ['O0','O2']:
  r=json.loads(local.read('audit/ALL_'+o+'_INDEPENDENT_READ_V1.json'))
  assert r['positive_intervals']==8 and r['local_cell_balances']==272
  assert r['local_residues_qualified_for_selected_intervals'] and r['full_energy_qualified_for_selected_intervals'] and r['own_joint_rollback_qualified_for_selected_intervals']
  assert not r['whole_SWAP_energy_qualified'] and r['excluded_pair_actual_selections']==0
 model=local.manifest['result']['models'];assert len(model)==39
 assert {p:H(v) for p,v in blobs('HEAD',model).items()}==model
 cross=json.loads(local.read('audit/CROSS_OPT_AND_FORWARD_CONTACT_READ_V1.json'));assert cross['complete_native_pairs']==20 and cross['no_context_or_physical_normalization']
 z=json.loads(preservation.read('audit/ZERO_PRESERVATION_INDEPENDENT_READ_V1.json'))
 j=json.loads(preservation.read('audit/JOINT_PRESERVATION_INDEPENDENT_READ_V1.json'))
 assert z['retained_full_native_pair_count']==556 and z['O0_O2_full_native_pair_count']==278
 assert j['original_full_native_frame_comparisons']==48 and j['O0_O2_full_native_frame_pairs']==24
 r=native.manifest['result'];assert r['original_jobs_success']==4 and r['accepted_intervals']==8 and r['local_cell_balances']==272
 assert r['full_post_refusal_retry_and_pristine_process_cold_equal_per_actor'] and r['all_unchanged_energy_and_mass_limits_pass']
 assert r['actual_invalid_contact_refusals']==24 and r['actual_late_outer_heat_refusals_with_inner_success']==4
 assert r['original_failed_cross_optimization_equality_assertion_remains_failure'] and not r['whole_frame_cross_optimization_bitwise_qualified']
 assert r['all_differences_are_one_ulp_actual_water_head_cell22'] and r['temperature_theta_inventories_origins_exteriors_and_all_other_native_words_exact']
 assert not r['runtime_robustness_qualified'] and r['original_source71_Windows_SIGSEGV_still_unresolved']
 run=json.loads(native.read('audit/ORIGINAL_RUNS72.json'))['workflow_runs'][0]
 jobs=json.loads(native.read('audit/ORIGINAL_JOBS72.json'))['jobs'];artifacts=json.loads(native.read('audit/ORIGINAL_ARTIFACTS72.json'))['artifacts']
 assert run['head_sha']==r['actual_producer']=='3455cf1cc399eeb05ab0aa000a70c4b9a4212ca0' and run['id']==48855446228 and run['conclusion']=='success'
 assert len(jobs)==len(artifacts)==4 and all(j['conclusion']=='success' for j in jobs)
 for a in artifacts:
  raw=native.read('original-http/'+str(a['id'])+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest']
  inner=zipfile.ZipFile(io.BytesIO(raw));assert inner.testzip() is None
  envelope=json.loads(native.read('audit/MATERIALIZATION_'+str(a['id'])+'.json'))
  assert set(envelope['materialized_members'])=={n for n in inner.namelist() if not inner.getinfo(n).is_dir()}
  for path,pin in envelope['materialized_members'].items():
   body=inner.read(path);assert len(body)==pin['bytes'] and H(body)==pin['sha256']
  build=json.loads(inner.read('BUILD.json'));assert build['model_source_sha256']==model and build['actual_source']==run['head_sha']
  assert build['actual_compiles']==4 and len(build['reused_objects'])==35 and all(e['returncode']==0 for e in build['events'])
  fresh=json.loads(native.read('audit/FRESH_NATIVE72_'+str(a['id'])+'.json'))
  assert fresh['actual_producer']==run['head_sha'] and fresh['positive_intervals']==2 and fresh['local_cell_balances']==68
  assert fresh['maxima']==json.loads(inner.read('PRODUCER_INDEPENDENT_READ72.json'))['maxima']
  before=inner.read('original/hot/before.bin');accepted=inner.read('original/hot/accepted.bin')
  for k in range(1,7):assert inner.read('original/hot/negative-'+str(k)+'-after.bin')==before
  assert inner.read('original/hot/late-refusal-after.bin')==before==inner.read('original/cold/before.bin')
  assert accepted==inner.read('original/cold/accepted.bin')==inner.read('original/cold/terminal-cold.bin')
 refusal=json.loads(native.read('audit/FIRST_NATIVE_CROSS_OPT_EQUALITY_REFUSAL_V1.json'));assert refusal['status']=='ORIGINAL_NATIVE_FULL_WORD_O0_O2_EQUALITY_ASSERTION_REFUSED'
 return dict(status='ACTUAL72_LOCAL_AND_ORIGINAL_NATIVE_ROBIN_ENERGY_OWN_ROLLBACK_AND_AFFECTED_PRESERVATION_RETAINED',local_data=local.pin['data'],native_data=native.pin['data'],preservation_data=preservation.pin['data'],first_refusal_data=first.pin['data'],actual_native_actor=run['head_sha'],actual_native_run=run['id'],selected_native_successes=4,distinct_local_physical_scenarios=4,distinct_native_physical_scenarios=1,selected_local_cell_balances=544,selected_native_cell_balances=272,old70_full_native_comparisons=556,old71_full_native_comparisons=48,per_actor_full_retry_pristine_cold_exact=True,local_O0_O2_full_native_pairs=20,native_Ubuntu_O2_pressure_head_one_ulp_difference_preserved=True,native_whole_frame_cross_optimization_bitwise_qualified=False,all_unchanged_physical_budgets_pass=True,original_inner64_refusal_remains_refusal=True,original_cross_opt_equality_refusal_remains_refusal=True,whole_SWAP_energy_qualified=False,actual_retained_members_read=sum(len(a.read_rows) for a in [local,preservation,native,first]))

def retained_predecessors():
 # These are pure actual-actor byte inspectors, not verify/check owners.
 from tests.nomacro_science70.evidence import predecessor69,qualified70,archive,member
 old69=predecessor69();old70=qualified70();assert not old70['whole_SWAP_energy_qualified']
 code,cm=archive('b8a4e882dada58b9d652e6adfbaa82c4c9326cae','integration/nomacro-science70/AUDIT/SCIENCE70_CODE_ADMISSION_RAW_V1.zip','fad96a992ee70dd6c0c3c05de5df948b13475246daf92ddf61a7dd769f33feec')
 meta,mm=archive('e31166b09bd019dc097ce97e46faea1874c5c8fe','integration/nomacro-science70/AUDIT/SCIENCE70_METADATA_SCOPE_V1.zip','8232c33f21854356bbdffba9552acab1daff05c2d8619b987ab52ab533e3c1ff')
 ca,ma=cm['actual_admission'],mm['actual_metadata_actors'];assert ca['M']==ma['P']=='c2b04653766c0a6bf7db5c54c5032e28dc8124eb' and ma['M']==CANONICAL70
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert ca['premerge_guard_observed_zero_exit_before_separate_merge_call'] and mm['hard_guard_observed_exit0_tool_chunk'] and mm['separate_later_merge_performed']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  assert member(code,cm,label+'_RAW_COMMIT.bin')==git('cat-file','commit',ca[label])
  assert git('rev-parse',ca[label]+'^{tree}').decode().strip()==ca['actual_tree']
  r=json.loads(member(code,cm,label+'.json'));assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  assert member(meta,mm,'METADATA_'+label+'_RAW_COMMIT.bin')==git('cat-file','commit',ma[label])
  s=json.loads(member(meta,mm,'METADATA_'+label+'_SCOPE70_V1.json'));assert s.pop('actual_metadata_head')==ma[label];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 before,after=tree(ca['M']),tree(ma['M']);assert {p for p in set(before)|set(after) if before.get(p)!=after.get(p)}==set(ma['changed_metadata_paths'])
 archives={}
 for role,name in [('trajectory','LOCAL_TRAJECTORY_CUSTODY.json'),('native','NATIVE_READ_PROBE_CUSTODY.json'),('address','ADDRESS_DIAGNOSTIC_CUSTODY.json')]:
  archives[role]=read_all(json.loads(git('show',BASE+':integration/nomacro-science71/'+name)))
 trajectory=archives['trajectory'].manifest['result'];assert trajectory['local_joint_multistep_process_cold_qualified']
 assert {p:H(v) for p,v in blobs(BASE,trajectory['models']).items()}==trajectory['models']
 first=json.loads(retained_read(archives['native'],'audit/FIRST_NATIVE_HTTP_FRESH_READ71_V1.json'))
 probe=json.loads(retained_read(archives['native'],'audit/WINDOWS_O2_PROBE_FRESH_READ71_V1.json'))
 address=json.loads(retained_read(archives['address'],'audit/ADDRESS_DIAGNOSTIC_INDEPENDENT_READ71_V1.json'))
 assert first['original_jobs_success']==3 and first['original_jobs_failure']==1
 assert first['actual_original_trajectory_components_completed_and_independently_read']==4
 assert first['actual_original_joint_components_successfully_completed_and_independently_read']==3
 assert probe['original_matrix_SIGSEGV_still_failure'] and not probe['runtime_robustness_qualified']
 assert probe['original_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and probe['actual_completed_distinct_physical_cases']==12
 assert address['complete_AddressSanitizer_instrumentation_confirmed'] and address['no_reported_address_error_in_selected_execution']
 assert address['original_Windows_SIGSEGV_still_failure'] and address['three_prior_compiler_censors_still_censored']
 assert not address['original_O2_runtime_qualification'] and not address['universal_UndefinedBehaviorSanitizer_coverage']
 raw=git('show','c19898a252b0e91c29875be5bfdec315619d762e:integration/nomacro-science71/RAW/SCIENCE71_FIRST_ORIGINAL_NATIVE_HTTP_V1.zip')
 assert H(raw)=='dc879bee820ff7483491772dada2a787294cc475fcf4fcbcc4f23fe43520e37c'
 outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None
 for name in outer.namelist():
  if name.startswith('artifacts/') and name.endswith('.zip'):
   inner=zipfile.ZipFile(io.BytesIO(outer.read(name)));assert inner.testzip() is None
   if name=='artifacts/16538677813.zip':assert b'SIGSEGV' in inner.read('joint/model_N4.stderr')
 return dict(actual69=old69,actual70=old70,actual70_code_admission_M=ca['M'],actual70_metadata_M=ma['M'],actual70_C_genuineS_M_reports_and_raw_commits_read=True,actual_closed71_source=BASE,retained71_original_trajectory_components=4,retained71_original_joint_success_components=3,original71_failed_Windows_O2_job_still_failed=True,original71_failure_cause='UNRESOLVED_NOT_REPRODUCED',selected_original71_binary_probes_and_address_diagnostic_retained=True,three_original_sanitizer_compiler_censors_still_censored=True,retained71_runtime_robustness_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,whole_SWAP_energy_qualified=False)
