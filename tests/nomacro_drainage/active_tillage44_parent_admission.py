"""Read genuine43 canonical admission without executing its frozen owner on44HEAD."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
PARENT='acc76e66f62f85d0dce97d4d58d8734420762c78';ADMISSION='ab7d1b3f7db4c69699b4812260f31d2254058d06';SHA=lambda b:hashlib.sha256(b).hexdigest();git=lambda *a:subprocess.check_output(['git',*a],cwd=R)

def parent_admission(current):
 proof=GitArchiveSource(R,ADMISSION);raw=(proof/'TILLAGE43_MERGE_RECEIPT_V1.json').read_bytes();q=json.loads(raw);assert q['canonical_admission'] and q['actual_PR']==1836 and q['actual_merge']==PARENT
 C=q['qualified_candidate'];S=q['synthetic_merge'];assert C=='fbff2a21a6596dff4a398f51cdb393d35a638a12' and S=='6d74eeba0d4672840171c071ecfc3cabaacc44e8'
 assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']==[q['previous_canonical'],C] and q['previous_canonical']=='917126076a371ab8f4a0cf1ad89fa5c910dd0656'
 for ref in (PARENT,C,S):assert git('rev-parse',ref+'^{tree}').decode().strip()==q['whole_tree']
 assert (q['successful_PR_workflows'],q['successful_PR_checks'],q['skipped_PR_checks'])==(17,32,17)
 assert (q['canonical_push_workflows_success'],q['original_terminal_PR_logs'],q['original_terminal_canonical_logs'])==(6,32,7)
 assert (q['actual_host_contexts'],q['actual_primary_days'],q['actual_cold_windows'],q['actual_compiled_native_refusals'],q['actual_public_interface_endpoints'],q['actual_early_whole_public_refusals'])==(44,1540,136,124,48,36)
 assert q['synthetic_management_and_matching_user_authorized'] and q['authentic_historical_field_case'] is False
 assert q['functional_completeness']=='PARTIAL_DENOMINATOR_UNKNOWN' and q['scientific_equivalence']=='NOT_QUALIFIED' and q['fixed_RC3_changed'] is False and q['old_SOURCE_BUILD_or_reader_identities_rebound'] is False
 for name in ['TILLAGE43_MERGE_RECEIPT_V1.json','TILLAGE43_ADMISSION_RAW_V1.json','TILLAGE43_ADMISSION_RAW_V1.zip']:assert (current/name).read_bytes()==(proof/name).read_bytes(),'Changed exact accepted parent admission bytes: '+name
 logs=0;direct=0;parent_science=None
 with ExitStack() as stack:
  admitted=Archive(proof,'TILLAGE43_ADMISSION_RAW_V1',stack);prior=Archive(proof,'TILLAGE43_PREMERGE_CUSTODY_RAW_V1',stack)
  assert admitted.record['sha256']==q['admission_archive']['sha256']=='6675feec32e681df698b515be2d5d9bbc09f38a3de471d507903d2bf0662f1da'
  assert prior.record['sha256']==q['premerge_archive_sha256']=='cab93d961f612b92085dfd86e2693159ec6765eead4cbfbe9516031e8fe27284'
  for mode in ('PUBLIC','PUBLICATION'):
   stem='TILLAGE43_ACTUAL_MERGE1_'+mode+'_V1';value=json.loads(admitted.get(stem+'.json'));assert value['returncode']==0 and value['error'] is None and value['before']==value['after'] and value['before']['head']==PARENT and value['before']['tree']==q['whole_tree'] and value['before']['status']==''
   assert value['compiler_executions']==value['model_executions']==0 and not admitted.get(stem+'.stderr.txt')
   if mode=='PUBLIC':
    stdout=admitted.get(stem+'.stdout.txt');observed=json.loads(stdout[stdout.index(b'{'):]);assert observed['status']=='BOUNDED_ACTIVE_TILLAGE_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS';parent_science=observed['independent_science_and_original_custody']
   else:assert value['ordinary_python_default_dont_write_bytecode'] is False and value['child_bytecode_environment_variables_absent'] and b'PUBLICATION_REPLAY_SELECTED=false' in admitted.get(stem+'.stdout.txt')
  for store,label,count,source,workflows in [(prior,'PR_FINAL_SUCCESS',32,C,17),(admitted,'ACTUAL_MERGE_SUCCESS',7,PARENT,6)]:
   custody=json.loads(store.get('TILLAGE43_'+label+'_ORIGINAL_LOG_CUSTODY_V1.json'));assert custody['all_success_required'] and custody['actual_source']==source and custody['workflow_count']==workflows and len(custody['jobs'])==count and custody['original_bytes_normalized'] is False
   for item in custody['jobs']:
    original=store.get(item['original_log']);assert len(original)==item['bytes'] and SHA(original)==item['sha256'] and item['actual_source']==source and item['conclusion']=='success'
    prefix=item['original_log'].removesuffix('_ORIGINAL_CI_V1.log');jobraw=store.get(prefix+'_ORIGINAL_API_V1.json');runraw=store.get('TILLAGE43_'+label+'_RUN_'+str(item['run_id'])+'_ORIGINAL_API_V1.json');assert SHA(jobraw)==item['original_job_api_sha256'] and SHA(runraw)==item['original_run_api_sha256'];j,r=json.loads(jobraw),json.loads(runraw);assert j['head_sha']==r['head_sha']==source and j['run_id']==r['id']==item['run_id'] and j['conclusion']==r['conclusion']=='success'
    expected=S if source==C else PARENT
    if expected.encode() not in original:
     assert source==C and r['path']=='.github/workflows/f-mig431-low08a-qualification.yml' and ('git checkout --progress --force '+C).encode() in original;direct+=1
    logs+=1
  controls=json.loads(prior.get('TILLAGE43_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V2.json'));assert controls['status']=='FOUR_GENUINE_CURRENT_COMMITTED_PUSHED_NEGATIVES_EXACT_DELTAS_SAME_OWNER_BODY_AND_EXPECTED_PUBLIC_REFUSALS_PASS' and controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'}
  owner='tests/nomacro_drainage/active_tillage43_verify.py';normalize=lambda b:re.sub(br"(?m)^SEALED='[0-9a-f]{40}'$",b"SEALED='ACTUAL_ANCHOR'",b)
  for v in controls['controls']:
   head,anchor=v['actual_head'],v['actual_anchor'];assert git('show','-s','--format=%P',head).decode().split()==[anchor] and git('show','-s','--format=%P',anchor).decode().split()==[C];assert SHA(git('cat-file','commit',head))==v['actual_HEAD_commit_SHA256'];assert normalize(git('show',head+':'+owner))==normalize(git('show',C+':'+owner));assert set(git('diff','--name-only',C,head).decode().splitlines())=={v['path'],owner}
   for ref,key in [(C,'actual_original_indexed_sha256'),(head,'actual_mutant_indexed_sha256')]:assert SHA(git('show',ref+':'+v['path']))==v[key]
  scope=json.loads(prior.get('TILLAGE43_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V2.json'));assert scope['before']==scope['after'] and scope['returncode']==0 and b'PUBLICATION_REPLAY_SELECTED=true' in prior.get('TILLAGE43_ACTUAL_NEGATIVE_PUBLICATION_SCOPE_V2.stdout.txt')
  for store in (admitted,prior):
   for name in store.names:store.get(name)
 assert logs==39 and direct==1
 return dict(status='GENUINE_ACTIVE_TILLAGE43_CANONICAL_PUBLIC_PUBLICATION_39_ORIGINAL_LOGS_AND_FOUR_SAME_BODY_CONTROLS_PASS',actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_receipt_sha256=SHA(raw),actual_terminal_original_logs=logs,inherited_parent_science=parent_science,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,compiler_executions=0,model_executions=0)

if __name__=='__main__':
 q=parent_admission(GitArchiveSource(R,'c40b9567c536062805a073ad646267dd5d3bfc58'));print(q['status'],q['actual_terminal_original_logs'])
