"""Read genuine root28 canonical admission without executing its frozen owner."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PARENT='63a6b5741dbd9ddb551025f4aceedfa32794f131'
ADMISSION='f309519e2036f7ef43c6bb781462b9895aa9a98b'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def parent_admission(current):
 proof=GitArchiveSource(R,ADMISSION);name='ROOT_CONCENTRATION28_MERGE_RECEIPT_V1.json';raw=(proof/name).read_bytes();q=json.loads(raw)
 assert q['actual_merge']==PARENT and q['canonical_admission'] is True
 assert q['previous_canonical']=='03ed8c1158115a7d949c5b9ab1abb551bd438af3'
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
 for key in ['actual_merge','qualified_candidate','synthetic_merge']:assert git('rev-parse',q[key]+'^{tree}').decode().strip()==q['whole_tree']
 assert (q['successful_PR_workflows'],q['successful_PR_checks'],q['skipped_PR_checks'])==(25,40,17)
 assert (q['canonical_push_workflows_success'],q['original_terminal_PR_logs'],q['original_terminal_canonical_logs'])==(6,40,7)
 assert q['actual_committed_pushed_current_negatives']==4 and q['actual_negative_guard_whole_body_equal_to_actual_canonical'] is True
 assert q['actual_default_coadmitted_contexts']==1988 and q['corrected_reference_contexts_separate_from_default']==12
 assert q['functional_completeness']=='PARTIAL' and q['scientific_equivalence']=='NOT_QUALIFIED' and q['fixed_RC3_changed'] is False
 assert q['old_SOURCE_BUILD_or_reader_identities_rebound'] is False and q['kernel_and_global_B1_manifest_changed'] is False
 for name in ['ROOT_CONCENTRATION28_MERGE_RECEIPT_V1.json','ROOT_CONCENTRATION28_ADMISSION_RAW_V1.json','ROOT_CONCENTRATION28_ADMISSION_RAW_V1.zip']:assert (current/name).read_bytes()==(proof/name).read_bytes()
 logs=0;explicit_head_checkouts=0
 with ExitStack() as stack:
  admitted=Archive(proof,'ROOT_CONCENTRATION28_ADMISSION_RAW_V1',stack)
  assert admitted.record['sha256']==q['admission_archive']['sha256']=='88f23ee17d483d20b674a8dc0919e5bb98e5388303167d21c0829a9e50881fcb'
  for mode in ['PUBLIC','PUBLICATION']:
   stem='ROOT_CONCENTRATION28_ACTUAL_MERGE1_'+mode+'_V1';observed=json.loads(admitted.get(stem+'.json'))
   assert observed['returncode']==0 and observed['error'] is None and observed['before']==observed['after']
   before=observed['before'];assert before['head']==PARENT and before['tree']==q['whole_tree'] and before['status']==''
   assert before['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(before['original_project_files'])==56
   assert observed['compiler_executions']==observed['model_executions']==0 and not admitted.get(stem+'.stderr.txt')
   if mode=='PUBLICATION':assert b'PUBLICATION_REPLAY_SELECTED=false' in admitted.get(stem+'.stdout.txt')
  prior=Archive(proof,'ROOT_CONCENTRATION28_PR_SUCCESS_RAW_V1',stack);assert prior.record['sha256']=='1fecb44048e3de72d99ad7bd3640d8170cb55f9c361afeb39306f8d0acf3893f'
  for store,name,count,source,workflows in [(prior,'ROOT_CONCENTRATION28_PR_FINAL_SUCCESS_ORIGINAL_LOG_CUSTODY_V1.json',40,q['qualified_candidate'],25),(admitted,'ROOT_CONCENTRATION28_ACTUAL_MERGE_SUCCESS_ORIGINAL_LOG_CUSTODY_V1.json',7,PARENT,6)]:
   custody=json.loads(store.get(name));assert len(custody['jobs'])==count and custody['workflow_count']==workflows and custody['original_bytes_normalized'] is False
   for item in custody['jobs']:
    assert item['actual_source']==source and item['conclusion']=='success'
    expected_checkout=q['synthetic_merge'] if source==q['qualified_candidate'] else PARENT
    assert item['actual_synthetic_or_merge']==expected_checkout
    original=store.get(item['original_log']);assert len(original)==item['bytes'] and SHA(original)==item['sha256']
    prefix=item['original_log'].removesuffix('_ORIGINAL_CI_V1.log');job_raw=store.get(prefix+'_ORIGINAL_API_V1.json');run_raw=store.get(prefix+'_RUN_ORIGINAL_API_V1.json')
    assert SHA(job_raw)==item['original_job_api_sha256'] and SHA(run_raw)==item['original_run_api_sha256']
    job,run=json.loads(job_raw),json.loads(run_raw);assert job['id']==item['job_id'] and job['run_id']==run['id']==item['run_id']
    assert job['head_sha']==run['head_sha']==source and job['conclusion']==run['conclusion']=='success'
    if item['exact_checkout_printed_in_original_log'] is True:
     assert expected_checkout.encode() in original
    else:
     assert item['exact_checkout_printed_in_original_log'] is False and source==q['qualified_candidate']
     assert run['path']=='.github/workflows/f-mig431-low08a-qualification.yml' and job['name']=='qualify'
     workflow=git('show',source+':'+run['path'])
     assert b'ref: ${{ github.event.pull_request.head.sha || github.sha }}' in workflow
     assert ('git checkout --progress --force '+source).encode() in original and source.encode() in original
     explicit_head_checkouts+=1
    logs+=1
  controls=Archive(proof,'ROOT_CONCENTRATION28_CURRENT_NEGATIVE_CUSTODY_RAW_V2',stack);assert controls.record['sha256']=='e3a656b8e53ffb9ca968bdfb1fb3dd89a61410c927165393cacf4c88d42fae74'
  for store in [admitted,prior,controls]:
   for name in store.names:store.get(name)
 assert explicit_head_checkouts==1
 return dict(actual_explicit_PR_head_checkout_jobs=explicit_head_checkouts,status='GENUINE_ROOT28_MERGE_PUBLIC_PUBLICATION47_ORIGINAL_CI_LOGS_AND_CURRENT_CONTROL_CUSTODY_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_receipt_sha256=SHA(raw),actual_terminal_original_logs=logs,inherited_default_contexts=1988,corrected_reference_contexts=12,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)
