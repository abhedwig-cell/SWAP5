"""Original official CI bytes retain successful and censored jobs separately."""
from contextlib import ExitStack
import hashlib,json
from optional_selector33_archives import Archive
H=lambda b:hashlib.sha256(b).hexdigest()
FIRST_SOURCE='c2e8bc68b70e76372edb44d7e7e05596e7658be1'
RESUMED_SOURCE='fb3bd57c2cd10398853bb500b7dca6fc72cbf302'

def terminal(store,prefix,source,run_id,expected):
 run=json.loads(store.get(prefix+'_TERMINAL_RUN_ORIGINAL_API_V1.json'))
 jobs=json.loads(store.get(prefix+'_TERMINAL_JOBS_ORIGINAL_API_V1.json'))
 artifacts=json.loads(store.get(prefix+'_TERMINAL_ARTIFACTS_ORIGINAL_API_V1.json'))
 receipt=json.loads(store.get(prefix+'_TERMINAL_ORIGINAL_HTTP_CUSTODY_V1.json'))
 assert run['id']==run_id and run['head_sha']==source and run['status']=='completed'
 assert jobs['total_count']==len(jobs['jobs'])==len(expected)
 assert {j['id']:j['conclusion'] for j in jobs['jobs']}==expected
 assert {v['job_id'] for v in receipt['jobs']}==set(expected)
 observed=[]
 for item in receipt['jobs']:
  job=next(j for j in jobs['jobs'] if j['id']==item['job_id']);data=store.get(item['file'])
  meta=json.loads(store.get(item['file'].removesuffix('.log')+'.json'))
  assert meta==item and item['run_id']==job['run_id']==run_id and job['head_sha']==source
  assert item['actual_workflow_source']==source and item['conclusion']==expected[job['id']]
  assert item['original_HTTP_log_bytes_claimed'] and item['authorization_not_forwarded_to_signed_blob'] and not item['decoded_text_normalized']
  assert (item['bytes'],item['sha256'])==(len(data),H(data)) and source.encode() in data
  if job['conclusion']=='cancelled':assert b'The operation was canceled' in data
  observed.append(dict(job=job['id'],run=run_id,actual_source=source,conclusion=job['conclusion'],original_HTTP_log_sha256=H(data)))
 return run,artifacts,observed

def audit(proof):
 with ExitStack() as stack:
  first=Archive(proof,'TILLAGE49_FIRST_UBUNTU_CI_SUCCESS_CENSOR_ORIGINAL_HTTP_AND_SOURCE_CAPTURE_FIX_RAW_V1',stack)
  final=Archive(proof,'TILLAGE49_FINAL_PORTABLE_TERMINAL_ORIGINAL_HTTP_AND_INDEPENDENT_METHODS_RAW_V1',stack)
  old,index,old_jobs=terminal(first,'TILLAGE49_FIRST_PORTABLE',FIRST_SOURCE,47043151300,{144036274519:'success',144036274760:'cancelled'})
  resumed,new_index,new_jobs=terminal(final,'TILLAGE49_RESUMED_O0_PORTABLE',RESUMED_SOURCE,47050288869,{144060243756:'success'})
  assert old['conclusion']=='cancelled' and resumed['conclusion']=='success'
  for opt,api,source,run in [('O2',index,FIRST_SOURCE,47043151300),('O0',new_index,RESUMED_SOURCE,47050288869)]:
   artifact=next(v for v in api['artifacts'] if v['name']=='original-tillage49-focused-'+opt)
   meta=json.loads((proof/('TILLAGE49_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1.json')).read_bytes())
   assert artifact['workflow_run']['head_sha']==source and artifact['workflow_run']['id']==run
   assert (artifact['id'],artifact['size_in_bytes'],artifact['digest'])==(meta['artifact_id'],meta['bytes'],'sha256:'+meta['sha256'])
   # The first O2 capture predates the explicit censored-artifact schema.
   # Read each original form literally; do not rewrite either manifest.
   assert meta['original_run_id']==run and meta['optimization']==opt
   if opt=='O2':assert meta['actual_source']==source and meta['role']=='ORIGINAL_ACTUAL_UBUNTU_CURRENT49_FOCUSED_SEAM_ARTIFACT_ALL_SUCCESS_OR_FAILURE_ROLES_RETAINED'
   else:assert meta['actual_observed_producer_source']==source and not meta['censored_job']
  censored=Archive(proof,'TILLAGE49_UBUNTU_O0_ORIGINAL_CENSORED_ARTIFACT_V1',stack)
  original=next(v for v in index['artifacts'] if v['id']==15692361734)
  assert original['digest']=='sha256:'+censored.record['sha256'] and censored.record['censored_job']
  assert not any(n.startswith(('inputs/','builds/','observations/')) for n in censored.names)
  assert censored.get('source/actual-producer-source.zip')==b''
  diagnosis=json.loads(first.get('TILLAGE49_ORIGINAL_UBUNTU_O0_CENSOR_DIAGNOSIS_V1.json'))
  for store in (first,final,censored):
   for name in store.names:store.get(name)
 return dict(status='THREE_ORIGINAL_HTTP_JOBS_O2_SUCCESS_ORIGINAL_O0_CENSOR_AND_RESUMED_O0_SUCCESS_ACTUAL_ARTIFACT_IDENTITIES_PASS',jobs=old_jobs+new_jobs,successful_jobs=2,censored_jobs=1,actual_original_HTTP_job_logs=3,original_cancelled_run_not_reclassified=True,original_O0_completed_model_days_claimed=0,resumed_source_capture_has_separate_actual_producer=True,original_censor_diagnosis_retained=bool(diagnosis),model_executions=0,compiler_executions=0)
