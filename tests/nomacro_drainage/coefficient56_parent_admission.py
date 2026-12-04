"""Read genuine immutable55 admission on56; never execute the old source owner."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
PARENT='5a81ad9260fffcb4a6636714314481a4a8f87633'
ADMISSION='0caeea2b4d4c7d43c556e696185a18a960905719'
PREFIX='integration/f-ci/nomacro-complete01/'
H=lambda b:hashlib.sha256(b).hexdigest()


def parent_admission(current,repository=None):
 R=Path(repository) if repository is not None else Path(__file__).resolve().parents[2]
 git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
 before=git('rev-parse','HEAD');proof=GitArchiveSource(R,ADMISSION);raw=(proof/'COEFFICIENT55_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(raw)
 assert H(raw)=='9eace53002ecf0e79ad57f7563c70c0a8fb478b46d011b6c1eb31d42b741dde4' and git('show',current+':'+PREFIX+'COEFFICIENT55_MERGE_RECEIPT_V1.json')==raw
 assert q['canonical_admission'] and q['actual_PR']==1848 and q['actual_merge']==PARENT
 C,S=q['qualified_candidate'],q['synthetic_merge'];assert (C,S)==('56da8e6afb7a6e8bb5e918606585b798d8d30d1e','e1e7ce7b212cca3ddc3db2d8de7bfef40ff60d89')
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C]
 assert all(git('rev-parse',ref+'^{tree}').decode().strip()==q['whole_tree'] for ref in [C,S,PARENT])
 def tree(ref):return {name.decode():header.decode().split()[2] for entry in git('ls-tree','-r','-z',ref,'--',PREFIX).split(b'\0') if entry for header,name in [entry.split(b'\t',1)]}
 prior,now=tree(PARENT),tree(current)
 for name,oid in prior.items():
  if name not in [PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json']:assert now.get(name)==oid,'Changed admitted historical raw/custody: '+name
 for stem,item in q['qualified_raw_records'].items():
  raw=git('show',PARENT+':'+PREFIX+stem+'.json');v=json.loads(raw);assert H(raw)==item['manifest_sha256'] and v['sha256']==item['sha256'] and v['bytes']==item['bytes']
 with ExitStack() as stack:
  admitted=Archive(proof,'COEFFICIENT55_ADMISSION_RAW_V1',stack);source=Archive(proof,'COEFFICIENT55_CURRENT_SOURCE_ADMISSION_CONTROLS_RAW_V12',stack);ci=Archive(proof,'COEFFICIENT55_PR1848_PREMERGE_CI_CUSTODY_RAW_V1',stack)
  assert source.record['sha256']==q['current_source_controls_archive_sha256'] and ci.record['sha256']==q['premerge_CI_archive_sha256']
  for store in [admitted,source,ci]:
   for name in store.names:store.get(name)
  for label,ref,store in [('CURRENT_SOURCE01',C,source),('ACTUAL_MERGE1',PARENT,admitted)]:
   for mode in ['PUBLIC','PUBLICATION']:
    pin=q['actual_commands'][label+'_'+mode];name=pin['record'];raw=store.get(name);value=json.loads(raw);out=store.get(name[:-5]+'.stdout.txt')
    assert H(raw)==pin['record_sha256'] and H(out)==pin['stdout_sha256'] and not store.get(name[:-5]+'.stderr.txt')
    assert value['returncode']==0 and value.get('error') is None and value['before']==value['after'] and value['before']['head']==ref and value['before']['tree']==q['whole_tree'] and not value['before']['status']
    if mode=='PUBLIC':
     result=json.loads(out[out.index(b'{'):]);assert result['status']=='BOUNDED_COEFFICIENT55_CURRENT_SOURCE_DUAL_HOST_ARCHIVED_SCIENCE_AND_TRUE54_ADMISSION_PASS' and result['actual_current_source']['actual_head']==ref and result['actual_current_source']['source_or_HEAD_projected'] is False
     assert tuple(result[k] for k in ['actual_primary_days','actual_cold_windows','compiled_native_refusals','compiled_genuine_controls','valid_other_native_dynamic_states','public_native_endpoints','early_public_refusals'])==(980,84,289,34,17,136,272)
     assert result['excluded_tillage9_model_periods']==result['compiler_executions']==result['model_executions']==0
    else:
     assert b'PUBLICATION_REPLAY_SELECTED=false' in out and value['ordinary_python_default_dont_write_bytecode'] is False and value['child_bytecode_environment_variables_absent']
     assert json.loads(store.get(name[:-5]+'.startup.stdout'))==dict(dont_write_bytecode=False,flags_dont_write_bytecode=0,env_dont_write=None,env_cache_prefix=None)
  pre=json.loads(ci.get('COEFFICIENT55_PR1848_INDEPENDENT_PREMERGE_CUSTODY_V1.json'));assert pre['actual_candidate']==C and pre['actual_synthetic']==S and (pre['workflow_count'],pre['successful_jobs'],pre['skipped_jobs'])==(17,32,17) and pre['actual_checkout_counts']=={S:31,C:1}
  for item in pre['original_HTTP_logs']:
   raw=ci.get(item['original_HTTP_log']);run=item['run_id'];jobs=json.loads(ci.get(f'COEFFICIENT55_PR1848_FINAL02_JOBS_{run}_ORIGINAL_API_V1.json'))['jobs'];job=next(v for v in jobs if v['id']==item['job_id']);actual=json.loads(ci.get(f'COEFFICIENT55_PR1848_FINAL02_RUN_{run}_ORIGINAL_API_V1.json'))
   assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and item['actual_execution_checkout'].encode() in raw and item['actual_execution_checkout'] in [C,S] and item['original_HTTP_bytes']
   assert actual['head_sha']==job['head_sha']==C and actual['conclusion']==job['conclusion']=='success' and actual['id']==job['run_id']==run
  terminal=json.loads(admitted.get('COEFFICIENT55_CANONICAL_FINAL02_CUSTODY_V1.json'));assert terminal['actual_canonical']==PARENT and terminal['workflow_count']==terminal['latest_workflow_count']==6 and len(terminal['records'])==6
  logs=skipped=0
  for record in terminal['records']:
   run=record['run_id'];actual=json.loads(admitted.get(f'COEFFICIENT55_CANONICAL_FINAL02_RUN_{run}_ORIGINAL_API_V1.json'));assert actual['head_sha']==PARENT and actual['status']=='completed' and actual['conclusion']=='success'
   for job in record['jobs']:
    assert job['head_sha']==PARENT and job['conclusion'] in ('success','skipped') and job['status']=='completed'
    if job['conclusion']=='skipped':skipped+=1;continue
    logs+=1;item=next(v for v in record['logs'] if v['job_id']==job['id']);raw=admitted.get(item['original_HTTP_log']);assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and item['actual_execution_checkout']==PARENT and PARENT.encode() in raw
  assert logs==7 and skipped==16
  controls=json.loads(source.get('COEFFICIENT55_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V1.json'));assert controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'} and all(v['actual_public_refusal_at_expected_check'] and v['guard_whole_body_equal_except_literal_anchor'] and v['actual_two_commit_two_path_delta'] for v in controls['controls'])
  for ref,api,store in [(S,'COEFFICIENT55_PR1848_SYNTHETIC_GIT_ORIGINAL_API_V1.json',ci),(PARENT,'COEFFICIENT55_ACTUAL_MERGE1_GIT_ORIGINAL_API_V1.json',admitted)]:
   value=json.loads(store.get(api));raw=store.get('TILLAGE49_GENUINE_GIT_OBJECT_'+ref+'.bin');assert value['sha']==ref and value['tree']['sha']==q['whole_tree'] and value['verification']['verified'] is True
   assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==ref
   header=raw.split(b'\n\n',1)[0].splitlines();assert header[0]==('tree '+q['whole_tree']).encode() and [v[7:].decode() for v in header if v.startswith(b'parent ')]==q['ordered_parents']
 assert q['excluded_tillage9_model_periods']==0 and q['source_or_HEAD_projected'] is False and git('rev-parse','HEAD')==before
 return dict(status='GENUINE55_CANONICAL_C_S_M_GATES39_ORIGINAL_HTTP_LOGS_AND_UNCHANGED_PRIOR_RAW_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_original_HTTP_logs=39,qualified55_raw_archives=len(q['qualified_raw_records']),all_old_raw_entries_checked=len(prior)-2,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)
