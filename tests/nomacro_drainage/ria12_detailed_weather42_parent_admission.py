"""Read genuine stock_precision40 canonical admission without projecting its frozen owner."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,re,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PARENT='be576dd85e48e7d61366231c1bc5743c7238d0d7'
ADMISSION='e741cd33843fa4d0974a96753adf537b01fdca6d'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def parent_admission(current):
 proof=GitArchiveSource(R,ADMISSION);raw=(proof/'AQUIFER_STOCK_PRECISION40_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(raw)
 assert q['actual_merge']==PARENT and q['canonical_admission'] is True and q['actual_PR']==1834
 assert q['previous_canonical']=='e59b1d01296579f7c5eb539d0a2e94d4510afb3a'
 C=q['qualified_candidate'];S=q['synthetic_merge'];assert C=='525e3dff12a23f25fc348edaf9c10719911c956c' and S=='4105e60e303b182a12bab774494475da01a0556c'
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C]
 for ref in [PARENT,C,S]:assert git('rev-parse',ref+'^{tree}').decode().strip()==q['whole_tree']
 assert (q['successful_PR_workflows'],q['successful_PR_checks'],q['skipped_PR_checks'])==(16,31,15)
 assert (q['canonical_push_workflows_success'],q['original_terminal_PR_logs'],q['original_terminal_canonical_logs'])==(6,31,7)
 assert q['actual_committed_pushed_current_negatives']==4 and q['actual_negative_guard_whole_body_equal_except_literal_anchor'] is True
 assert q['actual_default_coadmitted_contexts']==1988 and q['corrected_reference_contexts_separate_from_default']==12
 assert (q['actual_new_numerical_policy_full_contexts'],q['actual_primary_days'],q['actual_cold_windows'],q['actual_compiled_native_refusals'],q['actual_public_native_endpoints'])==(8,8768,56,520,32)
 assert q['functional_completeness']=='PARTIAL_DENOMINATOR_UNKNOWN' and q['scientific_equivalence']=='NOT_QUALIFIED'
 assert q['fixed_RC3_changed'] is q['old_SOURCE_BUILD_or_reader_identities_rebound'] is q['active_SWTILL_input_admitted'] is False
 for name in ['AQUIFER_STOCK_PRECISION40_MERGE_RECEIPT_V1.json','AQUIFER_STOCK_PRECISION40_ADMISSION_RAW_V1.json','AQUIFER_STOCK_PRECISION40_ADMISSION_RAW_V1.zip']:assert (current/name).read_bytes()==(proof/name).read_bytes(),'Changed exact accepted parent admission bytes: '+name
 logs=0;direct=0;parent_science=None
 with ExitStack() as stack:
  admitted=Archive(proof,'AQUIFER_STOCK_PRECISION40_ADMISSION_RAW_V1',stack);assert admitted.record['sha256']==q['admission_archive']['sha256']=='555bcd4847c4fd53eabddaff946bc8f5ed94803be32b3b05c83545100c552f99'
  prior=Archive(proof,'AQUIFER_STOCK_PRECISION40_PREMERGE_CUSTODY_RAW_V1',stack);assert prior.record['sha256']==q['premerge_archive_sha256']=='b18df8ea78a051c85c405d4847bd88fd4fdab466c1b65ccf6ffb95f286f4e209'
  for mode in ['PUBLIC','PUBLICATION']:
   stem='AQUIFER_STOCK_PRECISION40_ACTUAL_MERGE1_'+mode+'_V1';value=json.loads(admitted.get(stem+'.json'))
   assert value['returncode']==0 and value['error'] is None and value['before']==value['after']
   before=value['before'];assert before['head']==PARENT and before['tree']==q['whole_tree'] and before['status']==''
   assert before['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(before['original_project_files'])==56
   assert value['compiler_executions']==value['model_executions']==0 and not admitted.get(stem+'.stderr.txt')
   if mode=='PUBLIC':
    stdout=admitted.get(stem+'.stdout.txt');observed=json.loads(stdout[stdout.index(b'{'):]);assert observed['status']=='BOUNDED_RIA12_AQUIFER_STOCK_PRECISION_COMMITTED_RECEIPTS_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS'
    parent_science=observed['independent_science_and_original_custody']
   if mode=='PUBLICATION':
    assert value['ordinary_python_default_dont_write_bytecode'] is False and value['child_bytecode_environment_variables_absent'] is True
    assert b'PUBLICATION_REPLAY_SELECTED=false' in admitted.get(stem+'.stdout.txt')
  for store,name,count,source,workflows in [(prior,'AQUIFER_STOCK_PRECISION40_PR_FINAL_SUCCESS_ORIGINAL_LOG_CUSTODY_V1.json',31,C,16),(admitted,'AQUIFER_STOCK_PRECISION40_ACTUAL_MERGE_SUCCESS_ORIGINAL_LOG_CUSTODY_V1.json',7,PARENT,6)]:
   custody=json.loads(store.get(name));assert len(custody['jobs'])==count and custody['workflow_count']==workflows and custody['original_bytes_normalized'] is False
   for item in custody['jobs']:
    assert item['actual_source']==source and item['conclusion']=='success'
    expected=S if source==C else PARENT;assert item['actual_synthetic_or_merge']==expected
    original=store.get(item['original_log']);assert len(original)==item['bytes'] and SHA(original)==item['sha256']
    prefix=item['original_log'].removesuffix('_ORIGINAL_CI_V1.log');jobraw=store.get(prefix+'_ORIGINAL_API_V1.json');runraw=store.get(prefix+'_RUN_ORIGINAL_API_V1.json')
    assert SHA(jobraw)==item['original_job_api_sha256'] and SHA(runraw)==item['original_run_api_sha256']
    job,run=json.loads(jobraw),json.loads(runraw);assert job['id']==item['job_id'] and job['run_id']==run['id']==item['run_id']
    assert job['head_sha']==run['head_sha']==source and job['conclusion']==run['conclusion']=='success'
    if item['exact_checkout_printed_in_original_log']:assert expected.encode() in original
    else:
     assert source==C and run['path']=='.github/workflows/f-mig431-low08a-qualification.yml' and job['name']=='qualify'
     assert b'ref: ${{ github.event.pull_request.head.sha || github.sha }}' in git('show',C+':'+run['path'])
     assert ('git checkout --progress --force '+C).encode() in original;direct+=1
    logs+=1
  controls=json.loads(prior.get('AQUIFER_STOCK_PRECISION40_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V1.json'))
  assert controls['status']=='FOUR_GENUINE_CURRENT_COMMITTED_PUSHED_NEGATIVES_EXACT_DELTAS_SAME_OWNER_BODY_AND_EXPECTED_PUBLIC_REFUSALS_PASS'
  assert controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'}
  owner='tests/nomacro_drainage/aquifer_stock_precision40_verify.py';normalize=lambda b:re.sub(br"(?m)^SEALED='[0-9a-f]{40}'$",b"SEALED='ACTUAL_ANCHOR'",b)
  for item in controls['controls']:
   head,anchor=item['actual_head'],item['actual_anchor'];assert git('show','-s','--format=%P',head).decode().split()==[anchor]
   assert git('show','-s','--format=%P',anchor).decode().split()==[C] and SHA(git('cat-file','commit',head))==item['actual_HEAD_commit_SHA256']
   assert normalize(git('show',head+':'+owner))==normalize(git('show',C+':'+owner))
   assert set(git('diff','--name-only',C,head).decode().splitlines())=={item['path'],owner}
   for ref,key in [(C,'actual_original_indexed_sha256'),(head,'actual_mutant_indexed_sha256')]:assert SHA(git('show',ref+':'+item['path']))==item[key]
  scope=json.loads(prior.get('AQUIFER_STOCK_PRECISION40_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V1.json'))
  assert scope['before']==scope['after'] and scope['returncode']==0 and b'PUBLICATION_REPLAY_SELECTED=true' in prior.get('AQUIFER_STOCK_PRECISION40_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V1.stdout.txt')
  for store in [admitted,prior]:
   for name in store.names:store.get(name)
 assert direct==1 and logs==38
 return dict(status='GENUINE_STOCK_PRECISION40_CANONICAL_PUBLIC_PUBLICATION38_ORIGINAL_CI_LOGS_AND_FOUR_SAME_BODY_CONTROLS_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_receipt_sha256=SHA(raw),actual_parent_public_science_source=PARENT,inherited_parent_science=parent_science,actual_terminal_original_logs=logs,actual_explicit_candidate_checkout_jobs=direct,inherited_default_contexts=1988,corrected_reference_contexts=12,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)
