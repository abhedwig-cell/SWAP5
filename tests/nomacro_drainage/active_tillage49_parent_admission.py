"""Read genuine48 admission and inherited raw identity without executing frozen48."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,re,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PARENT='2bac2eb673ce830d43f5fe51b58d28ad52b0274e';ADMISSION='456823a8f8fa88f555d61ff2bd655301f4d70a5e';H=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def parent_admission(current):
 proof=GitArchiveSource(R,ADMISSION);raw=(proof/'TILLAGE48_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(raw)
 assert q['canonical_admission'] and q['actual_PR']==1841 and q['actual_merge']==PARENT
 C,S=q['qualified_candidate'],q['synthetic_merge'];assert (C,S)==('ff73aab35aaba5b43a6caad8d627e259248af1c9','24dfe94ff4e02f19b5740488b32c34a388583800')
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C] and q['previous_canonical']=='a49169998b7460cfd72d248b5a450129bad7178f'
 assert all(git('rev-parse',ref+'^{tree}').decode().strip()==q['whole_tree'] for ref in (PARENT,C,S))
 assert (q['successful_PR_workflows'],q['successful_PR_checks'],q['skipped_PR_checks'])==(17,32,17)
 assert (q['successful_canonical_push_workflows'],q['successful_canonical_push_jobs'],q['skipped_canonical_push_jobs'])==(6,7,16)
 assert (q['actual_host_contexts'],q['actual_primary_days'],q['actual_cold_windows'],q['current_reader_contexts'],q['actual_compiled_native_refusals'],q['actual_public_interface_endpoints'],q['actual_early_whole_public_refusals'])==(420,14700,3420,84,1044,336,252)
 assert q['original_source_BUILD_or_reader_identities_rebound'] is False and q['original_failure_or_censor_roles_reclassified'] is False and q['authentic_historical_field_case'] is False
 assert q['functional_completeness']=='PARTIAL_DENOMINATOR_UNKNOWN' and q['scientific_equivalence']=='NOT_QUALIFIED' and q['fixed_RC3_changed'] is False
 for name in ('TILLAGE48_MERGE_RECEIPT_V1.json','TILLAGE48_ADMISSION_RAW_V1.json','TILLAGE48_ADMISSION_RAW_V1.zip'):
  assert (current/name).read_bytes()==(proof/name).read_bytes(),'Changed inherited actual48 admission bytes: '+name
 assert len(q['qualified_raw_records'])==57
 parts=0;compressed=0
 for stem,item in q['qualified_raw_records'].items():
  payload=git('show',PARENT+':integration/f-ci/nomacro-complete01/'+stem+'.json');record=json.loads(payload)
  assert H(payload)==item['manifest_sha256'] and record['sha256']==item['sha256'] and record['bytes']==item['bytes']
  assert (current/(stem+'.json')).read_bytes()==payload
  whole=hashlib.sha256();size=0
  for part in record['parts']:
   data=(current/part['file']).read_bytes();assert H(data)==part['sha256'] and len(data)==part['bytes'];whole.update(data);size+=len(data);parts+=1
  assert size==record['bytes'] and whole.hexdigest()==record['sha256'];compressed+=size
 inherited=None;log_count=0;direct=0
 with ExitStack() as stack:
  admitted=Archive(proof,'TILLAGE48_ADMISSION_RAW_V1',stack);source=Archive(proof,'TILLAGE48_CURRENT_SOURCE_ADMISSION_CONTROLS_RAW_V2',stack);ci=Archive(proof,'TILLAGE48_PREMERGE_CI_CUSTODY_RAW_V1',stack)
  assert admitted.record['sha256']==q['admission_archive']['sha256']=='90f3b8a0d8a4c6a2a253528065eed181b2a2f8455142917c2c520b29e74c16b0'
  assert source.record['sha256']==q['current_source_controls_archive_sha256']=='1fecccfa1bbf2b6d24d98867b95850c61999a36af910a922d4b1f20f965f0acd'
  assert ci.record['sha256']==q['premerge_CI_archive_sha256']=='1e3cf516a1d477cadd0bd126003c6f1f9ee89dcca312936d0f5d47dc27e44c30'
  for store,label,ref in ((source,'CURRENT_SOURCE01',C),(admitted,'ACTUAL_MERGE1',PARENT)):
   for mode in ('PUBLIC','PUBLICATION'):
    stem='TILLAGE48_'+label+'_'+mode+'_V1';value=json.loads(store.get(stem+'.json'));stdout=store.get(stem+'.stdout.txt')
    assert value['returncode']==0 and value['error'] is None and value['before']==value['after'] and value['before']['head']==ref and value['before']['tree']==q['whole_tree'] and value['before']['status']=='' and value['compiler_executions']==value['model_executions']==0 and not store.get(stem+'.stderr.txt')
    item=q['actual_commands'][label+'_'+mode];assert item['record_sha256']==H(store.get(stem+'.json')) and item['stdout_sha256']==H(stdout)
    if mode=='PUBLIC':
     result=json.loads(stdout[stdout.index(b'{'):]);assert result['status']=='BOUNDED_TILLAGE_BOUNDARY48_CURRENT_READERS_AND_TRUE_PARENT_ADMISSION_PASS' and result['actual_current_source']['source_or_HEAD_projected'] is False
     assert (result['actual_host_contexts'],result['actual_primary_days'],result['actual_cold_windows'],result['actual_current_reader_control_contexts'],result['compiled_native_refusals'],result['public_native_endpoints'],result['early_public_refusals'])==(420,14700,3420,84,1044,336,252)
     if ref==PARENT:inherited=result['independent_science_and_original_custody']
    else:assert value['ordinary_python_default_dont_write_bytecode'] is False and value['child_bytecode_environment_variables_absent'] and b'PUBLICATION_REPLAY_SELECTED=false' in stdout
  terminal=json.loads(ci.get('TILLAGE48_PR_FINAL_SUCCESS_INDEPENDENT_HTTP_LOG_CUSTODY_V1.json'));assert terminal['actual_source']==C and terminal['workflow_count']==17 and len(terminal['jobs'])==32 and terminal['skipped_jobs']==17
  for item in terminal['jobs']:
   job,run=item['job_id'],item['run_id'];jraw=ci.get(f'TILLAGE48_PR_FINAL_SUCCESS_JOB_{job}_ORIGINAL_API_V1.json');rraw=ci.get(f'TILLAGE48_PR_FINAL_SUCCESS_RUN_{run}_ORIGINAL_API_V1.json');j,r=json.loads(jraw),json.loads(rraw)
   assert H(jraw)==item['original_job_api_sha256'] and H(rraw)==item['original_run_api_sha256'] and j['head_sha']==r['head_sha']==C and j['run_id']==r['id']==run and j['conclusion']==r['conclusion']=='success'
   data=ci.get(item['original_HTTP_log']);assert H(data)==item['sha256'] and len(data)==item['bytes'] and item['original_HTTP_log_bytes_claimed'] and item['decoded_text_normalized'] is False
   meta=json.loads(ci.get(item['original_transport_metadata']));assert meta['response_status']==200 and meta['job_id']==job and meta['run_id']==run and meta['sha256']==H(data)
   expected=C if item['workflow']=='.github/workflows/f-mig431-low08a-qualification.yml' else S
   assert item['actual_execution_checkout']==expected and expected.encode() in data;direct+=expected==C;log_count+=1
  terminal=json.loads(admitted.get('TILLAGE48_CANONICAL_FINAL_ORIGINAL_HTTP_CUSTODY_V1.json'));assert terminal['actual_source']==PARENT and terminal['workflow_count']==6 and len(terminal['logs'])==7 and terminal['all_workflows_terminal_success'] and terminal['all_jobs_terminal_success_or_skipped']
  for item in terminal['logs']:
   data=admitted.get(item['original_HTTP_log']);assert H(data)==item['sha256'] and len(data)==item['bytes'] and item['actual_execution_checkout']==PARENT and item['original_HTTP_log_bytes_claimed']
   jobs=json.loads(admitted.get('TILLAGE48_CANONICAL_FINAL_JOBS_'+str(item['run_id'])+'_ORIGINAL_API_V1.json'))['jobs'];j=next(j for j in jobs if j['id']==item['job_id']);r=json.loads(admitted.get('TILLAGE48_CANONICAL_FINAL_RUN_'+str(item['run_id'])+'_ORIGINAL_API_V1.json'))
   assert j['head_sha']==r['head_sha']==PARENT and j['conclusion']==r['conclusion']=='success' and j['run_id']==r['id']==item['run_id'];log_count+=1
  controls=json.loads(source.get('TILLAGE48_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V1.json'));assert controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'}
  owner='tests/nomacro_drainage/active_tillage48_verify.py';normalize=lambda b:re.sub(br"(?m)^SEALED='[0-9a-f]{40}'$",b"SEALED='ACTUAL_ANCHOR'",b)
  for item in controls['controls']:
   head,anchor=item['actual_head'],item['actual_anchor'];assert git('show','-s','--format=%P',head).decode().split()==[anchor] and git('show','-s','--format=%P',anchor).decode().split()==[C]
   assert H(git('cat-file','commit',head))==item['actual_HEAD_commit_SHA256'] and normalize(git('show',head+':'+owner))==normalize(git('show',C+':'+owner))
   assert set(git('diff','--name-only',C,head).decode().splitlines())=={item['path'],owner}
   for ref,key in ((C,'actual_original_indexed_sha256'),(head,'actual_mutant_indexed_sha256')):assert H(git('show',ref+':'+item['path']))==item[key]
  negative=json.loads(source.get('TILLAGE48_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V1.json'));assert negative['before']==negative['after'] and negative['returncode']==0 and b'PUBLICATION_REPLAY_SELECTED=true' in source.get('TILLAGE48_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V1.stdout.txt')
  for store in (admitted,source,ci):
   for name in store.names:store.get(name)
 assert inherited and log_count==39 and direct==1
 return dict(status='GENUINE_BOUNDARY48_CANONICAL_ADMISSION_57_RAW_IDENTITIES_39_ORIGINAL_HTTP_JOB_LOGS_AND_FOUR_REAL_COMMITTED_CONTROLS_INHERITED_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_receipt_sha256=H(raw),inherited_parent_science=inherited,actual_terminal_successful_jobs=log_count,actual_original_HTTP_logs=39,direct_candidate_PR_jobs=direct,compressed_scientific_archives_verified=57,actual_compressed_parts_verified=parts,actual_compressed_bytes_verified=compressed,prior_scientific_observations_recomputed=False,inherited_original_source_BUILD_and_native_identity_preserved=True,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)
