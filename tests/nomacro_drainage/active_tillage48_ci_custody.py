"""Literal terminal workflow/API and explicitly mixed log custody for boundary48."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,subprocess,io,zipfile
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
DATA='eedae13f51a22bc78d5ce35c748fa9611f303793'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();records=[]
 with ExitStack() as stack:
  old=Archive(proof,'TILLAGE48_UBUNTU_TERMINAL_CI_DECODED_LOGS_AND_EXACT_CUSTODY_METHODS_RAW_V1',stack);now=Archive(proof,'TILLAGE48_WINDOWS150_UBUNTU42_INDEPENDENT_GIT_SCIENCE_AND_ORIGINAL_HTTP_CUSTODY_RAW_V1',stack)
  for kind,source,run_id in [('original_hosts','958f63f1c907ccae6bae355660db63856ee4a7c4',46996551367),('current_controls','c8e258394b2535ca6b9af3703fdefabfdd23024e',47011490292)]:
   if kind=='original_hosts':
    run=json.loads(old.get('evidence/TILLAGE48_UBUNTU_COHERENT_RUN_TERMINAL_ORIGINAL_API_V1.json'));jobs=json.loads(old.get('evidence/TILLAGE48_UBUNTU_COHERENT_JOBS_TERMINAL_ORIGINAL_API_V1.json'))['jobs'];artifacts=json.loads(old.get('evidence/TILLAGE48_UBUNTU_COHERENT_ARTIFACTS_ORIGINAL_API_V3.json'))['artifacts']
   else:
    run=json.loads((proof/'TILLAGE48_CURRENT_CONTROLS_RUN_TERMINAL_ORIGINAL_API_V1.json').read_bytes());jobs=json.loads((proof/'TILLAGE48_CURRENT_CONTROLS_JOBS_ORIGINAL_API_V3.json').read_bytes())['jobs'];artifacts=json.loads((proof/'TILLAGE48_CURRENT_CONTROLS_ARTIFACTS_ORIGINAL_API_V1.json').read_bytes())['artifacts']
   assert run['id']==run_id and run['head_sha']==source and run['status']=='completed' and run['conclusion']=='success' and len(jobs)==len(artifacts)==14
   assert not subprocess.check_output(['git','diff','--name-only',source,head,'--','app','src','tools','reference'],cwd=R)
   assert subprocess.check_output(['git','show',source+':tests/nomacro_drainage/active_tillage48_host_science.py'],cwd=R)==subprocess.check_output(['git','show',head+':tests/nomacro_drainage/active_tillage48_host_science.py'],cwd=R)
   contexts=0
   for job in jobs:
    assert job['status']=='completed' and job['conclusion']=='success' and job['head_sha']==source and job['run_id']==run_id and all(v['status']=='completed' for v in job['steps'])
    if kind=='original_hosts':
     base='ci/decoded-tool-logs/'+str(job['id']);meta=json.loads(old.get(base+'.json'));raw=old.get(base+'.decoded-utf8.log');wrapper=old.get(base+'.tool-response.json');assert SHA(wrapper)==meta['tool_response_JSON_sha256'] and len(wrapper)==meta['tool_response_JSON_bytes'];assert json.loads(wrapper)['structuredContent']['content'].encode('utf8')==raw and meta['original_HTTP_log_bytes_claimed'] is False and meta['original_tool_JSON_wire_bytes_claimed'] is False and meta['decoded_text_normalized'] is False;transport='CONNECTOR_DECODED_UNICODE_EXPLICIT_UTF8';marker=b'COHERENT48_ACTUAL_SHORT_FULL_NATIVE_COLD_AND_INDEPENDENT_LAWS_PASS_NOT_ADMITTED'
     selected=[v for v in json.loads((proof/'TILLAGE48_UBUNTU_ORIGINAL_ARTIFACT_INDEX_V1.json').read_bytes())['artifacts'] if job['name'].endswith('('+v['optimization']+', '+v['seed']+')')];assert len(selected)==1;item=selected[0];archive_record=json.loads((proof/(item['stem']+'.json')).read_bytes());expected_contexts=15
     chunks=[(proof/v['file']).read_bytes() for v in archive_record['parts']]
     for part,body in zip(archive_record['parts'],chunks,strict=True):assert len(body)==part['bytes'] and SHA(body)==part['sha256']
     archive_raw=b''.join(chunks);assert SHA(archive_raw)==archive_record['sha256'] and len(archive_raw)==archive_record['bytes']
     with zipfile.ZipFile(io.BytesIO(archive_raw)) as z:context_text=z.read('cohort.stdout')
     assert SHA(context_text)==archive_record['members']['cohort.stdout']['sha256'] and len(context_text)==archive_record['members']['cohort.stdout']['bytes'];context_location='original_artifact/cohort.stdout'
    else:
     base='evidence/tillage48-current-controls-original-http-logs-v1/'+str(job['id']);meta=json.loads(now.get(base+'.json'));raw=now.get(base+'.log');assert meta['response_status']==200 and meta['original_HTTP_log_bytes_claimed'] and meta['decoded_text_normalized'] is False and meta['authorization_not_forwarded_to_signed_blob'];transport='DIRECT_OFFICIAL_HTTP_BYTES';marker=b'GENUINE_CURRENT48_COMPILED_PUBLIC_AND_EARLY_PREFLIGHT_PASS'
     selected=[v for v in artifacts if job['name'].endswith('('+v['name'].removeprefix('original-tillage48-controls-').split('-',1)[0]+', '+v['name'].removeprefix('original-tillage48-controls-').split('-',1)[1]+')')];assert len(selected)==1;item=selected[0];archive_record=json.loads((proof/(f"TILLAGE48_UBUNTU_CURRENT_CONTROLS_{item['id']}_ORIGINAL_ARTIFACT_V1.json")).read_bytes());expected_contexts=archive_record['contexts'];context_text=raw;context_location='original_job_log'
    assert len(raw)==meta['bytes'] and SHA(raw)==meta['sha256'] and meta['actual_source']==source and meta['job_id']==job['id'] and meta['run_id']==run_id and source.encode() in raw and b'Cleaning up orphan processes' in raw
    actual_markers=sum(marker in line for line in context_text.splitlines());assert actual_markers==expected_contexts,(job['id'],actual_markers,expected_contexts);contexts+=actual_markers
    official=next(v for v in artifacts if v['id']==archive_record['artifact_id']);assert official['digest']=='sha256:'+archive_record['sha256'] and official['size_in_bytes']==archive_record['bytes'] and archive_record['sha256'].encode() in raw
    records.append(dict(kind=kind,job=job['id'],run=run_id,source=source,contexts=actual_markers,artifact_id=official['id'],artifact_sha256=archive_record['sha256'],exact_log_sha256=SHA(raw),transport=transport,context_marker_location=context_location,context_text_sha256=SHA(context_text)))
   assert contexts==(210 if kind=='original_hosts' else 42)
 assert len(records)==28
 return dict(status='TWENTY_EIGHT_TERMINAL_SUCCESS_JOBS_ORIGINAL_APIS_ARTIFACT_DIGESTS_AND_EXPLICIT_MIXED_LOG_TRANSPORT_PASS',actual_data=proof.revision,jobs=records,original_host_contexts=210,current_control_contexts=42,connector_decoded_UTF8_logs=14,original_HTTP_log_bytes=14,model_executions=0,compiler_executions=0,log_transport_or_original_sources_relabelled=False)
