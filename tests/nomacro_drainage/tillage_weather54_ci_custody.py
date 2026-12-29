"""Original official54 API/log/artifact custody, without decoded-log substitution."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,sys
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
SOURCE='a0b53b256bc12b2fda2842eed0854bc9375fd4b7'
RUN=47227177999
H=lambda raw:hashlib.sha256(raw).hexdigest()
STEM='TILLAGE54_UBUNTU_TERMINAL_ORIGINAL_HTTP_AND_READER_CUSTODY_RAW_V20'
READERS='TILLAGE54_WINDOWS_ARCHIVED_PHYSICAL_ORIGINAL_COMPONENT_READERS_FIRST_OBSERVER_FAILURES_AND_LABEL_CUSTODY_RAW_V19'

def audit(data):
 proof=GitArchiveSource(R,data);observed=[];artifacts=[]
 with ExitStack() as stack:
  store=Archive(proof,STEM,stack);readers=Archive(proof,READERS,stack)
  run=json.loads(store.get('evidence/TILLAGE54_PORTABLE_TERMINAL_RUN_ORIGINAL_API_V1.json'))
  jobs=json.loads(store.get('evidence/TILLAGE54_PORTABLE_TERMINAL_JOBS_ORIGINAL_API_V1.json'))
  index=json.loads(store.get('evidence/TILLAGE54_PORTABLE_TERMINAL_ARTIFACTS_ORIGINAL_API_V1.json'))
  receipt=json.loads(store.get('evidence/TILLAGE54_PORTABLE_TERMINAL_ORIGINAL_HTTP_CUSTODY_V1.json'))
  assert run['id']==receipt['original_run']==RUN and run['head_sha']==receipt['actual_workflow_source']==SOURCE
  assert run['status']=='completed' and run['conclusion']==receipt['original_run_conclusion']=='success'
  assert run['event']=='push' and run['path']=='.github/workflows/nomacro-tillage-weather54.yml'
  assert jobs['total_count']==len(jobs['jobs'])==index['total_count']==len(index['artifacts'])==2
  assert {(v['name'],v['conclusion']) for v in jobs['jobs']}=={('qualify (O0)','success'),('qualify (O2)','success')}
  assert {v['id'] for v in jobs['jobs']}=={144684448646,144684449093}
  for item in receipt['jobs']:
   raw=store.get('evidence/'+item['file']);job=next(v for v in jobs['jobs'] if v['id']==item['job_id'])
   assert job['head_sha']==SOURCE and job['run_id']==item['run_id']==RUN
   assert item['actual_workflow_source']==SOURCE and item['conclusion']==job['conclusion']=='success'
   assert item['original_HTTP_log_bytes_claimed'] and item['authorization_not_forwarded_to_signed_blob'] and item['decoded_text_normalized'] is False
   assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and SOURCE.encode() in raw
   observed.append(dict(job=job['name'],job_id=job['id'],sha256=H(raw),bytes=len(raw),actual_execution_source=SOURCE,original_HTTP_bytes=True))
  assert len(observed)==2
  for opt in ['O0','O2']:
   item=next(v for v in index['artifacts'] if v['name']=='original-tillage-weather54-'+opt)
   record=json.loads((proof/('TILLAGE54_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1.json')).read_bytes())
   assert item['workflow_run']['id']==record['original_run_id']==RUN and item['workflow_run']['head_sha']==record['actual_workflow_source']==SOURCE
   assert item['id']==record['artifact_id'] and item['size_in_bytes']==record['bytes'] and item['digest']=='sha256:'+record['sha256']
   assert not item['expired'] and record['original_HTTP_archive_bytes_claimed'] and record['authorization_not_forwarded_to_signed_blob']
   name='evidence/'+record['original_API_index'];owner=store if name in store.names else readers
   raw=owner.get(name);assert H(raw)==record['original_API_index_sha256']
   original=next(v for v in json.loads(raw)['artifacts'] if v['id']==item['id']);assert original==item
   artifacts.append(dict(optimization=opt,artifact_id=item['id'],archive_sha256=record['sha256'],bytes=record['bytes'],actual_producer=SOURCE))
 return dict(status='BOTH_OFFICIAL_UBUNTU54_TERMINAL_SUCCESS_ORIGINAL_HTTP_LOGS_APIS_AND_ARTIFACT_DIGEST_CUSTODY_PASS',data=data,actual_source=SOURCE,actual_run=RUN,original_HTTP_logs=observed,official_artifacts=artifacts,original_SOURCE_BUILD_or_native_rebound=False,compiler_executions=0,model_executions=0,canonical_admission=False)

if __name__=='__main__':
 q=audit(sys.argv[1]);Path(sys.argv[2]).write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'])
