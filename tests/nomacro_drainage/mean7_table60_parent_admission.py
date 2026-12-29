"""Read genuine immutable59 admission on60; never execute the old source owner."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
PARENT='e80305ddd399f7c8ecc95be3001bc9384505f1bc'
ADMISSION='03df250413643210457358e1d8358a1f6c4d32eb'
PREFIX='integration/f-ci/nomacro-complete01/'
H=lambda b:hashlib.sha256(b).hexdigest()
class OriginalPaths:
 def __init__(self,a):self.archive=a;self.names=a.names;self.record=a.record
 def get(self,name):
  if name in self.names:return self.archive.get(name)
  matches=[p for p in self.names if p.endswith('/'+name)];assert len(matches)==1,(name,matches)
  return self.archive.get(matches[0])


def parent_admission(current,repository=None):
 R=Path(repository) if repository is not None else Path(__file__).resolve().parents[2]
 git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
 before=git('rev-parse','HEAD');proof=GitArchiveSource(R,ADMISSION);raw=(proof/'COEFFICIENT59_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(raw)
 assert H(raw)=='ee9a7b59a7e0f0f6acaa42ac6b7a6bec04dad7dc1c0959b8097a9118c5401240' and git('cat-file','blob',ADMISSION+':'+PREFIX+'COEFFICIENT59_MERGE_RECEIPT_V1.json')==raw
 assert q['canonical_admission'] and q['actual_PR']==1852 and q['actual_merge']==PARENT
 C,S=q['qualified_candidate'],q['synthetic_merge'];assert (C,S)==('3d7197946d7cfb144a106515812d4f7677b90f50','75ad0f492b346fce8916de679dd24eb29bfb71f9')
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C]
 assert all(git('rev-parse',ref+'^{tree}').decode().strip()==q['whole_tree'] for ref in [C,S,PARENT])
 def tree(ref):return {name.decode():header.decode().split()[2] for entry in git('ls-tree','-r','-z',ref,'--',PREFIX).split(b'\0') if entry for header,name in [entry.split(b'\t',1)]}
 prior,now=tree(PARENT),tree(current)
 for name,oid in prior.items():
  if name not in [PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json']:assert now.get(name)==oid,'Changed admitted historical raw/custody: '+name
 for stem,item in q['qualified_raw_records'].items():
  raw=git('show',PARENT+':'+PREFIX+stem+'.json');v=json.loads(raw);assert H(raw)==item['manifest_sha256'] and v['sha256']==item['sha256'] and v['bytes']==item['bytes']
 with ExitStack() as stack:
  admitted=Archive(proof,'COEFFICIENT59_ADMISSION_RAW_V1',stack);source=Archive(proof,'COEFFICIENT59_ACTUAL_CANDIDATE_AND_FOUR_GENUINE_NEGATIVE_CONTROLS_RAW_V7',stack);ci=Archive(proof,'COEFFICIENT59_PR1852_PREMERGE_CI_CUSTODY_RAW_V1',stack)
  admitted,source,ci=map(OriginalPaths,[admitted,source,ci])
  assert source.record['sha256']==q['current_source_controls_archive_sha256'] and ci.record['sha256']==q['premerge_CI_archive_sha256']
  for store in [admitted,source,ci]:
   for name in store.names:store.get(name)
  for label,ref,store in [('ACTUAL_C1',C,source),('ACTUAL_S1',S,ci),('ACTUAL_MERGE1',PARENT,admitted)]:
   for mode in ['PUBLIC','PUBLICATION']:
    pin=q['actual_commands'][label+'_'+mode];name=pin['record'];raw=store.get(name);value=json.loads(raw);out=store.get(name[:-5]+'.stdout.txt')
    assert H(raw)==pin['record_sha256'] and H(out)==pin['stdout_sha256'] and not store.get(name[:-5]+'.stderr.txt')
    assert value['returncode']==0 and value.get('error') is None and value['before']==value['after'] and value['before']['head']==ref and value['before']['tree']==q['whole_tree'] and not value['before']['status']
    if mode=='PUBLIC':
     result=json.loads(out[out.index(b'{'):]);assert result['status']=='BOUNDED_CLOCK_MONTH59_CURRENT_SOURCE_SELECTED_DUAL_HOST_ARCHIVED_SCIENCE_AND_TRUE58_ADMISSION_PASS' and result['actual_current_source']['actual_head']==ref and result['actual_current_source']['source_or_HEAD_projected'] is False
     assert tuple(result[k] for k in ['actual_primary_days','actual_cold_windows','compiled_native_control_refusals','compiled_genuine_controls','valid_other_native_dynamic_states','public_native_endpoints','early_public_refusals'])==(128,32,592,128,32,256,512)
     assert result['excluded_tillage9_model_periods']==result['compiler_executions']==result['model_executions']==0
    else:
     assert b'PUBLICATION_REPLAY_SELECTED=false' in out and value['ordinary_python_default_dont_write_bytecode'] is False and value['child_bytecode_environment_variables_absent']
     assert json.loads(store.get(name[:-5]+'.startup.stdout'))==dict(dont_write_bytecode=False,flags_dont_write_bytecode=0,env_dont_write=None,env_cache_prefix=None)
  def ci_custody(store,name,head,workflows,expected_logs,expected_skips,checkouts):
   value=json.loads(store.get(name));assert value['workflow_count']==value['latest_workflow_count']==workflows and len(value['records'])==workflows
   assert value['all_latest_workflows_success'] and value['actual_checkout_counts']==checkouts
   logs=skipped=0
   for record in value['records']:
    run=record['run_id'];run_name=next(n for n in store.names if n.endswith('RUN_'+str(run)+'_ORIGINAL_API_V1.json'))
    api=json.loads(store.get(run_name));assert api['id']==run and api['head_sha']==head and api['status']=='completed' and api['conclusion']=='success'
    jobs_name=next(n for n in store.names if n.endswith('JOBS_'+str(run)+'_ORIGINAL_API_V1.json'))
    jobs=json.loads(store.get(jobs_name))['jobs'];assert jobs==record['jobs']
    for job in jobs:
     assert job['head_sha']==head and job['run_id']==run and job['status']=='completed' and job['conclusion'] in ('success','skipped')
     if job['conclusion']=='skipped':skipped+=1;continue
     logs+=1;item=next(v for v in record['logs'] if v['job_id']==job['id']);raw=store.get(item['original_HTTP_log'])
     assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and item['original_HTTP_bytes'] and item['decoded_text_normalized'] is False
     assert item['actual_execution_checkout'] in checkouts and item['actual_execution_checkout'].encode() in raw
   assert logs==expected_logs and skipped==expected_skips and value['original_HTTP_log_count']==logs
   return logs
  pr_logs=ci_custody(ci,'COEFFICIENT59_PR1852_FINAL01_CUSTODY_V1.json',C,17,32,17,{S:31,C:1})
  canonical_logs=ci_custody(admitted,'COEFFICIENT59_CANONICAL_FINAL01_CUSTODY_V1.json',PARENT,6,7,16,{PARENT:7})
  controls=json.loads(source.get('COEFFICIENT59_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V1.json'));assert controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'} and all(v['actual_public_refusal_at_expected_check'] and v['guard_whole_body_equal_except_literal_anchor'] and v['actual_two_commit_two_path_delta'] for v in controls['controls'])
  for ref,api,store in [(S,'COEFFICIENT59_PR1852_ACTUAL_SYNTHETIC_GIT_ORIGINAL_API_V1.json',ci),(PARENT,'COEFFICIENT59_ACTUAL_MERGE1_GIT_ORIGINAL_API_V1.json',admitted)]:
   value=json.loads(store.get(api));raw=store.get('TILLAGE49_GENUINE_GIT_OBJECT_'+ref+'.bin');assert value['sha']==ref and value['tree']['sha']==q['whole_tree'] and value['verification']['verified'] is True
   assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==ref
   header=raw.split(b'\n\n',1)[0].splitlines();assert header[0]==('tree '+q['whole_tree']).encode() and [v[7:].decode() for v in header if v.startswith(b'parent ')]==q['ordered_parents']
 assert q['excluded_tillage9_model_periods']==0 and q['source_or_HEAD_projected'] is False and git('rev-parse','HEAD')==before
 return dict(status='GENUINE59_CANONICAL_C_S_M_GATES39_ORIGINAL_HTTP_LOGS_AND_UNCHANGED_PRIOR_RAW_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_original_HTTP_logs=39,qualified59_raw_archives=len(q['qualified_raw_records']),all_old_raw_entries_checked=len(prior)-2,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)
