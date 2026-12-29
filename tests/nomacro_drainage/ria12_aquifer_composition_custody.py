"""Read exact successful official CI and preserve original failed preflight role."""
from contextlib import ExitStack
import hashlib,json
from analytical_hydraulic_archives import Archive
from ria12_aquifer_composition_science import UBUNTU,PORTABLE
SHA=lambda b:hashlib.sha256(b).hexdigest()


def full35(proof):
 prefix='RIA_AQUIFER27_ORIGINAL_SUCCESS_PORTABLE_CI_V1'
 read=lambda name:(proof/name).read_bytes()
 q=json.loads(read(prefix+'_CUSTODY_V1.json'));assert q['actual_producer']==UBUNTU and q['run']==46633576281
 run=json.loads(read(prefix+'_RUN_ORIGINAL_API_V1.json'));assert run['id']==q['run'] and run['head_sha']==UBUNTU and run['conclusion']=='success'
 jobs=json.loads(read(prefix+'_JOBS_ORIGINAL_API_V1.json'));assert jobs['total_count']==len(jobs['jobs'])==2
 assert {v['id'] for v in jobs['jobs']}=={v['id'] for v in q['logs']}
 assert all(v['head_sha']==UBUNTU and v['conclusion']=='success' and v['run_id']==q['run'] for v in jobs['jobs'])
 for item in q['logs']:
  raw=read(item['log']);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256'] and item['actual_producer']==UBUNTU
 official=json.loads(read(prefix+'_ARTIFACTS_ORIGINAL_API_V1.json'));assert official['total_count']==len(official['artifacts'])==2
 for opt,(identifier,digest) in PORTABLE.items():
  item=next(v for v in official['artifacts'] if v['name']=='ria-aquifer-composition27-'+opt)
  assert item['id']==identifier and item['digest']=='sha256:'+digest and item['workflow_run']['head_sha']==UBUNTU
  descriptor=json.loads(read('RIA_AQUIFER27_FIRST_SUCCESS_UBUNTU_'+opt+'_ORIGINAL_V1.json'));assert descriptor['sha256']==digest and descriptor['official_artifact_id']==identifier
 with ExitStack() as stack:
  store=Archive(proof,'RIA_AQUIFER27_INITIAL_PREFLIGHT_NATIVE_FAILURE_AND_CORRECTION_RAW_V1',stack)
  assert store.record['sha256']=='2f1094dae1bec4e7cfea6f98c07a7f154f0668cc0b917b94a46e9a03a6d71e14'
  assert store.record['failed_or_incomplete_roles_promoted'] is False and store.record['initial_foreign_DECSAT_native_acceptances']==2
  failed=json.loads(store.get('observations/ria-aquifer-composition27-preflight-v1/RESULT.json'))
  assert failed['status']=='FAILED_ACTUAL_AQUIFER_RIA_SOURCE_PREFLIGHT_NOT_QUALIFIED' and failed['compiler_executions']==failed['model_executions']==0
  unqualified=json.loads(store.get('observations/ria-aquifer27-actual-immutable-input-discriminator-v1/RESULT.json'))
  assert unqualified['foreign_DECSAT_accepted_count']==2 and unqualified['canonical_admission'] is False
  assert unqualified['compiler_executions']==unqualified['model_executions']==unqualified['model_days']==0
 return dict(status='ACTUAL_OFFICIAL_PORTABLE_SUCCESS_API_LOGS_ARTIFACTS_AND_FAILED_PREFLIGHT_ROLE_PASS',actual_run=46633576281,actual_source=UBUNTU,original_successful_jobs=2,original_logs_verified=2,official_artifacts=2,original_failed_preflight_role_preserved=True,compiler_executions=0,model_executions=0)


def transaction_custody(proof):
 from ria12_aquifer_composition_transaction_science import SOURCE as UBUNTU,PORTABLE
 prefix='RIA_AQUIFER27_ORIGINAL_SUCCESS_TRANSACTION_PORTABLE_CI_V1'
 read=lambda name:(proof/name).read_bytes()
 q=json.loads(read(prefix+'_CUSTODY_V1.json'));assert q['actual_producer']==UBUNTU and q['run']==46639623458
 run=json.loads(read(prefix+'_RUN_ORIGINAL_API_V1.json'));assert run['id']==q['run'] and run['head_sha']==UBUNTU and run['conclusion']=='success'
 jobs=json.loads(read(prefix+'_JOBS_ORIGINAL_API_V1.json'));assert jobs['total_count']==len(jobs['jobs'])==2
 assert {v['id'] for v in jobs['jobs']}=={v['id'] for v in q['logs']}
 assert all(v['head_sha']==UBUNTU and v['conclusion']=='success' and v['run_id']==q['run'] for v in jobs['jobs'])
 for item in q['logs']:
  raw=read(item['log']);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256'] and item['actual_producer']==UBUNTU
 official=json.loads(read(prefix+'_ARTIFACTS_ORIGINAL_API_V1.json'));assert official['total_count']==len(official['artifacts'])==2
 for opt,(identifier,digest) in PORTABLE.items():
  item=next(v for v in official['artifacts'] if v['name']=='ria-aquifer-composition27-transactions-'+opt)
  assert item['id']==identifier and item['digest']=='sha256:'+digest and item['workflow_run']['head_sha']==UBUNTU
  descriptor=json.loads(read('RIA_AQUIFER27_FIRST_SUCCESS_TRANSACTIONS_UBUNTU_'+opt+'_ORIGINAL_V1.json'));assert descriptor['sha256']==digest and descriptor['official_artifact_id']==identifier
 return dict(status='ACTUAL_OFFICIAL_EXISTING_BUILD_TRANSACTION_API_LOGS_AND_ARTIFACTS_PASS',actual_run=46639623458,actual_source=UBUNTU,original_successful_jobs=2,original_logs_verified=2,official_artifacts=2,compiler_executions=0,full_periods_replayed=0)


def observe(proof):
 return dict(full35=full35(proof),public_transactions=transaction_custody(proof),original_producer_identities_preserved=True)
