"""Preserve actual failed and successful official CI identities and original logs."""
from contextlib import ExitStack
import hashlib,json
from analytical_hydraulic_archives import Archive
SHA=lambda b:hashlib.sha256(b).hexdigest()


def observe(proof):
 reports=[]
 for stem,producer,run,conclusion,archive_prefix,ending in [
  ('HYDRAULIC25_FAILED_PORTABLE_CI_V1','1b1bbfdfb457fccaad77e14fef4ebd9797d88c16',46583840593,'failure','HYDRAULIC25_FAILED_UBUNTU_','_ORIGINAL_V1'),
  ('HYDRAULIC25_ORIGINAL_SUCCESS_PORTABLE_CI_V2','2c7936ce7ea861de2874029bb02debdaf2cded16',46586353732,'success','HYDRAULIC25_FIRST_SUCCESS_UBUNTU_','_ORIGINAL_V2')]:
  read=lambda name:(proof/name).read_bytes()
  q=json.loads(read(stem+'_CUSTODY_V1.json'));assert q['actual_producer']==producer and q['run']==run and len(q['logs'])==len(q['artifacts'])==2
  original_run=json.loads(read(stem+'_RUN_ORIGINAL_API_V1.json'));assert original_run['id']==run and original_run['head_sha']==producer and original_run['conclusion']==conclusion
  jobs=json.loads(read(stem+'_JOBS_ORIGINAL_API_V1.json'));assert jobs['total_count']==len(jobs['jobs'])==2
  for item in jobs['jobs']:assert item['head_sha']==producer and item['run_id']==run and item['conclusion']==conclusion
  assert {v['id'] for v in jobs['jobs']}=={v['id'] for v in q['logs']}
  for item in q['logs']:
   raw=read(item['log']);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256'] and item['actual_producer']==producer
  official=json.loads(read(stem+'_ARTIFACTS_ORIGINAL_API_V1.json'))['artifacts'];assert len(official)==2
  for item in q['artifacts']:
   name=archive_prefix+item['optimization']+ending
   manifest=json.loads(read(name+'.json'));artifact=next(v for v in official if v['id']==item['artifact_id'])
   assert manifest['sha256']==item['sha256'] and manifest['bytes']==item['bytes'] and len(manifest['members'])==item['members']
   assert artifact['digest']=='sha256:'+manifest['sha256'] and artifact['workflow_run']['head_sha']==producer
   if conclusion=='failure':
    with ExitStack() as stack:
     failed=Archive(proof,name,stack)
     for member in failed.names:failed.get(member)
     assert 'runtime/BATCH.json' not in failed.names,'Original failed component must not be relabelled as executed full periods'
  reports.append(dict(actual_source=producer,original_run=run,original_conclusion=conclusion,original_logs_verified=2,official_artifacts=2,failure_relabelled=False))
 return dict(status='ACTUAL_FAILED_AND_SUCCESSFUL_OFFICIAL_CI_BYTES_IDENTITIES_AND_ROLES_PASS',runs=reports,model_executions=0,compiler_executions=0)
