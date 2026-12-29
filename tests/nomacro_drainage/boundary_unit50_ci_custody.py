"""Read both original successful jobs, original artifacts and full HTTP log bytes."""
from contextlib import ExitStack
import hashlib,json
from optional_selector33_archives import Archive
from active_tillage49_ci_custody import terminal
from boundary_unit50_portable_archive_science import SOURCE,EXPECTED
H=lambda raw:hashlib.sha256(raw).hexdigest()


def audit(proof):
 with ExitStack() as stack:
  store=Archive(proof,'TILLAGE50_PORTABLE_TERMINAL_ORIGINAL_HTTP_AND_INDEPENDENT_PREFLIGHT_RAW_V1',stack)
  assert store.record['sha256']=='59388fb9520ede6309ea6d8e35a623a3b71fe6c8b8218176c5171c11dc30c8ef'
  run,index,logs=terminal(store,'TILLAGE50_PORTABLE',SOURCE,47091770307,{144202276056:'success',144202276764:'success'})
  assert run['conclusion']=='success' and len(index['artifacts'])==2
  for opt,artifact_id in [('O0',15712040897),('O2',15711576900)]:
   artifact=next(v for v in index['artifacts'] if v['id']==artifact_id)
   assert artifact['name']=='original-boundary-unit50-focused-'+opt and artifact['digest']=='sha256:'+EXPECTED[opt]
   record=json.loads((proof/('TILLAGE50_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1.json')).read_bytes())
   assert record['artifact_id']==artifact_id and record['original_run_id']==run['id'] and record['sha256']==EXPECTED[opt] and record['bytes']==artifact['size_in_bytes']
   assert record['actual_workflow_source']==record['actual_observed_producer_source']==SOURCE and record['original_HTTP_archive_bytes_claimed'] and record['authorization_not_forwarded_to_signed_blob']
   assert H(store.get(record['original_API_index']))==record['original_API_index_sha256']
  for name in store.names:store.get(name)
 return dict(status='BOTH_ORIGINAL_UBUNTU50_SUCCESSFUL_JOBS_API_DIGEST_BOUND_ARTIFACTS_AND_FULL_HTTP_LOG_BYTES_PASS',original_run=run['id'],actual_source=SOURCE,original_HTTP_logs=logs,artifact_count=2,compiler_executions=0,model_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
