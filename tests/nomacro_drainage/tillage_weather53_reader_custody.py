"""Original second-host reader artifact/logs; never rerun historical model periods."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
DATA='8463e72fabcb9718d94f10f63680e9659c595bec'
SOURCE='ddb310ff207a95925f9cd7807011d8cb87dcf972'
RUN=47184741283
STEM='TILLAGE53_FOUR_PLATFORM_INDEPENDENT_READERS_AND_OBSERVER_FAILURES_RAW_V9'
RAW_SHA='7d06b5e394e1a2f1556908928504c0f302b0169da00adb2c0bf6c01162483c4f'
H=lambda raw:hashlib.sha256(raw).hexdigest()
COUNTS=dict(actual_primary_days=420,exact_cold_windows=96,compiled_refusals=552,genuine_compiled=48,public_endpoints=48,early_refusals=264)


def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA)
 with ExitStack() as stack:
  store=Archive(proof,STEM,stack);assert store.record['sha256']==RAW_SHA
  load=lambda name:json.loads(store.get(name))
  run=load('TILLAGE53_READER_TERMINAL_RUN_ORIGINAL_API_V1.json');jobs=load('TILLAGE53_READER_TERMINAL_JOBS_ORIGINAL_API_V1.json');index_raw=store.get('TILLAGE53_READER_TERMINAL_ARTIFACTS_ORIGINAL_API_V1.json');index=json.loads(index_raw)
  assert run['id']==RUN and run['head_sha']==SOURCE and run['status']=='completed' and run['conclusion']=='success' and run['event']=='push' and run['head_branch']=='codex/nomacro-tillage-hourly53-readers' and run['run_attempt']==1 and run['path']=='.github/workflows/nomacro-tillage-hourly53-readers.yml'
  assert jobs['total_count']==len(jobs['jobs'])==index['total_count']==len(index['artifacts'])==1
  terminal=load('TILLAGE53_READER_TERMINAL_ORIGINAL_HTTP_CUSTODY_V1.json');assert terminal['actual_workflow_source']==SOURCE and terminal['original_run']==RUN and terminal['original_run_conclusion']=='success' and len(terminal['jobs'])==1
  item=terminal['jobs'][0];job=jobs['jobs'][0];data=store.get(item['file'])
  assert job['id']==item['job_id'] and job['head_sha']==SOURCE and job['run_id']==RUN and job['status']=='completed' and job['conclusion']=='success'
  assert H(data)==item['sha256'] and len(data)==item['bytes'] and SOURCE.encode() in data and item['original_HTTP_log_bytes_claimed'] and item['decoded_text_normalized'] is False
  record=load('TILLAGE53_READER_PORTABILITY_ORIGINAL_ARTIFACT_V1.json');api=index['artifacts'][0]
  assert api['id']==record['artifact_id'] and api['name']=='original-tillage-hourly53-independent-readers' and not api['expired'] and api['workflow_run']['head_sha']==SOURCE and api['workflow_run']['id']==RUN
  assert api['digest']=='sha256:'+record['sha256'] and api['size_in_bytes']==record['bytes'] and record['original_API_index_sha256']==H(index_raw) and record['original_HTTP_archive_bytes_claimed'] and record['authorization_not_forwarded_to_signed_blob'] and not record['original_artifact_or_producer_rewritten']
  artifact=Archive(proof,'TILLAGE53_READER_PORTABILITY_ORIGINAL_ARTIFACT_V1',stack);assert artifact.record==record and set(artifact.names)=={'READERS.json'}
  reports=[('nt',load('Windows/READERS.json')),('posix',json.loads(artifact.get('READERS.json')))]
  for platform,q in reports:
   assert q['status']=='TWELVE_ACTUAL_HOURLY53_CONTEXTS_DUAL_HOST_ARCHIVES_LAWS_NATIVE_PUBLIC_SOURCE_CI_PARENT_AND_USER_SCOPE_PASS' and q['actual_reader_source']==SOURCE and q['actual_platform']==platform and q['counts']==COUNTS
   assert q['model_executions']==q['compiler_executions']==q['original_qualified_model_periods_reexecuted']==0
   assert q['parent52']['actual_parent']=='322cc1716fb2b17c1814bede659124979accc9eb' and q['parent52']['old_frozen_owner_executed_on_current_HEAD'] is False and q['parent52']['old_HEAD_or_source_projected'] is False
   assert q['explicit_user_exclusion']['excluded_combination_model_periods']==0 and q['explicit_user_exclusion']['process_attempts']==[]
   assert len(q['Windows']['contexts'])==len(q['Ubuntu']['contexts'])==6 and len(q['original']['accepted'])==6 and len(q['original']['failures'])==16
  for family in ['Windows','Ubuntu']:
   before=reports[0][1][family]['contexts'];after=reports[1][1][family]['contexts'];assert len(before)==len(after)
   for a,b in zip(before,after):
    assert (a['mode'],a['optimization'],a['platform'],a['actual_binary_producer'],a['actual_public_reader'],a['actual_BUILD_sha256'])==(b['mode'],b['optimization'],b['platform'],b['actual_binary_producer'],b['actual_public_reader'],b['actual_BUILD_sha256'])
    assert a['root']==b['root'] and a['science']['budgets']==b['science']['budgets'] and a['science']['native']==b['science']['native'] and a['science']['cold']==b['science']['cold']
  for name in store.names:store.get(name)
 return dict(status='TWELVE_ORIGINAL_HOURLY53_CONTEXTS_READ_ON_WINDOWS_AND_UBUNTU_ORIGINAL_ARTIFACT_API_HTTP_AND_NATIVE_IDENTITIES_PASS',actual_reader_source=SOURCE,actual_run=RUN,actual_original_artifact_id=api['id'],actual_original_artifact_sha256=record['sha256'],counts=COUNTS,reader_platforms=['Windows','Ubuntu'],original_native_root_build_and_producer_identities_exact_between_readers=True,original_source_or_HEAD_projected=False,old_frozen_owner_executed=False,compiler_executions=0,model_executions=0,qualified_full_periods_reexecuted=0)
