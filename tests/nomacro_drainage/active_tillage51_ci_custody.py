"""Verify official terminal APIs, original HTTP logs and actual artifact digests."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
DATA='c5fd3f88993baa5bb1ba61af29d70ce9a8726082'
SOURCE='103c16199ec146d5e74c1947c8eec83770e5de63'
RUN=47115090872
H=lambda raw:hashlib.sha256(raw).hexdigest()

def audit(proof=None):
    proof=proof or GitArchiveSource(R,DATA)
    with ExitStack() as stack:
        store=Archive(proof,'TILLAGE51_PORTABLE_TERMINAL_ORIGINAL_HTTP_AND_PREFLIGHT_RAW_V1',stack)
        assert store.record['sha256']=='35be5345129b6f03d4dcfe85872a533ba56e16410dca37c067427b34501fcf5c'
        load=lambda name:json.loads(store.get(name))
        run=load('TILLAGE51_PORTABLE_TERMINAL_RUN_ORIGINAL_API_V1.json')
        jobs=load('TILLAGE51_PORTABLE_TERMINAL_JOBS_ORIGINAL_API_V1.json')
        artifacts_raw=store.get('TILLAGE51_PORTABLE_TERMINAL_ARTIFACTS_ORIGINAL_API_V1.json')
        artifacts=json.loads(artifacts_raw)
        assert run['id']==RUN and run['head_sha']==SOURCE and run['status']=='completed' and run['conclusion']=='success'
        assert run['event']=='push' and run['head_branch']=='codex/nomacro-tillage-temperature51-portable' and run['run_attempt']==1
        assert run['path']=='.github/workflows/nomacro-tillage-temperature51.yml'
        assert jobs['total_count']==len(jobs['jobs'])==artifacts['total_count']==len(artifacts['artifacts'])==2
        terminal=load('TILLAGE51_PORTABLE_TERMINAL_ORIGINAL_HTTP_CUSTODY_V1.json')
        assert terminal['actual_workflow_source']==SOURCE and terminal['original_run']==RUN and terminal['original_run_conclusion']=='success'
        assert len(terminal['jobs'])==2
        for item in terminal['jobs']:
            job=next(j for j in jobs['jobs'] if j['id']==item['job_id'])
            assert job['head_sha']==SOURCE and job['run_id']==RUN and job['conclusion']=='success' and job['status']=='completed'
            raw=store.get(item['file']);assert len(raw)==item['bytes'] and H(raw)==item['sha256'] and SOURCE.encode() in raw
            assert item['original_HTTP_log_bytes_claimed'] and item['decoded_text_normalized'] is False
        records=[]
        for opt in ('O0','O2'):
            stem='TILLAGE51_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1'
            record=json.loads((proof/(stem+'.json')).read_bytes())
            api=next(a for a in artifacts['artifacts'] if a['id']==record['artifact_id'])
            assert api['name']=='original-tillage-temperature51-full-'+opt and not api['expired']
            assert api['workflow_run']['head_sha']==SOURCE and api['workflow_run']['id']==RUN
            assert api['digest']=='sha256:'+record['sha256'] and api['size_in_bytes']==record['bytes']
            assert record['actual_workflow_source']==record['actual_observed_producer_source']==SOURCE and record['original_run_id']==RUN
            assert record['original_API_index_sha256']==H(artifacts_raw) and record['original_HTTP_archive_bytes_claimed']
            assert record['authorization_not_forwarded_to_signed_blob'] and not record['archive_or_original_SOURCE_BUILD_native_metadata_rewritten']
            records.append(dict(optimization=opt,artifact_id=api['id'],bytes=record['bytes'],sha256=record['sha256']))
        for name in store.names:store.get(name)
    return dict(status='BOTH_ORIGINAL_UBUNTU51_TERMINAL_SUCCESS_APIS_HTTP_AND_ARTIFACT_DIGESTS_PASS',actual_run=RUN,actual_source=SOURCE,successful_jobs=2,original_artifacts=records,decoded_logs_claimed_as_original=False,model_executions=0,compiler_executions=0)
