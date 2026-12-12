"""Read genuine59 extra native/public/CI and exact prior-source custody from Git."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,re,subprocess,zipfile
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient59_coherent_archive_science import coherent_public
from coefficient59_parent_admission import parent_admission
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
BASE_METHOD='912370d5b0e6972c56ece69668cb603e7569c7cb'
WINDOWS_SOURCE='d1dfb15cbd1ed1bf528de20a56dfea8219390a49'
LINUX_SOURCE='41cba9a98b6aa8ae51bade502908260b8936553c'
DATA='0dc30b8dac7749b4b98c834d0120066f676b98a4'
STEM='COEFFICIENT59_CURRENT_FOUR_HOST_SCIENCE_ORIGINAL_CI_AND_COHERENT_RAW_V5'


def audit():
 g=lambda *a:subprocess.check_output(['git',*a],cwd=R);head=g('rev-parse','HEAD').decode().strip();initial_status=g('status','--porcelain=v1','--untracked-files=all','--ignored');assert not initial_status
 assert not g('diff','--name-only',WINDOWS_SOURCE,head,'--','app','src','tools','reference')
 with ExitStack() as stack:
  extra=Archive(GitArchiveSource(R,DATA),STEM,stack)
  initial=Archive(GitArchiveSource(R,'01378c3eb2820d786dfc86f440bd2a5611bacc03'),'COEFFICIENT59_INITIAL_ORIGINAL_INPUTS_SOURCE_REFUSALS_AND_INHERITANCE_RAW_V1',stack)
  original=Archive(GitArchiveSource(R,'9b79f9e95b289ec2167688290722e46cf68999d1'),'COEFFICIENT59_WINDOWS_O0_ORIGINAL_NATIVE_PUBLIC_AND_COLD_RAW_V1',stack)
  record=lambda name:json.loads(extra.get('original-records-and-controllers/'+name))
  reports=[]
  for host in ['WINDOWS','UBUNTU']:
   for opt in ['O0','O2']:
    name='COEFFICIENT59_'+host+'_'+opt+'_CURRENT_TRACKED_GIT_SCIENCE_V1.json';raw=extra.get('original-records-and-controllers/'+name);q=json.loads(raw)
    assert q['status']=='CURRENT59_TRACKED_HOST_INDEPENDENT_RAW_GIT_NATIVE_CONSTITUTIVE_MONTH_EVENT_COLD_AND_PUBLIC_SCIENCE_PASS_NOT_ADMITTED' and q['actual_reader_source']==BASE_METHOD and q['compiler_executions']==q['model_executions']==0 and not q['blocked_calls']
    assert (q['science']['primary_days'],q['science']['exact_cold_windows'],q['science']['compiled_input_refusals'],q['science']['compiled_state_refusals'])==(32,8,136,12)
    for path,pin in q['actual_methods'].items():
     indexed=extra.get('actual-committed-methods/'+BASE_METHOD+'/'+path);working=extra.get('actual-working-methods/'+BASE_METHOD+'/'+path)
     assert H(indexed)==pin['indexed_sha256'] and H(working)==pin['actual_working_sha256'] and g('cat-file','blob',head+':'+path)==indexed
    reports.append(dict(file=name,sha256=H(raw),host=host,optimization=opt))
  coherent=[]
  method='tests/nomacro_drainage/coefficient57_coherent_public_refusal.py';working=extra.get('actual-working-methods/'+BASE_METHOD+'/'+method)
  for i in [0,4]:
   prefix='coherent-public-v1/c'+str(i);q=json.loads(extra.get(prefix+'/RESULT.json'));assert q['actual_method_sha256']==H(working)
   coherent.append(coherent_public(extra,prefix,original,'original-Windows-O0-qualification-v1/c'+str(i)+'-profile/trajectory/accepted-column-1-day-2.zip'))
  run=record('COEFFICIENT59_UBUNTU_ORIGINAL_RUN_API_V1.json');jobs=record('COEFFICIENT59_UBUNTU_ORIGINAL_JOBS_API_V1.json');artifacts=record('COEFFICIENT59_UBUNTU_ORIGINAL_ARTIFACTS_API_V1.json');logs=record('COEFFICIENT59_UBUNTU_ORIGINAL_JOB_LOG_CUSTODY_V1.json')
  assert run['id']==47396494284 and run['head_sha']==LINUX_SOURCE and run['event']=='push' and run['status']=='completed' and run['conclusion']=='success'
  assert jobs['total_count']==len(jobs['jobs'])==artifacts['total_count']==len(artifacts['artifacts'])==len(logs['records'])==2
  for job in jobs['jobs']:
   assert job['head_sha']==LINUX_SOURCE and job['conclusion']=='success' and job['status']=='completed' and all(v['status']=='completed' and v['conclusion'] in ('success','skipped') for v in job['steps'])
   pin=next(v for v in logs['records'] if v['job_id']==job['id']);raw=extra.get('original-records-and-controllers/'+pin['original_HTTP_log']);assert H(raw)==pin['sha256'] and len(raw)==pin['bytes'] and pin['original_HTTP_bytes'] and pin['decoded_text_normalized'] is False
   lines=raw.decode('utf8').splitlines();observed=[]
   for at,line in enumerate(lines[:-1]):
    if 'git log -1 --format=%H' in line:
     value=lines[at+1].split('Z ',1)[-1].strip()
     if re.fullmatch('[0-9a-f]{40}',value):observed.append(value)
   assert observed and observed[0]==pin['actual_execution_checkout']==LINUX_SOURCE
  for opt in ['O0','O2']:
   name='COEFFICIENT59_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1';meta=json.loads(g('cat-file','blob','62f447945ad072dd7ef7ee45ebaf64e710e1151f:integration/f-ci/nomacro-complete01/'+name+'.json'));api=next(v for v in artifacts['artifacts'] if v['id']==meta['artifact_id'])
   assert 'sha256:'+meta['sha256']==api['digest'] and meta['bytes']==api['size_in_bytes'] and meta['actual_observed_producer_source']==api['workflow_run']['head_sha']==LINUX_SOURCE
  first=json.loads(initial.get('original-records/COEFFICIENT59_SOURCE_ONLY_INTERFACES_O0_V1.json'));fixed=json.loads(initial.get('original-records/COEFFICIENT59_SOURCE_ONLY_INTERFACES_O0_V2.json'));prior=json.loads(initial.get('original-records/COEFFICIENT59_CURRENT_SIX_PRIOR58_SOURCES_O2_V1.json'))
  assert len(first['contexts'])==8 and sum(v['status'].startswith('FAILED59') for v in first['contexts'])==2 and all('Foreign complete original explicit coefficient HeadCalc parent' in v['error'] for v in first['contexts'] if v['status'].startswith('FAILED59'))
  assert fixed['status']=='EIGHT_ACTUAL59_SOURCE_ONLY_INTERFACES_PASS_NOT_RUNTIME_QUALIFIED' and prior['status']=='CURRENT59_ALL_SIX_PRIOR58_COMPLETE_SOURCE_PROVIDER_OBJECT_INPUT_POLICY_BINDINGS_PASS'
  assert all(q['compiler_executions']==q['model_executions']==0 and not q['blocked_calls'] for q in [first,fixed,prior])
  old=Archive(GitArchiveSource(R,'2b14292a97e24437597cc75fbbdff51f11c0bccc'),'COEFFICIENT58_WINDOWS_O2_ORIGINAL_TIMEOUT_AND_MINIMAL_RECOVERY_RAW_V6',stack)
  for i,row in enumerate(prior['contexts']):
   raw=old.get(row['actual_old_BUILD_member']);meta=json.loads(raw);emission=row['actual_current_emission'];assert H(raw)==row['actual_old_BUILD_sha256'] and emission['actual_head']==prior['actual_candidate']
   for path,digest in emission['generated'].items():
    current=initial.get('prior58-source-preservation-v1/c'+str(i)+'/'+path);before=old.get('work/c58q2v1/c'+str(i)+'/bundle/'+path);assert current==before and H(current)==digest==meta['identity']['donor_generated'][path]
   for new,key in [('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library'),('donor_flags','donor_flags')]:assert emission[new]==meta['identity'][key]
  inverse=record('COEFFICIENT59_CURRENT_PHYSICAL_AND_LAW_METHOD_INVERSE_V2.json');assert inverse['actual_candidate']==WINDOWS_SOURCE and inverse['status'].endswith('_PASS')
  for path,pin in inverse['production_files'].items():assert H(g('cat-file','blob',head+':'+path))==pin['sha256']
  for path,digest in inverse['unchanged_constitutive_numerical_and_calendar_owner_modules'].items():assert H(g('cat-file','blob',head+':'+path))==digest
  parent=parent_admission(head)
 assert g('rev-parse','HEAD').decode().strip()==head and g('status','--porcelain=v1','--untracked-files=all','--ignored')==initial_status
 return dict(status='CURRENT59_EXTRA_COHERENT_PUBLIC_REFUSALS_ORIGINAL_CI_SIX_PRIOR58_SOURCES_AND_TRUE58_ADMISSION_INDEPENDENT_GIT_SCIENCE_PASS_NOT_GLOBAL_QUALIFICATION',actual_reader_source=head,actual_base_reader_source=BASE_METHOD,actual_base_host_reports=reports,actual_coherent_public_native_refusals=coherent,original_Ubuntu_workflow=47396494284,original_Ubuntu_HTTP_logs=2,original_two_source_only_refusals_preserved=True,all_eight_source_interfaces_pass=True,actual_prior58_complete_source_provider_contexts=6,actual_immutable58_parent=parent,compiler_executions=0,model_executions=0,excluded_tillage9_model_periods=0,source_or_HEAD_projected=False,old_SOURCE_BUILD_or_reader_rebound=False,internal_donor_substep_rollback_claimed=False,all_stress_or_heat_energy_PDE_equivalence_claimed=False,canonical_admission=False)
