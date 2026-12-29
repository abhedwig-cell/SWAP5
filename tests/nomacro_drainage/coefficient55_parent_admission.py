"""Genuine immutable54 admission read on55; no frozen owner execution."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PARENT='1fe792db48772b4598e13a98a4fd9d12f5446a96'
ADMISSION='ed9647872e1efa2f67ada072e4f47c8bc880c004'
PREFIX='integration/f-ci/nomacro-complete01/'
H=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)

def tree(ref):
 return {name.decode():header.decode().split()[2] for entry in git('ls-tree','-r','-z',ref,'--',PREFIX).split(b'\0') if entry for header,name in [entry.split(b'\t',1)]}

def parent_admission(current):
 before=git('rev-parse','HEAD');proof=GitArchiveSource(R,ADMISSION);raw=(proof/'TILLAGE54_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(raw)
 assert H(raw)=='45e0084d353dc5c776ae816e4cd382d4731488ee147f44a79c5f20b2fdbd20dc' and git('show',current+':'+PREFIX+'TILLAGE54_MERGE_RECEIPT_V1.json')==raw
 assert q['canonical_admission'] and q['actual_PR']==1847 and q['actual_merge']==PARENT
 C,S,S1=q['qualified_candidate'],q['synthetic_merge'],q['additional_original_event_synthetic_merge'];assert (C,S,S1)==('384b2bf7d163a40ec521401046a897450bf23c1c','c0fb470663f037685c234b005e096f84d36facc9','aec865993e910ba09395b169d167c5e149aaa003')
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C]
 assert all(git('rev-parse',ref+'^{tree}').decode().strip()==q['whole_tree'] for ref in [C,PARENT])
 prior,now=tree(PARENT),tree(current)
 for name,oid in prior.items():
  if name not in [PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json']:assert now.get(name)==oid,'Changed admitted historical raw/custody: '+name
 assert len(q['qualified_raw_records'])==23
 for stem,item in q['qualified_raw_records'].items():
  manifest=git('show',PARENT+':'+PREFIX+stem+'.json');record=json.loads(manifest)
  assert H(manifest)==item['manifest_sha256'] and (record['sha256'],record['bytes'])==(item['sha256'],item['bytes'])
 with ExitStack() as stack:
  admitted=Archive(proof,'TILLAGE54_ADMISSION_RAW_V1',stack);source=Archive(proof,'TILLAGE54_CURRENT_SOURCE_ADMISSION_CONTROLS_RAW_V1',stack);ci=Archive(proof,'TILLAGE54_PR1_PREMERGE_CI_CUSTODY_RAW_V1',stack)
  assert admitted.record['sha256']=='7c258feda6acbeeb332a6376ea24fa14f206c065dea876745c22b7d46a8c4136'
  assert source.record['sha256']==q['current_source_controls_archive_sha256']=='9467e487a492def4690748ded906a07087d24f730f32fabfc0cf5360eace38a7'
  assert ci.record['sha256']==q['premerge_CI_archive_sha256']=='cafd2e0e6cf0f226ab6d108639f22fc229acffa0ce3f97fdeae5dfe110e72c0c'
  for store in [admitted,source,ci]:
   for name in store.names:store.get(name)
  for label,ref,store in [('CURRENT_SOURCE02',C,source),('ACTUAL_MERGE1',PARENT,admitted)]:
   for mode in ['PUBLIC','PUBLICATION']:
    binding=q['actual_commands'][label+'_'+mode];name=binding['record'];raw=store.get(name);value=json.loads(raw);out=store.get(name[:-5]+'.stdout.txt')
    assert H(raw)==binding['record_sha256'] and H(out)==binding['stdout_sha256']
    assert value['returncode']==0 and value.get('error') is None and value['before']==value['after'] and value['before']['head']==ref and value['before']['tree']==q['whole_tree'] and not value['before']['status']
    if mode=='PUBLIC':
     result=json.loads(out[out.index(b'{'):]);assert result['status']=='BOUNDED_WEATHER_BOUNDARY_TILLAGE54_CURRENT_SOURCE_DUAL_HOST_ARCHIVED_SCIENCE_AND_TRUE53_ADMISSION_PASS'
     assert result['actual_current_source']['actual_head']==ref and result['actual_current_source']['source_or_HEAD_projected'] is False
     assert (result['actual_primary_days'],result['actual_cold_windows'],result['compiled_native_refusals'],result['compiled_genuine_controls'],result['public_native_endpoints'],result['early_public_refusals'])==(4644,1064,7344,544,560,4200)
     assert result['inherited_actual_canonical']['actual_parent']==q['previous_canonical'] and result['inherited_actual_canonical']['actual_original_HTTP_logs']==35
     assert result['excluded_tillage9_model_periods']==result['compiler_executions']==result['model_executions']==0
    else:assert len(value['command'])==2 and value['command'][1]=='tests/nomacro_drainage/frost_publication_scope.py' and b'PUBLICATION_REPLAY_SELECTED=false' in out
  wrapper=admitted.get('implicit-tabular19-negative-observe-v1.py');assert b"for key in ('PYTHONDONTWRITEBYTECODE','PYTHONPYCACHEPREFIX'):env.pop(key,None)" in wrapper
  all_events=json.loads(ci.get('TILLAGE54_PR1_ALL_EVENT_LOG_CHECKOUTS_INDEPENDENT_V1.json'));assert all_events['actual_candidate']==C and all_events['actual_tree']==q['whole_tree'] and (all_events['workflow_count'],all_events['successful_jobs'],all_events['skipped_jobs'])==(30,60,34)
  assert all_events['actual_checkout_counts']=={S:29,S1:29,C:2};assert len(all_events['logs'])==60
  jobs_cache={};runs_cache={}
  for item in all_events['logs']:
   raw=ci.get(item['original_HTTP_log']);assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and item['original_HTTP_bytes'] and item['actual_execution_checkout'].encode() in raw
   run=item['run_id']
   if run not in jobs_cache:
    jobs_cache[run]=json.loads(ci.get(f'TILLAGE54_PR1_ALL_EVENTS_FINAL_JOBS_{run}_ORIGINAL_API_V1.json'))['jobs'];runs_cache[run]=json.loads(ci.get(f'TILLAGE54_PR1_ALL_EVENTS_FINAL_RUN_{run}_ORIGINAL_API_V1.json'))
   job=next(v for v in jobs_cache[run] if v['id']==item['job_id']);actual_run=runs_cache[run]
   assert job['head_sha']==actual_run['head_sha']==C and job['run_id']==actual_run['id']==run and job['conclusion']==actual_run['conclusion']=='success'
  terminal=json.loads(admitted.get('TILLAGE54_CANONICAL_FINAL_ORIGINAL_HTTP_CUSTODY_V1.json'));assert terminal['actual_source']==PARENT and terminal['workflow_count']==4 and len(terminal['logs'])==5 and terminal['all_workflows_terminal_success'] and terminal['all_jobs_terminal_success_or_skipped']
  assert sum(v['conclusion']=='skipped' for v in terminal['jobs'])==16
  for item in terminal['logs']:
   raw=admitted.get(item['original_HTTP_log']);run=item['run_id'];jobs=json.loads(admitted.get(f'TILLAGE54_CANONICAL_FINAL_JOBS_{run}_ORIGINAL_API_V1.json'))['jobs'];job=next(v for v in jobs if v['id']==item['job_id']);actual_run=json.loads(admitted.get(f'TILLAGE54_CANONICAL_FINAL_RUN_{run}_ORIGINAL_API_V1.json'))
   assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and item['actual_execution_checkout']==PARENT and PARENT.encode() in raw and item['original_HTTP_log_bytes_claimed'] and item['decoded_text_normalized'] is False
   assert job['head_sha']==actual_run['head_sha']==PARENT and job['conclusion']==actual_run['conclusion']=='success' and job['run_id']==actual_run['id']==run
  controls=json.loads(source.get('TILLAGE54_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V1.json'));assert controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'} and controls['actual_ordinary_publication_negative_replay_selected']
  assert all(v['actual_public_refusal_at_expected_check'] for v in controls['controls'])
  for ref,api,store in [(S,'TILLAGE54_PR1_INITIAL_EVENT_SYNTHETIC_GIT_COMMIT_ORIGINAL_API_V1.json',ci),(S1,'TILLAGE54_PR1_SYNTHETIC_GIT_COMMIT_ORIGINAL_API_V1.json',ci),(PARENT,'TILLAGE54_ACTUAL_MERGE_GIT_COMMIT_ORIGINAL_API_V1.json',admitted)]:
   value=json.loads(store.get(api));raw=store.get('TILLAGE49_GENUINE_GIT_OBJECT_'+ref+'.bin');assert value['sha']==ref and value['tree']['sha']==q['whole_tree'] and value['verification']['verified'] is True
   assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==ref
   header=raw.split(b'\n\n',1)[0].splitlines();assert header[0]==('tree '+q['whole_tree']).encode() and [v[7:].decode() for v in header if v.startswith(b'parent ')]==q['ordered_parents']
 assert q['classification']=='EXCLUDED_BY_USER_SCOPE_NOT_A_REMAINING_MIGRATION_GAP' and q['excluded_combination_model_periods_selected']==0
 assert git('rev-parse','HEAD')==before
 return dict(status='GENUINE54_CANONICAL_ADMISSION_ACTUAL_C_S0_S1_M_GATES65_ORIGINAL_HTTP_LOGS_AND_UNCHANGED_PRIOR_RAW_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_receipt_sha256=H((proof/'TILLAGE54_MERGE_RECEIPT_V1.json').read_bytes()),actual_original_HTTP_logs=65,all_old_raw_entries_checked=len(prior)-2,qualified54_raw_archives=23,duplicate_PR_events_do_not_multiply_science_counts=True,four_original_committed_negative_roles_preserved=True,prior53_admission_inherited_from_actual_C_M_public_gate_receipts=True,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)

if __name__=='__main__':
 import sys
 result=parent_admission(git('rev-parse','HEAD').decode().strip());Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
