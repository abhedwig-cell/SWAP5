"""Fresh read of actual host results and source, without running a closed owner."""
import argparse,hashlib,io,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SCI='f3bdda1c922ce5c197bb7526b081f128a6e620cd';RUN=48697020982
HTTP_DATA='7414255c18535a16e5733699905921dac997c79e'
HTTP_PATH='integration/nomacro-science64/RAW/SCIENCE64_ORIGINAL_NATIVE_INPUT_HTTP_V1.zip'
HTTP_SHA='d70b907fd7bf44a95711ecd721e06810fe2e4e83c151d591ff485d8409acef55'
LOCAL_DATA='2d1f2225dbe274a93592146c3df61fb252404261'
LOCAL_PATH='integration/nomacro-science64/RAW/SCIENCE64_LOCAL_INPUT_BOUNDARY_V1.zip'
LOCAL_SHA='e2efad270bf18b39a466426c38b3c0852757d86fcf44c29e5bb3ef91d9dd9386'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(data,path,sha):
 body=git('show',data+':'+path);assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;return z,json.loads(z.read('MANIFEST.json'))
def read(output):
 assert not git('status','--porcelain=v1','--untracked-files=all')
 local,lm=archive(LOCAL_DATA,LOCAL_PATH,LOCAL_SHA);assert lm['actual_local_host_preflight']==SCI and lm['bounded_local_input_qualified'] and not lm['native_two_current_host_input_qualified']
 for name,pin in lm['files'].items():
  b=local.read(pin['member']);assert len(b)==pin['bytes'] and H(b)==pin['sha256'],name
 expected=json.loads(local.read(lm['files']['local/LOCAL_NATIVE_INPUT_PREFLIGHT_V1/INPUT_BOUNDARY.json']['member']));assert expected['actual_reader_source']==SCI
 outer,mf=archive(HTTP_DATA,HTTP_PATH,HTTP_SHA);assert mf['scientific_input_actor']==SCI and mf['original_run']==RUN and mf['all_two_jobs_terminal_success']
 for name,pin in mf['files'].items():
  b=outer.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256'],name
 runs=json.loads(outer.read('ORIGINAL_NATIVE_INPUT_RUN_LOOKUP_API_V1.json'));jobs=json.loads(outer.read('ORIGINAL_NATIVE_INPUT_JOBS_API_V1.json'))
 assert mf['original_run_lookup']==dict(commit_sha=SCI,event='push',repo_full_name='abhedwig-cell/SWAP5')
 assert len(runs['workflow_runs'])==1 and runs['workflow_runs'][0]['id']==RUN and runs['workflow_runs'][0]['status']=='completed' and runs['workflow_runs'][0]['conclusion']=='success'
 assert len(jobs['jobs'])==2 and all(j['run_id']==RUN and j['status']=='completed' and j['conclusion']=='success'for j in jobs['jobs'])
 observed=[];dependency_hashes={};retained_source_locations=[]
 for a in mf['actual_original_HTTP_artifacts']:
  assert a['workflow_run']['id']==RUN and a['workflow_run']['head_sha']==SCI
  raw=outer.read('original-http/'+str(a['id'])+'.zip');assert len(raw)==a['size_in_bytes'] and H(raw)==a['digest'][7:];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  inventory=mf['original_HTTP_member_inventories'][str(a['id'])];assert {n for n in z.namelist()if not n.endswith('/')}==set(inventory)
  for name,pin in inventory.items():
   b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
  result=json.loads(z.read('RESULT.json'));actual=json.loads(z.read('INPUT_BOUNDARY.json'));snapshot=json.loads(z.read('SOURCE_SNAPSHOT/MANIFEST.json'))
  assert result['status']=='ACTUAL_HOST_PURE_ORIGINAL_INPUT_BOUNDARY_PASS_NOT_MODEL_QUALIFICATION' and result['actual_source']==snapshot['actual_source']==SCI
  assert result['python'].startswith('3.13.') and result['system']in('Windows','Linux')
  assert result['accepted_input_receipts']==12 and result['actual_input_refusals']==120 and result['original_native_input_contexts']==4 and result['original_native_input_records']==12
  assert result['actual_compiler_executions']==result['actual_physical_model_executions']==result['original_periods_reexecuted']==result['old_closed_owner_executed']==result['excluded_pair_actual_selections']==0
  assert actual==expected,('Actual host receipt/refusal results differ from exact local original-data read',a['id'])
  assert {'app/soil_energy64/input_receipt.py','tests/nomacro_science64/validate_input_boundary.py','tests/nomacro_science64/native_input_run.py','.github/workflows/nomacro-science64.yml'}.issubset(snapshot['files'])
  for name,pin in snapshot['files'].items():
   member='SOURCE_SNAPSHOT/'+name;canonical=git('show',SCI+':'+name);current=git('show','HEAD:'+name)
   if member in inventory:b=z.read(member)
   else:
    assert name=='.github/workflows/nomacro-science64.yml'
    profiles=[('LF',canonical),('CRLF',canonical.replace(b'\n',b'\r\n'))];matching=[(profile,body)for profile,body in profiles if len(body)==pin['bytes']and H(body)==pin['sha256']];assert len(matching)==1
    profile,b=matching[0];retained_source_locations.append(dict(artifact_id=a['id'],path=name,original_source=SCI,actual_storage='ORIGINAL_GIT_BLOB_AT_ACTUAL_SOURCE_NOT_AN_HTTP_MEMBER',original_HTTP_member_present=False,observed_manifest_profile=profile,actual_Git_blob_sha256=H(canonical),original_snapshot_manifest_sha256=pin['sha256']))
   assert len(b)==pin['bytes'] and H(b)==pin['sha256'] and H(canonical)==pin['actual_Git_blob_sha256']
   assert b.replace(b'\r\n',b'\n')==canonical==current,('Changed actual loaded dependency',name);dependency_hashes[name]=H(canonical)
  observed.append(dict(artifact_id=a['id'],original_HTTP_bytes=len(raw),original_HTTP_sha256=H(raw),system=result['system'],machine=result['machine'],python=result['python'],python_executable_sha256=result['python_executable_sha256'],input_validation_seconds=result['input_validation_seconds'],accepted_input_receipts=12,actual_intended_refusals=120,complete_original_data_results_equal_local_f3=True,all_actual_loaded_Python_source_HTTP_present_and_exact=True,all_source_bytes_preserved_with_explicit_original_Git_workflow_locator=True))
 assert len(observed)==2 and {r['system']for r in observed}=={'Windows','Linux'}
 assert len(retained_source_locations)==2
 report=dict(status='INDEPENDENT_ACTUAL_WINDOWS_LINUX_INPUT_BOUNDARY_AND_ORIGINAL_NATIVE4_DATA_RESULTS_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_input_actor=SCI,original_run=RUN,original_HTTP_data=HTTP_DATA,original_HTTP_path=HTTP_PATH,original_HTTP_sha256=HTTP_SHA,local_data=LOCAL_DATA,variants=observed,actual_receipts_over_two_hosts=24,actual_intended_refusals_over_two_hosts=240,actual_loaded_dependency_sha256=dependency_hashes,retained_original_workflow_source_locations=retained_source_locations,missing_original_HTTP_workflow_members_not_invented=True,whole_original_HTTP_and_member_bytes_verified=True,all_actual_original_native_data_receipts_equal_exact_local_read=True,native_two_current_host_input_qualified=True,new_native_four_physical_qualification=False,active_freezing_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,original_periods_reexecuted=0,old_closed_owner_executed=False,old_owner_HEAD_projected=False,excluded_pair_actual_selections=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2));print(report['status']);return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);read(p.parse_args().output)
