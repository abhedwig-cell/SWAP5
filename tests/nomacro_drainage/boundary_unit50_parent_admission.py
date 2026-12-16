"""Genuine49 admission and unchanged raw identity; never run its frozen owner on50."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,re,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PARENT='a9bd0da1098b3c5641934bd768ae6ebbca499db9';ADMISSION='94b76b2569577a7cb205f1c46b2b74dc741e094d'
H=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def parent_admission(current):
 proof=GitArchiveSource(R,ADMISSION);receipt=(proof/'TILLAGE49_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(receipt)
 assert q['canonical_admission'] and q['actual_PR']==1842 and q['actual_merge']==PARENT
 assert git('show',current+':integration/f-ci/nomacro-complete01/TILLAGE49_MERGE_RECEIPT_V1.json')==receipt
 C,S=q['qualified_candidate'],q['synthetic_merge'];assert (C,S)==('86bdc2779f7a0f11c97129043057be5f72f8ee83','9a840e6d3de265630e64a27e014d311f715b0d4e')
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C]
 assert q['previous_canonical']=='2bac2eb673ce830d43f5fe51b58d28ad52b0274e'
 assert all(git('rev-parse',ref+'^{tree}').decode().strip()==q['whole_tree'] for ref in [C,S,PARENT])
 assert (q['successful_PR_workflows'],q['successful_PR_checks'],q['skipped_PR_checks'])==(14,28,17)
 assert (q['successful_canonical_push_workflows'],q['successful_canonical_push_jobs'],q['skipped_canonical_push_jobs'])==(4,5,16)
 assert (q['actual_host_contexts'],q['actual_primary_days'],q['actual_cold_windows'],q['actual_compiled_native_refusals'],q['actual_public_interface_endpoints'],q['actual_early_whole_public_refusals'])==(32,96,32,432,128,96)
 indexed_parts=0
 for stem,item in q['qualified_raw_records'].items():
  path='integration/f-ci/nomacro-complete01/'+stem+'.json';raw=git('show',PARENT+':'+path);record=json.loads(raw)
  assert H(raw)==item['manifest_sha256'] and record['sha256']==item['sha256'] and record['bytes']==item['bytes']
  for path in [path]+['integration/f-ci/nomacro-complete01/'+p['file'] for p in record['parts']]:
   assert git('ls-tree',PARENT,'--',path)==git('ls-tree',current,'--',path);indexed_parts+=1
 assert len(q['qualified_raw_records'])==17
 logs=direct=0;inherited=None
 with ExitStack() as stack:
  admitted=Archive(proof,'TILLAGE49_ADMISSION_RAW_V1',stack);source=Archive(proof,'TILLAGE49_CURRENT_SOURCE_ADMISSION_CONTROLS_RAW_V2',stack);ci=Archive(proof,'TILLAGE49_PREMERGE_CI_CUSTODY_RAW_V1',stack)
  assert admitted.record['sha256']=='b6fd2b36d5eab97e77cbeb870a4cafcea8d417a3704e82652e7e18a42e46b452'
  assert source.record['sha256']==q['current_source_controls_archive_sha256']=='c139ba425554b78de4a1158f9f27ae5c788940b82a58f5d6522423c1389f56ea'
  assert ci.record['sha256']==q['premerge_CI_archive_sha256']=='6e53ac0c900b75bc573e69828be3072d43f0610edfa6c43299b1d71a0c7f02f1'
  for label,ref,store in [('CURRENT_SOURCE03',C,source),('ACTUAL_MERGE1',PARENT,admitted)]:
   for mode in ['PUBLIC','PUBLICATION']:
    binding=q['actual_commands'][label+'_'+mode];name=binding['record'];raw=store.get(name);value=json.loads(raw);stdout=store.get(name[:-5]+'.stdout.txt')
    assert H(raw)==binding['record_sha256'] and H(stdout)==binding['stdout_sha256']
    assert value['returncode']==0 and value['before']==value['after'] and value['before']['head']==ref and not value['before']['status'] and value['before']['tree']==q['whole_tree']
    if mode=='PUBLIC':
     result=json.loads(stdout[stdout.index(b'{'):]);assert result['status']=='BOUNDED_ORIGINAL_TILLAGE_DEPTH49_CURRENT_READERS_AND_TRUE_PARENT_ADMISSION_PASS'
     assert result['actual_current_source']['source_or_HEAD_projected'] is False
     if ref==PARENT:inherited=result
    else:assert value['ordinary_python_default_dont_write_bytecode'] is False and value['child_bytecode_environment_variables_absent'] and b'PUBLICATION_REPLAY_SELECTED=false' in stdout
  terminal=json.loads(ci.get('TILLAGE49_PR2_FINAL_SUCCESS_INDEPENDENT_HTTP_LOG_CUSTODY_V1.json'));assert terminal['actual_source']==C and terminal['workflow_count']==14 and len(terminal['jobs'])==28 and terminal['skipped_jobs']==17
  for item in terminal['jobs']:
   job,run=item['job_id'],item['run_id'];jraw=ci.get(f'TILLAGE49_PR2_FINAL_SUCCESS_JOB_{job}_ORIGINAL_API_V1.json');rraw=ci.get(f'TILLAGE49_PR2_FINAL_SUCCESS_RUN_{run}_ORIGINAL_API_V1.json');j,r=json.loads(jraw),json.loads(rraw)
   assert H(jraw)==item['original_job_api_sha256'] and H(rraw)==item['original_run_api_sha256'] and j['head_sha']==r['head_sha']==C and j['run_id']==r['id']==run and j['conclusion']==r['conclusion']=='success'
   data=ci.get(item['original_HTTP_log']);assert H(data)==item['sha256'] and len(data)==item['bytes'] and item['original_HTTP_log_bytes_claimed'] and item['decoded_text_normalized'] is False
   expected=C if item['workflow']=='.github/workflows/f-mig431-low08a-qualification.yml' else S
   assert item['actual_execution_checkout']==expected and expected.encode() in data;direct+=expected==C;logs+=1
  terminal=json.loads(admitted.get('TILLAGE49_CANONICAL_FINAL_ORIGINAL_HTTP_CUSTODY_V1.json'));assert terminal['actual_source']==PARENT and terminal['workflow_count']==4 and len(terminal['logs'])==5 and terminal['all_workflows_terminal_success'] and terminal['all_jobs_terminal_success_or_skipped']
  for item in terminal['logs']:
   data=admitted.get(item['original_HTTP_log']);assert H(data)==item['sha256'] and len(data)==item['bytes'] and item['actual_execution_checkout']==PARENT and item['original_HTTP_log_bytes_claimed'] and PARENT.encode() in data
   jobs=json.loads(admitted.get('TILLAGE49_CANONICAL_FINAL_JOBS_'+str(item['run_id'])+'_ORIGINAL_API_V1.json'))['jobs'];j=next(v for v in jobs if v['id']==item['job_id']);r=json.loads(admitted.get('TILLAGE49_CANONICAL_FINAL_RUN_'+str(item['run_id'])+'_ORIGINAL_API_V1.json'))
   assert j['head_sha']==r['head_sha']==PARENT and j['conclusion']==r['conclusion']=='success' and j['run_id']==r['id']==item['run_id'];logs+=1
  controls=json.loads(source.get('TILLAGE49_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V2.json'));assert controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'}
  owner='tests/nomacro_drainage/active_tillage49_verify.py';normalize=lambda raw:re.sub(br"(?m)^SEALED='[0-9a-f]{40}'$",b"SEALED='ACTUAL_ANCHOR'",raw)
  for item in controls['controls']:
   head,anchor=item['actual_head'],item['actual_anchor'];assert git('show','-s','--format=%P',head).decode().split()==[anchor] and git('show','-s','--format=%P',anchor).decode().split()==[C]
   assert H(git('cat-file','commit',head))==item['actual_HEAD_commit_SHA256'] and normalize(git('show',head+':'+owner))==normalize(git('show',C+':'+owner))
   assert set(git('diff','--name-only',C,head).decode().splitlines())=={item['path'],owner}
   for ref,key in [(C,'actual_original_indexed_sha256'),(head,'actual_mutant_indexed_sha256')]:assert H(git('show',ref+':'+item['path']))==item[key]
  negative=json.loads(source.get('TILLAGE49_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V2.json'));assert negative['before']==negative['after'] and negative['returncode']==0 and b'PUBLICATION_REPLAY_SELECTED=true' in source.get('TILLAGE49_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V2.stdout.txt')
  for store in [admitted,source,ci]:
   for name in store.names:store.get(name)
 assert inherited and logs==33 and direct==1
 return dict(status='GENUINE49_CANONICAL_ADMISSION_SEVENTEEN_UNCHANGED_RAW_IDENTITIES_33_ORIGINAL_HTTP_LOGS_AND_FOUR_COMMITTED_CONTROLS_INHERITED_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_receipt_sha256=H(receipt),inherited_parent_science=inherited,actual_original_HTTP_logs=logs,direct_candidate_PR_jobs=direct,unchanged_indexed_raw_members_and_manifests=indexed_parts,prior_scientific_observations_recomputed=False,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)
