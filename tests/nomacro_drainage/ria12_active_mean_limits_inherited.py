"""Read the actual M23 admission, never run its frozen owner on a new HEAD."""
from contextlib import ExitStack
import hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
PARENT='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'
RECEIPT_SOURCE='5a139aea8d4ec3ead69edf22b14dd936aa47fcff'
PREFIX='integration/f-ci/nomacro-complete01/'
STEM='RIA12_ACTIVE_CONSTITUTIVE23_'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


def parent_admission():
    head=git('rev-parse','HEAD').decode().strip();proof=GitArchiveSource(R,head)
    name=STEM+'MERGE_RECEIPT_V1.json';raw=(proof/name).read_bytes()
    assert raw==git('show',RECEIPT_SOURCE+':'+PREFIX+name)
    q=json.loads(raw);assert q['actual_merge']==PARENT and q['canonical_admission'] is True
    assert q['coadmission']['contexts']==1644 and q['coadmission']['short35_contexts']==1534
    assert q['coadmission']['exact_cold_windows']==4872 and q['coadmission']['native_calendar_samples']==7122
    assert q['successful_PR_workflows']==24 and q['successful_PR_checks']==39
    assert q['canonical_push_workflows_success']==4 and q['original_terminal_canonical_logs']==5
    assert q['actual_committed_pushed_negatives']==4 and q['fixed_RC3_changed'] is False
    assert git('rev-parse',PARENT+'^{tree}').decode().strip()==q['whole_tree']
    assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
    for role in ['qualified_candidate','synthetic_merge']:
        assert git('rev-parse',q[role]+'^{tree}').decode().strip()==q['whole_tree']
    with ExitStack() as stack:
        store=Archive(proof,STEM+'ADMISSION_RAW_V1',stack)
        assert store.record['sha256']==q['admission_archive']['sha256']=='d86ef76a11ce8d90a7acf36e3e117d53968440c2b8ba01f7eb8d3a6041c02f09'
        for role in ['PUBLIC','PUBLICATION']:
            name=STEM+'ACTUAL_MERGE1_'+role+'_V1';root='observations/'+name
            observed=json.loads(store.get(root+'.json'))
            assert observed['returncode']==0 and observed['error'] is None and observed['before']==observed['after']
            before=observed['before'];assert before['head']==PARENT and before['tree']==q['whole_tree'] and before['status']==''
            assert before['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*']
            assert len(before['original_project_files'])==56 and not store.get(root+'.stderr.txt')
            for extension,item in q['actual_public_observations'][name]['streams'].items():
                value=store.get(root+'.'+extension);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
        selection=json.loads(store.get('observations/'+STEM+'PR1821_TERMINAL_WORKFLOW_SELECTION_V1.json'))
        assert selection['actual_candidate']==q['qualified_candidate'] and selection['actual_tree']==q['whole_tree']
        for suffix,key,expected,event,producer in [
            ('PR1821_TERMINAL_RUNS_ORIGINAL_API_V1.json','expected_pull_request_workflows',24,'pull_request',q['qualified_candidate']),
            ('PR1821_ACTUAL_MERGE_TERMINAL_CANONICAL_RUNS_ORIGINAL_API_V1.json','expected_canonical_push_workflows',4,'push',PARENT)]:
            runs=json.loads(store.get('observations/'+STEM+suffix))['workflow_runs']
            assert len(runs)==expected and {v['path'] for v in runs}==set(selection[key])
            assert all(v['head_sha']==producer and v['conclusion']=='success' and v['event']==event for v in runs)
        for suffix,count,source in [('PR1821_COMPLETE_ORIGINAL_LOG_CUSTODY_V1.json',39,q['qualified_candidate']),('ACTUAL_MERGE_ORIGINAL_LOG_CUSTODY_V1.json',5,PARENT)]:
            custody=json.loads(store.get('observations/'+STEM+suffix));assert custody['original_bytes_normalized'] is False
            assert len(custody['jobs'])==count
            for record in custody['jobs']:
                assert record['actual_source']==source and record['conclusion']=='success'
                value=store.get('observations/'+record['original_log'])
                assert len(value)==record['bytes'] and SHA(value)==record['sha256']
                root='observations/'+record['original_log'].removesuffix('_ORIGINAL_CI_V1.log')
                job_raw=store.get(root+'_ORIGINAL_API_V1.json');run_raw=store.get(root+'_RUN_ORIGINAL_API_V1.json')
                assert SHA(job_raw)==record['original_job_api_sha256'] and SHA(run_raw)==record['original_run_api_sha256']
                job,run=json.loads(job_raw),json.loads(run_raw)
                assert job['id']==record['job_id'] and job['run_id']==run['id']==record['run_id']
                assert job['head_sha']==run['head_sha']==source and job['conclusion']==run['conclusion']=='success'
                # One historical LOW08-A log did not print the checkout SHA.
                # Preserve that fact; the original job/run API binds its source.
                if record['signed_checkout_printed']:
                    checkout=record.get('actual_signed_checkout',record.get('actual_signed_synthetic'))
                    assert checkout.encode() in value
        # Every manifest member, including original API and negative objects,
        # is re-read. Scientific data stay at their original accepted identities.
        for name in store.names:store.get(name)
    assert git('rev-parse','HEAD').decode().strip()==head
    return dict(status='ACTUAL_M23_CANONICAL_ADMISSION_AND_ALL_ORIGINAL_CUSTODY_BYTES_PASS',actual_current_observer=head,admitted_parent=PARENT,inherited_admitted_contexts=1644,inherited_short35_contexts=1534,inherited_exact_cold_windows=4872,inherited_native_calendar_samples=7122,actual_public_and_ordinary_publication_pass=True,original_PR_successful_workflows=24,original_PR_successful_checks=39,original_canonical_successful_workflows=4,original_terminal_logs_verified=44,all_original_admission_members_verified=True,old_scientific_or_BUILD_identities_rebound=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(parent_admission(),indent=2))
