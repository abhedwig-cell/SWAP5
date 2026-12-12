"""Official per-job evidence; the original failed workflow remains failed."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,io,json,subprocess,zipfile
from optional_selector33_archives import Archive
SHA=lambda b:hashlib.sha256(b).hexdigest()
R=Path(__file__).resolve().parents[2]

def capsule(proof,stem,source,host):
 record=json.loads((proof/(stem+'.json')).read_bytes());parts=record.get('parts',[dict(file=stem+'.zip',sha256=record['sha256'],bytes=record['bytes'])]);chunks=[]
 for part in parts:
  raw=(proof/part['file']).read_bytes();assert SHA(raw)==part['sha256'] and len(raw)==part['bytes'];chunks.append(raw)
 raw=b''.join(chunks);assert SHA(raw)==record['sha256'] and len(raw)==record['bytes']
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  name='source/actual-'+('producer' if host else 'control')+'-source.zip';payload=z.read(name);assert SHA(payload)==record['members'][name]['sha256'] and z.read('actual-source.txt').decode().strip()==source
  if source=='59667ca3a768df4c744fe0437d5d28baab913ebe':
   prepared=json.loads(z.read('current-provider/PREPARED.json'));context=json.loads(z.read('TOOLCHAIN_CONTEXT.json'));result=json.loads(z.read('RESULT.json'))
   assert prepared==result['actual_current_provider_preparation'] and result['fresh_source_only_provider_preparations']==1 and prepared['original_model_executions']==prepared['active_macro_executions']==0 and context['actual_current_toolchain']==prepared['toolchain'] and context['original_provider_manifest_rewritten'] is False
   for name,digest in prepared['provider_files'].items():assert SHA(z.read('current-provider/'+name))==digest
   for item in result['current_reader_builds']:
    identity=json.loads(z.read('current-readers/'+item['case']+'/bundle/BUILD.json'))['identity'];assert identity['compiler_sha256']==prepared['toolchain']['gfortran']['sha256'] and identity['restart_publisher']['gcc_sha256']==prepared['toolchain']['gcc']['sha256']
    for field,folder in [('donor_objects','swap-obj'),('donor_modules','swap-obj'),('ttutil_modules','ttutil-obj')]:
     for name,digest in identity[field].items():assert prepared['provider_files']['build/'+folder+'/'+name]==digest
    assert prepared['provider_files']['build/ttutil-obj/libttutil.a']==identity['ttutil_library']
 paths=['app','src','tools','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','.github/workflows/nomacro-active-tillage47-'+('portable' if host else 'controls')+'.yml']
 if source=='59667ca3a768df4c744fe0437d5d28baab913ebe':paths.append('.github/workflows/nomacro-active-tillage47-controls-current-provider.yml')
 actual=subprocess.check_output(['git','-c','core.autocrlf=false','archive','--format=zip',source,*paths],cwd=R)
 with zipfile.ZipFile(io.BytesIO(payload)) as saved,zipfile.ZipFile(io.BytesIO(actual)) as original:
  assert set(saved.namelist())==set(original.namelist())
  for name in saved.namelist():assert saved.read(name)==original.read(name)

def audit(proof):
 expected={143663776442:(46937766461,'8d20018540a69a627447dd1ca58bece45605890c','success','success'),143663776762:(46937766461,'8d20018540a69a627447dd1ca58bece45605890c','success','success'),143717302344:(46952448385,'f3038e6ee65335bacf5c041d617bc14ba790347c','success','failure'),143717301687:(46952448385,'f3038e6ee65335bacf5c041d617bc14ba790347c','failure','failure'),143731740240:(46956371772,'59667ca3a768df4c744fe0437d5d28baab913ebe','success','success')}
 with ExitStack() as stack:
  store=Archive(proof,'TILLAGE47_QUALIFICATION_CI_CUSTODY_RAW_V1',stack);q=json.loads(store.get('TILLAGE47_QUALIFICATION_CI_CUSTODY_V1.json'));assert len(q['jobs'])==5 and {v['job'] for v in q['jobs']}==set(expected) and q['overall_failed_workflow_not_reclassified']
  for item in q['jobs']:
   rid,source,conclusion,run_conclusion=expected[item['job']];jobraw=store.get('TILLAGE47_QUALIFICATION_JOB_'+str(item['job'])+'_ORIGINAL_API_V1.json');runraw=store.get('TILLAGE47_QUALIFICATION_RUN_'+str(rid)+'_ORIGINAL_API_V1.json');job,run=json.loads(jobraw),json.loads(runraw)
   assert SHA(jobraw)==item['actual_job_api_sha256'] and SHA(runraw)==item['actual_run_api_sha256'] and job['id']==item['job'] and job['run_id']==run['id']==item['run']==rid and job['head_sha']==run['head_sha']==item['actual_source']==source and job['conclusion']==item['actual_job_conclusion']==conclusion and run['conclusion']==item['actual_run_conclusion']==run_conclusion
   api=store.get('TILLAGE47_QUALIFICATION_RUN_'+str(rid)+'_ARTIFACTS_ORIGINAL_API_V1.json');assert SHA(api)==item['actual_artifact_API_sha256'];artifact=next(v for v in json.loads(api)['artifacts'] if v['id']==item['actual_artifact_id']);record=json.loads((proof/(item['actual_artifact_stem']+'.json')).read_bytes());assert artifact['name']==item['actual_artifact_name'] and artifact['size_in_bytes']==record['bytes'] and artifact['digest']=='sha256:'+record['sha256'] and not artifact['expired']
   log=store.get(item['decoded_UTF8_payload']);assert SHA(log)==item['sha256'] and len(log)==item['bytes'] and source.encode() in log and item['original_HTTP_log_bytes_claimed'] is False and item['decoded_text_normalized'] is False
   payload=store.get(item['original_connector_payload']);assert SHA(payload)==item['original_connector_payload_sha256'];captured=json.loads(payload);assert captured['original_HTTP_response_bytes_claimed'] is False and captured['decoded_payloads_normalized'] is False
   assert next(v['content'] for v in captured['captures'] if v['job']==item['job']).encode('utf-8')==log
   capsule(proof,item['actual_artifact_stem'],source,rid==46937766461)
  for name in store.names:store.get(name)
 return dict(status='FOUR_GENUINE_SUCCESSFUL_JOBS_ORIGINAL_PROVIDER_FAILURE_EXACT_SOURCE_CAPSULES_APIS_AND_EXPLICIT_DECODED_LOGS_PASS',successful_jobs=4,preserved_original_failed_jobs=1,overall_failed_workflow_reclassified=False,successful_job_within_failed_run_explicit=True,original_HTTP_log_bytes_claimed=False,compiler_executions=0,model_executions=0)
