"""Read genuine53 admission on54; never execute the frozen53 source owner."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,re,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from tillage_weather53_parent_admission import parent_admission as custody52
R=Path(__file__).resolve().parents[2]
PARENT='58b274617dfe98d53be86a6dfa539da6c3275f85'
ADMISSION='60ad1eb7458f60e0975a840336ebd91a984b0db0'
PREFIX='integration/f-ci/nomacro-complete01/'
H=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)


def parent_admission(current):
 proof=GitArchiveSource(R,ADMISSION);raw=(proof/'TILLAGE53_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(raw)
 assert q['canonical_admission'] and q['actual_PR']==1846 and q['actual_merge']==PARENT
 assert git('show',current+':'+PREFIX+'TILLAGE53_MERGE_RECEIPT_V1.json')==raw
 C,S=q['qualified_candidate'],q['synthetic_merge'];assert (C,S)==('f56e210cd32220dcc39b3f17e472e34e06eef0ea','f153a1152497490adf3dc04a08c47e645c746d94')
 assert q['previous_canonical']=='322cc1716fb2b17c1814bede659124979accc9eb'
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C]
 assert all(git('rev-parse',v+'^{tree}').decode().strip()==q['whole_tree'] for v in [C,S,PARENT])
 assert (q['successful_PR_workflows'],q['successful_PR_checks'],q['skipped_PR_checks'])==(15,30,17)
 assert (q['successful_canonical_push_workflows'],q['successful_canonical_push_jobs'],q['skipped_canonical_push_jobs'])==(4,5,16)
 assert q['classification']=='EXCLUDED_BY_USER_SCOPE_NOT_A_REMAINING_MIGRATION_GAP' and q['excluded_combination_model_periods_selected']==0
 assert len(q['qualified_raw_records'])==12
 indexed=logs=direct=0
 for stem,item in q['qualified_raw_records'].items():
  path=PREFIX+stem+'.json';manifest=git('show',PARENT+':'+path);record=json.loads(manifest)
  assert H(manifest)==item['manifest_sha256'] and (record['sha256'],record['bytes'])==(item['sha256'],item['bytes'])
  for path in [path]+[PREFIX+p['file'] for p in record['parts']]:
   assert git('ls-tree',PARENT,'--',path)==git('ls-tree',current,'--',path);indexed+=1
 with ExitStack() as stack:
  admitted=Archive(proof,'TILLAGE53_ADMISSION_RAW_V1',stack);source=Archive(proof,'TILLAGE53_CURRENT_SOURCE_ADMISSION_CONTROLS_RAW_V1',stack);ci=Archive(proof,'TILLAGE53_PR1_PREMERGE_CI_CUSTODY_RAW_V1',stack)
  assert admitted.record['sha256']=='8bbd959da09c4c01d72dc44bbeafdb155e05d956effeeb1d1d12eacc5a89bb01'
  assert source.record['sha256']==q['current_source_controls_archive_sha256']=='1bd633f86ee2bc9daf96622e4822f459c5393031d3a895b67fd0a886624d57c0'
  assert ci.record['sha256']==q['premerge_CI_archive_sha256']=='65808e407650a2990c34496cb5afa39a8997bd6546402d3fb10ae6a1f1c0677a'
  for label,ref,store in [('CURRENT_SOURCE01',C,source),('ACTUAL_MERGE1',PARENT,admitted)]:
   for mode in ['PUBLIC','PUBLICATION']:
    binding=q['actual_commands'][label+'_'+mode];name=binding['record'];raw=store.get(name);value=json.loads(raw);stdout=store.get(name[:-5]+'.stdout.txt')
    assert H(raw)==binding['record_sha256'] and H(stdout)==binding['stdout_sha256']
    assert value['returncode']==0 and value['before']==value['after'] and value['before']['head']==ref and not value['before']['status'] and value['before']['tree']==q['whole_tree']
    if mode=='PUBLIC':
     result=json.loads(stdout[stdout.index(b'{'):]);assert result['status']=='BOUNDED_HOURLY_TILLAGE53_CURRENT_SOURCE_FOUR_PLATFORM_ARCHIVES_AND_TRUE52_ADMISSION_PASS'
     assert result['actual_current_source']['actual_head']==ref and result['actual_current_source']['source_or_HEAD_projected'] is False
     assert (result['actual_primary_days'],result['actual_cold_windows'],result['compiled_native_refusals'],result['compiled_genuine_controls'],result['public_native_endpoints'],result['early_public_refusals'])==(420,96,552,48,48,264)
     assert result['excluded_tillage9_model_periods']==0 and result['old_SOURCE_BUILD_or_reader_identities_rebound'] is False
    else:assert value['ordinary_python_default_dont_write_bytecode'] is False and value['child_bytecode_environment_variables_absent'] and b'PUBLICATION_REPLAY_SELECTED=false' in stdout
  terminal=json.loads(ci.get('TILLAGE53_PR1_FINAL_SUCCESS_INDEPENDENT_HTTP_LOG_CUSTODY_V1.json'))
  assert terminal['actual_source']==C and terminal['actual_synthetic']==S and (terminal['workflow_count'],len(terminal['jobs']),terminal['skipped_jobs'],terminal['direct_candidate_checkout_jobs'])==(15,30,17,1)
  for item in terminal['jobs']:
   job,run=item['job_id'],item['run_id'];jraw=ci.get(f'TILLAGE53_PR1_FINAL_SUCCESS_JOB_{job}_ORIGINAL_API_V1.json');rraw=ci.get(f'TILLAGE53_PR1_FINAL_SUCCESS_RUN_{run}_ORIGINAL_API_V1.json');j,r=json.loads(jraw),json.loads(rraw)
   assert H(jraw)==item['original_job_api_sha256'] and H(rraw)==item['original_run_api_sha256'] and j['head_sha']==r['head_sha']==C and j['run_id']==r['id']==run and j['conclusion']==r['conclusion']=='success'
   data=ci.get(item['original_HTTP_log']);expected=C if item['workflow']=='.github/workflows/f-mig431-low08a-qualification.yml' else S
   assert H(data)==item['sha256'] and len(data)==item['bytes'] and item['original_HTTP_log_bytes_claimed'] and item['decoded_text_normalized'] is False and item['actual_execution_checkout']==expected and expected.encode() in data
   logs+=1;direct+=expected==C
  terminal=json.loads(admitted.get('TILLAGE53_CANONICAL_FINAL_ORIGINAL_HTTP_CUSTODY_V1.json'))
  assert terminal['actual_source']==PARENT and terminal['workflow_count']==4 and len(terminal['logs'])==5 and terminal['all_workflows_terminal_success'] and terminal['all_jobs_terminal_success_or_skipped']
  assert sum(v['conclusion']=='skipped' for v in terminal['jobs'])==16
  for item in terminal['logs']:
   data=admitted.get(item['original_HTTP_log']);run=item['run_id'];jobs=json.loads(admitted.get(f'TILLAGE53_CANONICAL_FINAL_JOBS_{run}_ORIGINAL_API_V1.json'))['jobs'];j=next(v for v in jobs if v['id']==item['job_id']);r=json.loads(admitted.get(f'TILLAGE53_CANONICAL_FINAL_RUN_{run}_ORIGINAL_API_V1.json'))
   assert H(data)==item['sha256'] and len(data)==item['bytes'] and item['actual_execution_checkout']==PARENT and item['original_HTTP_log_bytes_claimed'] and item['decoded_text_normalized'] is False and PARENT.encode() in data
   assert j['head_sha']==r['head_sha']==PARENT and j['conclusion']==r['conclusion']=='success' and j['run_id']==r['id']==run;logs+=1
  controls=json.loads(source.get('TILLAGE53_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V1.json'));assert controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'}
  owner='tests/nomacro_drainage/tillage_weather53_verify.py';normalize=lambda raw:re.sub(br"(?m)^SEALED='[0-9a-f]{40}'$",b"SEALED='ACTUAL_ANCHOR'",raw)
  for item in controls['controls']:
   head,anchor=item['actual_head'],item['actual_anchor'];assert git('show','-s','--format=%P',head).decode().split()==[anchor] and git('show','-s','--format=%P',anchor).decode().split()==[C]
   assert H(git('cat-file','commit',head))==item['actual_HEAD_commit_SHA256'] and item['actual_public_refusal_at_expected_check'] and normalize(git('show',head+':'+owner))==normalize(git('show',C+':'+owner))
   assert set(git('diff','--name-only',C,head).decode().splitlines())=={item['path'],owner}
   for ref,key in [(C,'actual_original_indexed_sha256'),(head,'actual_mutant_indexed_sha256')]:assert H(git('show',ref+':'+item['path']))==item[key]
  negative=json.loads(source.get('TILLAGE53_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V1.json'));assert negative['before']==negative['after'] and negative['returncode']==0 and b'PUBLICATION_REPLAY_SELECTED=true' in source.get('TILLAGE53_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V1.stdout.txt')
  for ref,api,store in [(S,'TILLAGE53_PR1_SYNTHETIC_GIT_COMMIT_ORIGINAL_API_V1.json',ci),(PARENT,'TILLAGE53_ACTUAL_MERGE_GIT_COMMIT_ORIGINAL_API_V1.json',admitted)]:
   value=json.loads(store.get(api));raw=store.get('TILLAGE49_GENUINE_GIT_OBJECT_'+ref+'.bin');assert value['sha']==ref and value['tree']['sha']==q['whole_tree'] and value['verification']['verified'] is True
   assert git('cat-file','commit',ref)==raw and hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==ref
  for store in [admitted,source,ci]:
   for name in store.names:store.get(name)
 assert logs==35 and direct==1
 previous=custody52(current)
 return dict(status='GENUINE53_CANONICAL_HOURLY_TILLAGE_35_ORIGINAL_HTTP_LOGS_FOUR_COMMITTED_CONTROLS_AND_PRIOR52_CUSTODY_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_receipt_sha256=H((proof/'TILLAGE53_MERGE_RECEIPT_V1.json').read_bytes()),actual_original_HTTP_logs=logs,direct_candidate_PR_jobs=direct,unchanged_indexed_hourly53_raw_entries=indexed,inherited52_custody=previous,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)
