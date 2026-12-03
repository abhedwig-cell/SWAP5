"""Read genuine47 admission; never run its frozen owner on48HEAD."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,re,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PARENT='a49169998b7460cfd72d248b5a450129bad7178f'
ADMISSION='9cd42ff3bfc31cd1b62373f3a909d8c0ccc2056e'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)

def parent_admission(current):
 proof=GitArchiveSource(R,ADMISSION);raw=(proof/'TILLAGE47_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(raw)
 assert q['canonical_admission'] and q['actual_PR']==1840 and q['actual_merge']==PARENT
 C,S=q['qualified_candidate'],q['synthetic_merge'];assert C=='131f9131b0766ed778f5213be1fdeb5aa65736ab' and S=='fda845578e1102b132649e2f0f775c5a4cd35055'
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C] and q['previous_canonical']=='90e18e06c81900bc385bf6d4f5201005d5749cfa'
 for ref in (PARENT,C,S):assert git('rev-parse',ref+'^{tree}').decode().strip()==q['whole_tree']
 assert (q['successful_PR_workflows'],q['successful_PR_checks'],q['skipped_PR_checks'])==(14,28,17)
 assert (q['successful_canonical_push_workflows'],q['successful_canonical_push_jobs'],q['skipped_canonical_push_jobs'])==(4,5,16)
 assert (q['actual_host_contexts'],q['actual_primary_days'],q['actual_cold_windows'],q['actual_compiled_native_refusals'],q['actual_public_interface_endpoints'],q['actual_early_whole_public_refusals'])==(84,2940,684,708,240,180)
 assert q['synthetic_management_and_matching_user_authorized'] and q['authentic_historical_field_case'] is False and q['original_source_BUILD_or_reader_identities_rebound'] is False
 assert q['scientific_equivalence']=='NOT_QUALIFIED' and q['functional_completeness']=='PARTIAL_DENOMINATOR_UNKNOWN' and q['fixed_RC3_changed'] is False
 for name in ('TILLAGE47_MERGE_RECEIPT_V1.json','TILLAGE47_ADMISSION_RAW_V1.json','TILLAGE47_ADMISSION_RAW_V1.zip'):assert (current/name).read_bytes()==(proof/name).read_bytes(),'Changed exact accepted parent admission bytes: '+name
 assert len(q['qualified_raw_records'])==10
 for name,item in q['qualified_raw_records'].items():
  payload=git('show',PARENT+':integration/f-ci/nomacro-complete01/'+name+'.json');record=json.loads(payload)
  assert SHA(payload)==item['manifest_sha256'] and record['sha256']==item['sha256'] and record['bytes']==item['bytes']
 logs=0;direct=0;http_logs=0;connector_logs=0;parent_science=None
 with ExitStack() as stack:
  admitted=Archive(proof,'TILLAGE47_ADMISSION_RAW_V1',stack);source=Archive(proof,'TILLAGE47_CURRENT_SOURCE_ADMISSION_CONTROLS_RAW_V1',stack);ci=Archive(proof,'TILLAGE47_PREMERGE_CI_CUSTODY_RAW_V1',stack)
  assert admitted.record['sha256']==q['admission_archive']['sha256']=='c7f17798f36264dbe3c579046ce7df98c5b61d40eaa7e24eca57b5b198446d08'
  assert source.record['sha256']==q['current_source_controls_archive_sha256']=='a10e7963e31066b04e919422abefc66c1cb4c085b1687eac98663e7139966ce8'
  assert ci.record['sha256']==q['premerge_CI_archive_sha256']=='098a5fa5ac9c502786670aaabbe56e3050a0da9ef4fd93825e6f4d73d3da5a25'
  for store,label,ref in [(source,'CURRENT_SOURCE02',C),(admitted,'ACTUAL_MERGE1',PARENT)]:
   for mode in ('PUBLIC','PUBLICATION'):
    stem='TILLAGE47_'+label+'_'+mode+'_V1';value=json.loads(store.get(stem+'.json'));stdout=store.get(stem+'.stdout.txt')
    assert value['returncode']==0 and value['error'] is None and value['before']==value['after'] and value['before']['head']==ref and value['before']['tree']==q['whole_tree'] and value['before']['status']=='' and value['compiler_executions']==value['model_executions']==0 and not store.get(stem+'.stderr.txt')
    if mode=='PUBLIC':
     result=json.loads(stdout[stdout.index(b'{'):]);assert result['status']=='BOUNDED_GENERAL_CALENDAR_TILLAGE_CURRENT_READER_AND_TRUE_PARENT_ADMISSION_PASS' and result['actual_current_source']['source_or_HEAD_projected'] is False
     if ref==PARENT:parent_science=result['independent_science_and_original_custody']
    else:assert value['ordinary_python_default_dont_write_bytecode'] is False and value['child_bytecode_environment_variables_absent'] and b'PUBLICATION_REPLAY_SELECTED=false' in stdout
  for store,label,count,ref,workflows in [(ci,'PR_FINAL_SUCCESS',28,C,14),(admitted,'CANONICAL_FINAL_SUCCESS',5,PARENT,4)]:
   custody=json.loads(store.get('TILLAGE47_'+label+'_EXPLICIT_DECODED_LOG_CUSTODY_V1.json'));assert custody['actual_source']==ref and custody['workflow_count']==workflows and len(custody['jobs'])==count and custody['decoded_text_not_claimed_as_direct_HTTP_response']
   for item in custody['jobs']:
    prefix='TILLAGE47_'+label;jobraw=store.get(prefix+'_JOB_'+str(item['job_id'])+'_ORIGINAL_API_V1.json');runraw=store.get(prefix+'_RUN_'+str(item['run_id'])+'_ORIGINAL_API_V1.json');j,r=json.loads(jobraw),json.loads(runraw)
    assert SHA(jobraw)==item['original_job_api_sha256'] and SHA(runraw)==item['original_run_api_sha256'] and j['head_sha']==r['head_sha']==ref and j['run_id']==r['id']==item['run_id'] and j['conclusion']==r['conclusion']=='success'
    decoded=store.get(item['decoded_UTF8_log']);assert len(decoded)==item['bytes'] and SHA(decoded)==item['sha256'] and item['decoded_text_normalized'] is False
    payload=store.get(item['original_transport_custody']);assert SHA(payload)==item['original_transport_custody_sha256'];transport=json.loads(payload)
    if item['original_HTTP_log_bytes_claimed']:
     assert item['transport']=='DIRECT_OFFICIAL_HTTP_BYTES' and transport['response_status']==200 and transport['original_HTTP_log_bytes_claimed'] and transport['job_id']==item['job_id']
     assert store.get(item['original_transport_custody'].removesuffix('.json')+'.log')==decoded;http_logs+=1
    else:
     assert item['transport']=='CONNECTOR_DECODED_UNICODE_EXPLICIT_UTF8' and transport['original_HTTP_response_bytes_claimed'] is False
     captured=next(v['content'] for v in transport['captures'] if v['job']==item['job_id']);assert captured.encode('utf-8')==decoded;connector_logs+=1
    if ref==C and item['workflow']=='.github/workflows/f-mig431-low08a-qualification.yml':assert item['actual_execution_checkout']==C and ('git checkout --progress --force '+C).encode() in decoded;direct+=1
    else:expected=S if ref==C else PARENT;assert item['actual_execution_checkout']==expected and expected.encode() in decoded
    logs+=1
  controls=json.loads(source.get('TILLAGE47_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V1.json'));assert controls['actual_candidate']==C and controls['status']=='FOUR_GENUINE_CURRENT_COMMITTED_PUSHED_NEGATIVES_EXACT_DELTAS_SAME_OWNER_BODY_AND_EXPECTED_PUBLIC_REFUSALS_PASS' and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'}
  owner='tests/nomacro_drainage/active_tillage47_verify.py';normalize=lambda b:re.sub(br"(?m)^SEALED='[0-9a-f]{40}'$",b"SEALED='ACTUAL_ANCHOR'",b)
  for item in controls['controls']:
   head,anchor=item['actual_head'],item['actual_anchor'];assert git('show','-s','--format=%P',head).decode().split()==[anchor] and git('show','-s','--format=%P',anchor).decode().split()==[C]
   assert SHA(git('cat-file','commit',head))==item['actual_HEAD_commit_SHA256'] and normalize(git('show',head+':'+owner))==normalize(git('show',C+':'+owner))
   assert set(git('diff','--name-only',C,head).decode().splitlines())=={item['path'],owner}
   for ref,key in [(C,'actual_original_indexed_sha256'),(head,'actual_mutant_indexed_sha256')]:assert SHA(git('show',ref+':'+item['path']))==item[key]
  negative=json.loads(source.get('TILLAGE47_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V1.json'));assert negative['before']==negative['after'] and negative['returncode']==0 and b'PUBLICATION_REPLAY_SELECTED=true' in source.get('TILLAGE47_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V1.stdout.txt')
  for store in (admitted,source,ci):
   for name in store.names:store.get(name)
 assert logs==33 and direct==1 and parent_science and (connector_logs,http_logs)==(31,2)
 return dict(status='GENUINE_UNIFORM_HORIZON_TILLAGE47_CANONICAL_PUBLIC_PUBLICATION_33_EXPLICIT_MIXED_LOGS_AND_FOUR_SAME_BODY_CONTROLS_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_receipt_sha256=SHA(raw),actual_terminal_successful_jobs=logs,direct_candidate_PR_jobs=direct,CI_logs_explicit_mixed_transport=True,actual_connector_decoded_logs=connector_logs,actual_original_HTTP_logs=http_logs,inherited_parent_science=parent_science,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)

if __name__=='__main__':
 q=parent_admission(GitArchiveSource(R,git('rev-parse','HEAD').decode().strip()));print(q['status'],q['actual_terminal_successful_jobs'])
