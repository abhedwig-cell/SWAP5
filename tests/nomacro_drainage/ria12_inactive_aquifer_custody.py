"""Read exact successful official CI and preserve original failed preflight role."""
from contextlib import ExitStack
import hashlib,json
from analytical_hydraulic_archives import Archive
from ria12_inactive_aquifer_science import UBUNTU,PORTABLE,WIN_STEM,WIN_SHA
SHA=lambda b:hashlib.sha256(b).hexdigest()


def observe(proof):
 prefix='INACTIVE_AQUIFER26_ORIGINAL_SUCCESS_PORTABLE_CI_V1'
 read=lambda name:(proof/name).read_bytes()
 q=json.loads(read(prefix+'_CUSTODY_V1.json'));assert q['actual_producer']==UBUNTU and q['run']==46605885118
 run=json.loads(read(prefix+'_RUN_ORIGINAL_API_V1.json'));assert run['id']==q['run'] and run['head_sha']==UBUNTU and run['conclusion']=='success'
 jobs=json.loads(read(prefix+'_JOBS_ORIGINAL_API_V1.json'));assert jobs['total_count']==len(jobs['jobs'])==2
 assert {v['id'] for v in jobs['jobs']}=={v['id'] for v in q['logs']}
 assert all(v['head_sha']==UBUNTU and v['conclusion']=='success' and v['run_id']==q['run'] for v in jobs['jobs'])
 for item in q['logs']:
  raw=read(item['log']);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256'] and item['actual_producer']==UBUNTU
 official=json.loads(read(prefix+'_ARTIFACTS_ORIGINAL_API_V1.json'));assert official['total_count']==len(official['artifacts'])==2
 for opt,(identifier,digest) in PORTABLE.items():
  item=next(v for v in official['artifacts'] if v['name']=='inactive-aquifer-reader26-'+opt)
  assert item['id']==identifier and item['digest']=='sha256:'+digest and item['workflow_run']['head_sha']==UBUNTU
  descriptor=json.loads(read('INACTIVE_AQUIFER26_FIRST_SUCCESS_UBUNTU_'+opt+'_ORIGINAL_V1.json'));assert descriptor['sha256']==digest and descriptor['official_artifact_id']==identifier
 with ExitStack() as stack:
  store=Archive(proof,WIN_STEM,stack);assert store.record['sha256']==WIN_SHA
  failed=json.loads(store.get('original-failed-source-preflight/RESULT.json'))
  assert failed['status']=='FAILED_ACTUAL_INACTIVE_CARD_PREFLIGHT_NOT_QUALIFIED' and failed['compiler_executions']==failed['model_executions']==0
  assert 'Original output pilot currently excludes SWBR' in failed['error']
 return dict(status='ACTUAL_OFFICIAL_PORTABLE_SUCCESS_API_LOGS_ARTIFACTS_AND_FAILED_PREFLIGHT_ROLE_PASS',actual_run=46605885118,actual_source=UBUNTU,original_successful_jobs=2,original_logs_verified=2,official_artifacts=2,original_failed_preflight_role_preserved=True,compiler_executions=0,model_executions=0)
