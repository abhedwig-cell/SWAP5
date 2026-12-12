"""Read actual M27 admission at its immutable retained source, without HEAD projection."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PARENT='03ed8c1158115a7d949c5b9ab1abb551bd438af3'
ADMISSION='ab2e90ac369724447f8c9abe9d89c8b7114d5b6f'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def parent_admission(current):
    proof=GitArchiveSource(R,ADMISSION)
    receipt_raw=(proof/'RIA_AQUIFER27_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(receipt_raw)
    assert q['actual_merge']==PARENT and q['canonical_admission'] is True
    assert q['previous_canonical']=='306589fea3353cde0fe61d04d018d3bf93cef759'
    assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
    for key in ['actual_merge','qualified_candidate','synthetic_merge']:assert git('rev-parse',q[key]+'^{tree}').decode().strip()==q['whole_tree']
    assert (q['successful_PR_workflows'],q['successful_PR_checks'],q['skipped_PR_checks'])==(15,30,17)
    assert (q['canonical_push_workflows_success'],q['original_terminal_PR_logs'],q['original_terminal_canonical_logs'])==(4,30,5)
    assert q['actual_committed_pushed_negatives']==4 and q['actual_negative_guard_whole_body_equal_except_literal_source_anchor'] is True
    assert q['functional_completeness']=='PARTIAL' and q['scientific_equivalence']=='NOT_QUALIFIED' and q['fixed_RC3_changed'] is False
    assert q['actual_nonzero_soil_aquifer_exchange_days']==0 and q['active_exchange_trajectory_coverage_claimed'] is False
    assert [q['coadmission'][k] for k in ['contexts','short35_contexts','exact_cold_windows','native_calendar_samples']]==[1988,1878,5904,7122]
    logs=0
    with ExitStack() as stack:
        store=Archive(proof,'RIA_AQUIFER27_ADMISSION_RAW_V1',stack)
        assert store.record['sha256']==q['admission_archive']['sha256']=='4bb6fa3e1415143cba5406155c493d4f3a431a6506818260e3a4960edcfc6477'
        for mode in ['PUBLIC','PUBLICATION']:
            stem='RIA_AQUIFER27_ACTUAL_MERGE1_'+mode+'_V1';root='observations/'+stem
            observed=json.loads(store.get(root+'.json'));assert observed['returncode']==0 and observed['error'] is None and observed['before']==observed['after']
            before=observed['before'];assert before['head']==PARENT and before['tree']==q['whole_tree'] and before['status']==''
            assert before['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(before['original_project_files'])==56
            assert not store.get(root+'.stderr.txt')
            for ext,item in q['actual_public_observations'][stem]['streams'].items():
                raw=store.get(root+'.'+ext);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
            if mode=='PUBLICATION':assert b'PUBLICATION_REPLAY_SELECTED=false' in store.get(root+'.stdout.txt')
        selection=json.loads(store.get('observations/RIA_AQUIFER27_EXPECTED_WORKFLOWS_V1.json'))
        for name,key,count,event,producer in [
            ('RIA_AQUIFER27_PR1826_PREMERGE_RUNS_ORIGINAL_API_V1.json','expected_pull_request_workflows',15,'pull_request',q['qualified_candidate']),
            ('RIA_AQUIFER27_PR1826_ACTUAL_MERGE_TERMINAL_CANONICAL_RUNS_ORIGINAL_API_V1.json','expected_canonical_push_workflows',4,'push',PARENT)]:
            runs=json.loads(store.get('observations/'+name))['workflow_runs'];assert len(runs)==count
            assert {x['path'] for x in runs}==set(selection[key])
            assert all(x['head_sha']==producer and x['conclusion']=='success' and x['event']==event for x in runs)
        for name,count,producer in [('RIA_AQUIFER27_PR1826_FINAL_SUCCESS_ORIGINAL_LOG_CUSTODY_V1.json',30,q['qualified_candidate']),('RIA_AQUIFER27_ACTUAL_MERGE_ORIGINAL_LOG_CUSTODY_V1.json',5,PARENT)]:
            custody=json.loads(store.get('observations/'+name));assert len(custody['jobs'])==count and custody['original_bytes_normalized'] is False
            for item in custody['jobs']:
                assert item['actual_source']==producer and item['conclusion']=='success'
                raw=store.get('observations/'+item['original_log']);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
                prefix='observations/'+item['original_log'].removesuffix('_ORIGINAL_CI_V1.log')
                job_raw=store.get(prefix+'_ORIGINAL_API_V1.json');run_raw=store.get(prefix+'_RUN_ORIGINAL_API_V1.json')
                assert SHA(job_raw)==item['original_job_api_sha256'] and SHA(run_raw)==item['original_run_api_sha256']
                job,run=json.loads(job_raw),json.loads(run_raw);assert job['id']==item['job_id'] and job['run_id']==run['id']==item['run_id']
                assert job['head_sha']==run['head_sha']==producer and job['conclusion']==run['conclusion']=='success';logs+=1
        for name in store.names:store.get(name)
    return dict(status='ACTUAL_M27_ADMISSION_AND_ALL_ORIGINAL_REGISTERED_PUBLIC_PUBLICATION_AND_CI_BYTES_PASS',
        admitted_parent=PARENT,actual_retained_admission=ADMISSION,receipt_sha256=SHA(receipt_raw),inherited_admitted_contexts=1988,
        inherited_short35_contexts=1878,inherited_exact_cold_windows=5904,inherited_native_calendar_samples=7122,
        original_terminal_logs_verified=logs,old_frozen_owner_executed_on_current_HEAD=False,
        old_HEAD_or_source_projected=False,unchanged_model_periods_replayed=0,compiler_executions=0,model_executions=0)
