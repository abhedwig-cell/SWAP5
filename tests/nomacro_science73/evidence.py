"""Actual immutable actors and raw bytes; no closed source/science owner runs."""
import copy,hashlib,io,json,re,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science73.current_scope import BASE,tree
EXPECTED={
 'material':('LOCAL_MATERIAL_CUSTODY_V1.json','2b09c4a0b141016f41ca8ba61a0523e9378cc03a'),
 'local':('LOCAL_JOINT_CUSTODY_V1.json','76f9b8f8c435910d3bcd2d4f1412d8fc274a312c'),
 'preservation':('AFFECTED_PRESERVATION_CUSTODY_V1.json','8b0de164ffa783c77ff11dc910fdd331ffd70213'),
 'native':('NATIVE_ORIGINAL_HTTP_CUSTODY_V1.json','84de1f0ade454773ad6039e1907b02e362da0a36')}
def archive(role):
 name,expected=EXPECTED[role];pin=json.loads(git('show','HEAD:integration/nomacro-science73/'+name));assert pin['data']==expected
 return RetainedArchive(pin)
def load(a,path):return json.loads(a.read(path))
def budgets(r):
 assert r['local_residues_qualified_for_selected_intervals'] and r['full_energy_qualified_for_selected_intervals'] and r['own_joint_rollback_qualified_for_selected_intervals']
 assert not r['whole_SWAP_energy_qualified'] and r['historical_scientific_equivalence']=='NOT_QUALIFIED' and r['excluded_pair_actual_selections']==0
 exact={'Darcy_gradient':1e-12,'bare_top_water':1e-12,'native_water_endpoint':1e-12,'source_input':1e-12,'sink_input':1e-12,'Darcy_face':1e-12,
  'interior_conduction':1e-5/1024,'bottom_Robin':1e-5/1024,'surface_contact':1e-5/1024,'top_conduction':1e-5/1024,'bare_skin_energy':1e-5/1024}
 for key,value in r['maxima'].items():
  if key in exact:limit=exact[key]
  elif key in ['local_energy','whole_energy']:limit=1e-5
  elif key.startswith(('model_exterior_','model_residual_','origin_residual_','stock_')):limit=1e-5/64 if key.endswith('_0') else 1e-12
  else:assert key in ['local_water','local_gas','whole_water','whole_gas'];limit=1e-12
  assert 0<=value<=limit,(key,value,limit)
def canonical72():
 receipt=json.loads(git('show',BASE+':integration/nomacro-science72/CANONICAL_ADMISSION_RECEIPT.json'))
 code=RetainedArchive(receipt['code_admission_custody'])
 assert code.pin['data']=='f01b33b2c1d1e334e2d0b4027a0236a41a535061'
 mp=dict(data='2b81ee05495c7a0a922cf1f159ef7855c43a5e12',path='integration/nomacro-science72/AUDIT/SCIENCE72_METADATA_SCOPE_V1.zip',sha256='92899c7d184dac9bee46d916bc7821be788295a2a903057424c063118bd6b38c')
 meta=RetainedArchive(mp);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca==receipt['actual_code_admission'] and ca['M']==ma['P']=='bf7d89368851c25450c423138c922de57dbbbe82' and ma['M']==BASE
 assert ca['genuine_S_observed_from_GitHub_pull_merge_ref'] and ma['genuine_S_observed_from_GitHub_pull_merge_ref']
 assert ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert ca['premerge_guard_observed_zero_exit_before_separate_merge_call'] and meta.manifest['hard_guard_observed_exit0_tool_chunk'] and meta.manifest['separate_later_merge_performed']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw=code.read(label+'_RAW_COMMIT.bin')
  assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==ca[label]
  assert raw.splitlines()[0]==('tree '+ca['actual_tree']).encode()
  r=load(code,label+'.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw=meta.read('METADATA_'+label+'_RAW_COMMIT.bin')
  assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==ma[label]
  assert raw.splitlines()[0]==('tree '+ma['actual_tree']).encode()
  s=load(meta,'METADATA_'+label+'_SCOPE72_V1.json');assert s.pop('actual_metadata_head')==ma[label];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 before,after=tree(ca['M']),tree(ma['M'])
 assert {p for p in set(before)|set(after) if before.get(p)!=after.get(p)}==set(ma['changed_metadata_paths'])
 r=reports[0]
 assert r['bounded_selected_warm_energy_qualified'] and r['bounded_selected_own_rollback_qualified']
 assert not r['whole_SWAP_energy_qualified'] and r['historical_scientific_equivalence']=='NOT_QUALIFIED'
 assert r['original71_failed_Windows_O2_job_still_failure'] and r['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
 assert r['three_original_sanitizer_compiler_censors_still_censored'] and not r['runtime_robustness_qualified']
 assert r['native72_Ubuntu_O2_pressure_head_one_ulp_difference_preserved'] and not r['native72_whole_frame_cross_optimization_bitwise_qualified']
 return dict(status='ACTUAL72_CODE_AND_METADATA_C_GENUINE_S_M_AUTHORITY_READ_AS_DATA',code_M=ca['M'],metadata_M=ma['M'],
  original_code_actual_tree=ca['actual_tree'],original_metadata_actual_tree=ma['actual_tree'],
  original_selected_PR_gates=11,original_selected_canonical_gates=4,actual_reports_and_raw_commits_read=True,
  original_Windows71_SIGSEGV='UNRESOLVED_NOT_REPRODUCED',three_original_sanitizer_censors_still_censored=True,
  old_closed_owners_executed=False,old_owner_HEAD_projected=False,whole_SWAP_energy_qualified=False)
def selected73():
 material,local,preservation,native=[archive(k) for k in ['material','local','preservation','native']]
 small=load(material,'audit/MATERIAL_INDEPENDENT_READ73_COMMITTED_V1.json')
 assert small['local_O0_O2_entire_stdout_exact'] and not small['whole_SWAP_energy_qualified']
 current=git('show','HEAD:src/process/mod_material_transport73.f90')
 prior=material.read('actual-source/src/process/mod_material_transport73.f90')
 for name in ['create_material_transport73','inspect_material_transport73','query_material_transport73']:
  pattern=rb'(?ms)^ subroutine '+name.encode()+rb'\(.*?^ end subroutine\n'
  assert re.search(pattern,current)[0]==re.search(pattern,prior)[0]
 models=None
 for opt in ['O0','O2']:
  r=load(local,'audit/JOINT_MATERIAL_'+opt+'_INDEPENDENT_READ73_V1.json');budgets(r)
  assert r['positive_intervals']==6 and r['local_cell_balances']==204
  prefix='joint-'+opt+'/'
  b=load(local,prefix+'BUILD.json')
  assert b['status']=='ACTUAL_MATERIAL73_JOINT_HOT_COLD_EXECUTED_INDEPENDENT_READ_PENDING'
  assert b['actual_compiles']==b['actual_links']==0 and b['actual_model_processes']==6
  assert len(b['events'])==6 and all(e['returncode']==0 for e in b['events'])
  if models is None:models=b['model_source_sha256']
  else:assert models==b['model_source_sha256']
  assert {p:H(v) for p,v in blobs('HEAD',models).items()}==models
  first=RetainedArchive(b['first_censor_custody']);fp='first-'+opt+'-build/'
  fb=load(first,fp+'BUILD.json');assert fb['status']=='FAILED_OR_CENSORED_model_original_hot'
  assert fb['events'][-1]['returncode'] is None and fb['events'][-1]['censored_timeout_seconds']==45
  assert fp+'original/hot/accepted.bin' not in first.manifest['files']
  assert H(first.read(fp+'original_profile73.exe'))==b['executable_sha256']==H(local.read(prefix+'original_profile73.exe'))
  for variant in ['original','hotter','colder']:
   hot=prefix+variant+'/hot/';cold=prefix+variant+'/cold/'
   before=local.read(hot+'before.bin');accepted=local.read(hot+'accepted.bin');assert len(before)==len(accepted)==5360
   assert before==local.read(cold+'before.bin')
   assert accepted==local.read(cold+'accepted.bin')==local.read(cold+'terminal-cold.bin')
   if variant=='original':
    for k in range(1,4):assert local.read(hot+f'negative-{k}-after.bin')==before
    for k in range(1,9):assert local.read(hot+f'foreign-material-{k}-after.bin')==before
    assert local.read(hot+'late-refusal-after.bin')==before
 cross=load(local,'audit/JOINT_MATERIAL_LOCAL_O0_O2_NATIVE_READ73_V1.json');assert cross['frames']==30 and cross['no_normalization']
 z=load(preservation,'audit/ZERO_PRESERVATION_INDEPENDENT_READ73_V1.json')
 j=load(preservation,'audit/JOINT_PRESERVATION_INDEPENDENT_READ73_V1.json')
 rb=load(preservation,'audit/ROBIN_PRESERVATION_INDEPENDENT_READ73_V1.json')
 assert z['retained_full_native_pair_count']==556 and z['O0_O2_full_native_pair_count']==278
 assert j['original_full_native_frame_comparisons']==48 and j['O0_O2_full_native_frame_pairs']==24
 assert rb['O0_O2_full_native_byte_equality'] and not rb['old_closed_owners_executed']
 for opt in ['O0','O2']:
  for route in ['zero','joint','robin']:
   b=load(preservation,'preservation-'+opt+'/'+route+'/BUILD.json')
   assert b['actual_compiles']==b['actual_links']==1 and all(e['returncode']==0 for e in b['events'])
   assert len(b['reused_objects'])==43
   assert {p:H(v) for p,v in blobs('HEAD',b['model_source_sha256']).items()}==b['model_source_sha256']
 api=load(native,'audit/NATIVE_API_CONTROL73_V1.json');run=load(native,'audit/ORIGINAL_RUN73.json')
 art=load(native,'audit/ORIGINAL_ARTIFACTS73.json')['artifacts'];jobs=load(native,'audit/ORIGINAL_JOBS73.json')['jobs']
 actor='2c426c2b282a6750aee53b773cc06614ec5c5d47'
 assert api['id']==run['id']==48879260280 and api['head']==run['head_sha']==actor and run['conclusion']=='success'
 assert len(art)==len(jobs)==4 and all(j['conclusion']=='success' for j in jobs)
 for a in art:
  raw=native.read('original-http/'+str(a['id'])+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest']
  inner=zipfile.ZipFile(io.BytesIO(raw));assert inner.testzip() is None
  b=json.loads(inner.read('BUILD.json'));assert b['actual_source']==actor and b['model_source_sha256']==models
  assert b['actual_compiles']==8 and b['reused_exact_objects']==36 and all(e['returncode']==0 for e in b['events'])
  fresh=load(native,'audit/FRESH_NATIVE73_'+str(a['id'])+'.json');budgets(fresh)
  assert fresh==json.loads(inner.read('PRODUCER_INDEPENDENT_READ73.json'))
  assert fresh['positive_intervals']==2 and fresh['local_cell_balances']==68
  before=inner.read('original/hot/before.bin');accepted=inner.read('original/hot/accepted.bin')
  assert len(before)==len(accepted)==5360 and before==inner.read('original/cold/before.bin')
  assert accepted==inner.read('original/cold/accepted.bin')==inner.read('original/cold/terminal-cold.bin')
  for k in range(1,4):assert inner.read(f'original/hot/negative-{k}-after.bin')==before
  for k in range(1,9):assert inner.read(f'original/hot/foreign-material-{k}-after.bin')==before
  assert inner.read('original/hot/late-refusal-after.bin')==before
 nc=load(native,'audit/NATIVE_COMPLETE_FRAME_COMPARISON73_V1.json');assert not nc['all_comparisons_complete_word_equal'] and nc['no_normalization']
 assert [r['equal_frames'] for r in nc['comparisons']]==[15,18,18,15]
 for comparison in nc['comparisons']:
  for row in comparison['rows']:
   if row['equal']:continue
   assert len(row['different_words'])==1
   word=row['different_words'][0];assert word['word_zero_index']==251 and word['absolute_difference']==2.7755575615628914e-17
   assert {word['left_hex'],word['right_hex']}=={'bfc9b0e9a56493ae','bfc9b0e9a56493af'}
 water=load(native,'audit/NATIVE_UNCHANGED_REFERENCE_WATER73_V1.json')
 assert len(water['rows'])==4 and all(r['fresh_result_equals_original_CI_independent_result'] and all(s['exact'] for s in r['rows']) for r in water['rows'])
 return dict(status='ACTUAL73_LOCAL_NATIVE_MATERIAL_ENERGY_OWN_ROLLBACK_AND_AFFECTED_PRESERVATION_RETAINED',
  data={k:a.pin['data'] for k,a in zip(EXPECTED,[material,local,preservation,native])},actual_native_source=actor,actual_native_run=run['id'],native_terminal_successes=4,
  local_accepted_intervals=12,local_cell_balances=408,native_accepted_intervals=8,native_cell_balances=272,
  local_O0_O2_complete_native_pairs=30,native_per_actor_retry_pristine_cold_exact=True,
  actual_immutable_material_native_forgeries_refused=48,old_zero_full_native_comparisons=556,old_joint_full_native_comparisons=48,
  old_original34_Robin_full_bytes_preserved=True,two_first45_second_process_censors_remain_censored=True,
  original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word=True,native_whole_cross_opt_bitwise_qualified=False,
  all_unchanged_energy_and_mass_limits_pass=True,whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False)
