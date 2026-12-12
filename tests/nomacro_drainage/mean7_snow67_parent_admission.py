"""True immutable crop/boundary66 admission read; never run its frozen owner on Snow67."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
H=lambda b:hashlib.sha256(b).hexdigest()
ADMISSION='076d4bab0e510d51cc36af163ec26a361456d5b6'
PARENT='eb778d199e00657812c506381ec7f8a569863f6f'
RECEIPT='2ee957f3aadaa9ff05ce5a871bbc7349ac7655a0b2bda16cdef76f9ffc2ab6b6'
PREFIX='integration/f-ci/nomacro-complete01/'
PROGRAMS={'app/hybrid_water/'+n for n in ('daily_host.py','experimental_project.py','mean7_constituents61.py','mean7_crop63.py','mean7_crop63_native_guard.py','mean7_dispatch61.py','mean7_table60.py')}


def parent_admission(repository=None):
 R=Path(repository) if repository else Path(__file__).resolve().parents[2]
 g=lambda *a:subprocess.check_output(['git',*a],cwd=R)
 before=g('rev-parse','HEAD');raw=g('cat-file','blob',ADMISSION+':'+PREFIX+'SWKMEAN66_MERGE_RECEIPT_V1.json')
 assert H(raw)==RECEIPT;q=json.loads(raw)
 assert q['status']=='ACTUAL_CANONICAL_BOUNDED_EXPLICIT_MEAN7_CROP_BOUNDARY66_ADMISSION_VERIFIED_FROM_GENUINE_C_S_M_EXECUTIONS'
 assert q['actual_merge']==PARENT and q['canonical_admission'] is True
 C,S=q['qualified_candidate'],q['synthetic_merge'];whole=q['whole_tree']
 assert (C,S)==('3802915a86d645aa7eac134abf8889df726661eb','6c317a3ff98be6433af5d64d3739a26b76dacd98')
 assert q['ordered_parents']==['7a993d8b47bf85c3d9f865a53fed079d68c660ea',C]
 for ref in (C,S,PARENT):assert g('rev-parse',ref+'^{tree}').decode().strip()==whole
 assert g('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
 assert not g('for-each-ref','--format=%(refname)','refs/replace')
 # Preserve and hash the accepted compressed raw bytes. Their accepted
 # scientific observations are inherited; no old model or component reruns.
 checked_bytes=0;checked_parts=0
 for stem,pin in q['qualified_raw_records'].items():
  name=stem+'.json';mr=g('cat-file','blob',ADMISSION+':'+PREFIX+name)
  assert H(mr)==pin['manifest_sha256'] and g('rev-parse','HEAD:'+PREFIX+name)==g('rev-parse',ADMISSION+':'+PREFIX+name)
  manifest=json.loads(mr);digest=hashlib.sha256();size=0
  for part in manifest['parts']:
   path=PREFIX+part['file'];assert g('rev-parse','HEAD:'+path)==g('rev-parse',ADMISSION+':'+path)
   b=g('cat-file','blob',ADMISSION+':'+path);assert len(b)==part['bytes'] and H(b)==part['sha256']
   size+=len(b);digest.update(b);checked_parts+=1
  assert size==pin['bytes']==manifest['bytes'] and digest.hexdigest()==pin['sha256']==manifest['sha256']
  checked_bytes+=size
 with ExitStack() as stack:
  admitted=Archive(GitArchiveSource(R,ADMISSION),'SWKMEAN66_ADMISSION_RAW_V1',stack)
  ci=Archive(GitArchiveSource(R,'076d4bab0e510d51cc36af163ec26a361456d5b6'),'SWKMEAN66_ACTUAL_C1_S1_TERMINAL_ORIGINAL_PR_CI_ARTIFACT_AND_SOURCE_CUSTODY_RAW_V13',stack)
  negatives=Archive(GitArchiveSource(R,'076d4bab0e510d51cc36af163ec26a361456d5b6'),'SWKMEAN66_ACTUAL_C1_S1_FOUR_GENUINE_SAME_BODY_NEGATIVES_AND_ORIGINAL_LOCAL_OBSERVER_ROLES_RAW_V12',stack)
  assert H(admitted.get('SWKMEAN66_MERGE_RECEIPT_V1.json'))==RECEIPT
  for label,ref,store,prefix in [('ACTUAL_C1',C,negatives,'original-records/'),('ACTUAL_S1',S,negatives,'original-records/'),('ACTUAL_MERGE1',PARENT,admitted,'')]:
   for mode in ('PUBLIC','PUBLICATION'):
    pin=q['actual_commands'][label+'_'+mode];name=prefix+pin['record'];br=store.get(name);value=json.loads(br)
    out=store.get(name[:-5]+'.stdout.txt');err=store.get(name[:-5]+'.stderr.txt')
    assert H(br)==pin['record_sha256'] and H(out)==pin['stdout_sha256'] and not err
    assert value['returncode']==0 and value.get('error') is None and value['before']==value['after']
    assert value['before']['head']==ref and value['before']['tree']==whole and not value['before']['status']
    if mode=='PUBLIC':
     result=json.loads(out[out.index(b'{'):]);assert result['status']=='BOUNDED_EXPLICIT_MEAN7_CROP_BOUNDARY66_CURRENT_SOURCE_FOUR_HOST_NATIVE_POINT_LAWS_COLD_PUBLIC_AND_TRUE65_CANONICAL_PARENT_PASS'
     assert result['current_source']['actual_head']==ref and result['current_source']['source_or_HEAD_projected'] is False
     assert (result['actual_runtime_contexts'],result['unique_primary_days'],result['exact_full_native_and_original_output_cold_windows'])==(480,1920,480)
     assert result['compiler_executions']==result['model_executions']==0
    else:
     assert b'PUBLICATION_REPLAY_SELECTED=false' in out and value['ordinary_python_default_dont_write_bytecode'] is False
     assert value['child_bytecode_environment_variables_absent']
     assert json.loads(store.get(name[:-5]+'.startup.stdout'))==dict(dont_write_bytecode=False,flags_dont_write_bytecode=0,env_dont_write=None,env_cache_prefix=None)
  def custody(store,name,head,workflows,logs_expected,skips_expected,checkouts):
   v=json.loads(store.get(name));assert v['workflow_count']==v['latest_workflow_count']==workflows and len(v['records'])==workflows
   assert v['all_latest_workflows_success'] and v['actual_checkout_counts']==checkouts
   logs=skipped=0
   for record in v['records']:
    run=record['run_id'];api=json.loads(store.get(next(n for n in store.names if n.endswith('RUN_'+str(run)+'_ORIGINAL_API_V1.json'))))
    assert api['id']==run and api['head_sha']==head and api['status']=='completed' and api['conclusion']=='success'
    jobs=json.loads(store.get(next(n for n in store.names if n.endswith('JOBS_'+str(run)+'_ORIGINAL_API_V1.json'))))['jobs']
    assert jobs==record['jobs']
    for job in jobs:
     assert job['head_sha']==head and job['run_id']==run and job['status']=='completed' and job['conclusion'] in ('success','skipped')
     if job['conclusion']=='skipped':skipped+=1;continue
     logs+=1;item=next(x for x in record['logs'] if x['job_id']==job['id']);b=store.get(item['original_HTTP_log'])
     assert len(b)==item['bytes'] and H(b)==item['sha256'] and item['original_HTTP_bytes'] and item['decoded_text_normalized'] is False
     assert item['actual_execution_checkout'] in checkouts and item['actual_execution_checkout'].encode() in b
   assert logs==logs_expected and skipped==skips_expected and v['original_HTTP_log_count']==logs
   return logs
  pr=custody(ci,'SWKMEAN66_PR1862_TERMINAL_C1_V1_CUSTODY_V1.json',C,17,32,17,{S:31,C:1})
  canonical=custody(admitted,'SWKMEAN66_CANONICAL_FINAL_C1_V1_CUSTODY_V1.json',PARENT,5,6,16,{PARENT:6})
  controls=json.loads(negatives.get('original-records/SWKMEAN66_FOUR_CURRENT_NEGATIVES_INDEPENDENT_GIT_CUSTODY_V1.json'))
  assert controls['actual_candidate']==C and {v['role'] for v in controls['controls']}=={'SOURCE','RAW','INHERITED','PUBLICATION'}
  assert all(v['actual_public_refusal_at_expected_check'] and v['guard_whole_body_equal_except_literal_anchor'] and v['actual_two_commit_two_path_delta'] for v in controls['controls'])
  for ref,store,prefix in [(S,negatives,'original-records/'),(PARENT,admitted,'')]:
   b=store.get(prefix+'TILLAGE49_GENUINE_GIT_OBJECT_'+ref+'.bin');assert g('cat-file','commit',ref)==b
   assert hashlib.sha1(b'commit '+str(len(b)).encode()+b'\0'+b).hexdigest()==ref
   apis=[]
   for name in store.names:
    if name.endswith('_ORIGINAL_API_V1.json') and 'GIT' in name:
     v=json.loads(store.get(name))
     if v.get('sha')==ref and isinstance(v.get('tree'),dict):apis.append(v)
   assert len(apis)==1;api=apis[0]
   assert api['tree']['sha']==whole and api['verification']['verified'] is True
   header=b.split(b'\n\n',1)[0].splitlines()
   assert header[0]==('tree '+whole).encode() and [v[7:].decode() for v in header if v.startswith(b'parent ')]==q['ordered_parents']
 assert q['excluded_tillage9_model_or_negative_selections']==0 and q['source_or_HEAD_projected'] is False
 assert q['Hupsel1096_stronger_prefix_failure_cm']=='2.6692277665e-10' and q['full_heat_energy_PDE_equivalence_claimed'] is False
 assert g('rev-parse','HEAD')==before
 return dict(status='GENUINE66_CANONICAL_C_S_M_GATES38_ORIGINAL_HTTP_LOGS_AND_UNCHANGED_PRIOR_RAW_PASS',
             actual_parent=PARENT,actual_immutable_admission=ADMISSION,actual_original_HTTP_logs=pr+canonical,
             qualified66_raw_archives=len(q['qualified_raw_records']),actual_original_raw_parts=checked_parts,actual_original_raw_bytes=checked_bytes,
             old_frozen_owner_executed_on_current_HEAD=False,old_HEAD_or_source_projected=False,
             compiler_executions=0,model_executions=0)
