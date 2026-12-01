"""Read actual M26 canonical admission; never run its frozen owner on a new HEAD."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from analytical_hydraulic_archives import Archive
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
PARENT='306589fea3353cde0fe61d04d018d3bf93cef759'
RECEIPT_SOURCE='5c36dcb34d33e99c6f99b24cef0e132084649b4c'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def parent_admission(proof):
 raw=(proof/'INACTIVE_AQUIFER26_MERGE_RECEIPT_V1.json').read_bytes()
 assert raw==git('show',RECEIPT_SOURCE+':'+PREFIX+'INACTIVE_AQUIFER26_MERGE_RECEIPT_V1.json')
 q=json.loads(raw);assert q['actual_merge']==PARENT and q['canonical_admission'] is True and q['PR']==1824
 assert q['coadmission']['contexts']==1900 and q['coadmission']['short35_contexts']==1790 and q['coadmission']['exact_cold_windows']==5640 and q['coadmission']['native_calendar_samples']==7122
 assert q['previous_canonical']=='b574e1b677ceead5a80ccafb0bf28c3d9b571a4c'
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
 for key in ['actual_merge','qualified_candidate','synthetic_merge']:assert git('rev-parse',q[key]+'^{tree}').decode().strip()==q['whole_tree']
 assert q['successful_PR_workflows']==14 and q['successful_PR_checks']==28 and q['skipped_PR_checks']==17
 assert q['canonical_push_workflows_success']==4 and q['original_terminal_PR_logs']==28 and q['original_terminal_canonical_logs']==5
 assert q['actual_committed_pushed_negatives']==4 and q['actual_negative_guard_whole_body_equal_except_literal_source_anchor'] is True
 assert q['functional_completeness']=='PARTIAL' and q['scientific_equivalence']=='NOT_QUALIFIED' and q['fixed_RC3_changed'] is False
 with ExitStack() as stack:
  store=Archive(proof,'INACTIVE_AQUIFER26_ADMISSION_RAW_V1',stack)
  assert store.record['sha256']==q['admission_archive']['sha256']=='f55a0a76be89f4a6d1d3a001e1c254821f6444a60245e8f72e0f653a175a1eed'
  for mode in ['PUBLIC','PUBLICATION']:
   stem='INACTIVE_AQUIFER26_ACTUAL_MERGE1_'+mode+'_V1';root='observations/'+stem
   observed=json.loads(store.get(root+'.json'));assert observed['returncode']==0 and observed['error'] is None and observed['before']==observed['after']
   before=observed['before'];assert before['head']==PARENT and before['tree']==q['whole_tree'] and before['status']==''
   assert before['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(before['original_project_files'])==56
   assert not store.get(root+'.stderr.txt')
   for extension,item in q['actual_public_observations'][stem]['streams'].items():
    value=store.get(root+'.'+extension);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
   if mode=='PUBLICATION':assert b'PUBLICATION_REPLAY_SELECTED=false' in store.get(root+'.stdout.txt')
  selection=json.loads(store.get('observations/INACTIVE_AQUIFER26_EXPECTED_WORKFLOWS_V1.json'))
  for name,key,expected,event,producer in [
   ('INACTIVE_AQUIFER26_PR1824_PREMERGE_RUNS_ORIGINAL_API_V1.json','expected_pull_request_workflows',14,'pull_request',q['qualified_candidate']),
   ('INACTIVE_AQUIFER26_PR1824_ACTUAL_MERGE_TERMINAL_CANONICAL_RUNS_ORIGINAL_API_V1.json','expected_canonical_push_workflows',4,'push',PARENT)]:
   runs=json.loads(store.get('observations/'+name))['workflow_runs'];assert len(runs)==expected
   assert {v['path'] for v in runs}==set(selection[key])
   assert all(v['head_sha']==producer and v['conclusion']=='success' and v['event']==event for v in runs)
  logs=0
  for name,count,producer in [('INACTIVE_AQUIFER26_PR1824_COMPLETE_ORIGINAL_LOG_CUSTODY_V1.json',28,q['qualified_candidate']),('INACTIVE_AQUIFER26_ACTUAL_MERGE_ORIGINAL_LOG_CUSTODY_V1.json',5,PARENT)]:
   custody=json.loads(store.get('observations/'+name));assert len(custody['jobs'])==count and custody['original_bytes_normalized'] is False
   for item in custody['jobs']:
    assert item['actual_source']==producer and item['conclusion']=='success'
    value=store.get('observations/'+item['original_log']);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
    root='observations/'+item['original_log'].removesuffix('_ORIGINAL_CI_V1.log')
    job_raw=store.get(root+'_ORIGINAL_API_V1.json');run_raw=store.get(root+'_RUN_ORIGINAL_API_V1.json')
    assert SHA(job_raw)==item['original_job_api_sha256'] and SHA(run_raw)==item['original_run_api_sha256']
    job,run=json.loads(job_raw),json.loads(run_raw);assert job['id']==item['job_id'] and job['run_id']==run['id']==item['run_id']
    assert job['head_sha']==run['head_sha']==producer and job['conclusion']==run['conclusion']=='success';logs+=1
  for name in store.names:store.get(name)
 return dict(status='ACTUAL_M26_CANONICAL_ADMISSION_AND_ALL_ORIGINAL_ADMISSION_BYTES_PASS',admitted_parent=PARENT,inherited_admitted_contexts=1900,inherited_short35_contexts=1790,inherited_exact_cold_windows=5640,inherited_native_calendar_samples=7122,original_terminal_logs_verified=logs,actual_registered_PUBLIC_and_ordinary_PUBLICATION_pass=True,old_frozen_owner_executed_on_current_HEAD=False,compiler_executions=0,model_executions=0)
