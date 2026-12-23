"""Reuse actual original native64 input and admitted63 custody without model replay."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(data,path,sha):
 raw=git('show',data+':'+path);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,row in mf['files'].items():
  b=z.read(row.get('member',name));assert len(b)==row['bytes']and H(b)==row['sha256']
 return z,mf
def predecessor():
 code,cm=archive('80a7a50b86a4c4321f1d6833d613f4af0d54c21d','integration/nomacro-science63/AUDIT/SCIENCE63_CODE_ADMISSION_RAW_V1.zip','d5e755510c8e45324a31fffe6457a12ddd31416e0b4cbf8df82eb470f61318b7')
 meta,mm=archive('023ce5177da41398ea543cde3a6395aa8802861d','integration/nomacro-science63/AUDIT/SCIENCE63_METADATA_SCOPE_V1.zip','8235daab6bc4a66e25cee7fc73bc3eadc99b3d7399db1eb08e0ba5d582c95ce1')
 a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='85d17a6f19a90efa050e06390385151da47408e7'and m['M']=='347b451b6a4c14ece5ad341e80a1d0c209211180'
 assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5 and a['premerge_guard_observed_zero_exit_before_separate_merge_call']and m['premerge_guard_observed_zero_exit_before_separate_merge_call']and a['original_PR_HTTP_equals_genuine_S']and a['original_canonical_HTTP_equals_actual_M']
 def cb(name):return code.read(cm['files'][name]['member'])
 def mb(name):return meta.read(mm['files'][name]['member'])
 reports=[];mrs=[]
 for label in('C','S','M'):
  assert cb(label+'_RAW_COMMIT.bin')==git('cat-file','commit',a[label]);assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
  r=json.loads(cb(label+'.json'));assert r.pop('actual_head')==a[label]and r['scope'].pop('actual_head')==a[label];reports.append(r)
  assert mb('METADATA_'+label+'_RAW_COMMIT.bin')==git('cat-file','commit',m[label]);r=json.loads(mb('METADATA_'+label+'.json'));assert r.pop('actual_metadata_head')==m[label];mrs.append(r)
  assert git('rev-parse',m[label]+'^{tree}').decode().strip()==m['actual_tree']
 assert reports[0]==reports[1]==reports[2]and mrs[0]==mrs[1]==mrs[2]
 for actors in(a,m):
  for label in('S','M'):assert git('show','-s','--format=%P',actors[label]).decode().split()==[actors['P'],actors['C']]
 retained=json.loads(cb('M.json'));native=retained['bounded_native_complete_surface_atmosphere_water_ice_gas_science']
 assert not retained['whole_SWAP_energy_qualified']and not retained['actual_original_B1_heat_defect_established']and not native['whole_SWAP_energy_qualified']
 assert native['original_run_id']==48689017362 and native['actual_scientific_actor']=='ef125d4aae16dbc8f2c21640d106c6783e35717d'
 assert native['original_all_four_jobs_terminal_success']and native['bounded_native_four_qualified']and native['actual_accepted_profile_intervals']==128 and native['actual_accepted_direct_and_retry_leaf_packets']==2624
 return dict(status='ACTUAL_SCIENCE63_CODE_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='80a7a50b86a4c4321f1d6833d613f4af0d54c21d',metadata_data='023ce5177da41398ea543cde3a6395aa8802861d',actual_original_M_report_sha256=H(cb('M.json')),all_prior_energy_local_residual_rollback_macro_and_practical_source_entries_preserved=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)
def native_science():
 data='8c42637fff5c37a87621e142dc351fbb6b7e2acd';path='integration/nomacro-science64/RAW/SCIENCE64_NATIVE_INPUT_INDEPENDENT_READ_V1.zip';sha='9637c64d208e256e2d71befd230646cdfc53ab69df013037cdd5c8aaa91c3703'
 z,mf=archive(data,path,sha)
 def read(name):return z.read(mf['files'][name]['member'])
 r=json.loads(read('INDEPENDENT_NATIVE_INPUT_READ_V2.json'));sci='f3bdda1c922ce5c197bb7526b081f128a6e620cd';reader='19cfe84e996c79703818a9b5390a1d33a5c89aa5'
 assert r['native_two_current_host_input_qualified']and mf['native_two_current_host_input_qualified']and r['actual_reader_source']==mf['actual_fresh_reader']==reader and r['original_input_actor']==mf['original_input_actor']==sci
 assert r['actual_receipts_over_two_hosts']==mf['actual_receipts_over_two_hosts']==24 and r['actual_intended_refusals_over_two_hosts']==mf['actual_intended_refusals_over_two_hosts']==240 and r['original_run']==mf['original_run']==48697020982
 assert r['missing_original_HTTP_workflow_members_not_invented']and len(r['retained_original_workflow_source_locations'])==2 and all(not row['original_HTTP_member_present']and row['original_source']==sci for row in r['retained_original_workflow_source_locations'])
 for name in mf['files']:
  if name.startswith('actual-reader-method/'):
   p=name.removeprefix('actual-reader-method/');assert read(name)==git('show',reader+':'+p)==git('show','HEAD:'+p)
 for name,pin in r['actual_loaded_dependency_sha256'].items():
  b=git('show',sci+':'+name);assert H(b)==pin and read('actual-native-dependency/'+name)==b==git('show','HEAD:'+name)
 raw,rm=archive(r['original_HTTP_data'],r['original_HTTP_path'],r['original_HTTP_sha256']);local,lm=archive('2d1f2225dbe274a93592146c3df61fb252404261','integration/nomacro-science64/RAW/SCIENCE64_LOCAL_INPUT_BOUNDARY_V1.zip','e2efad270bf18b39a466426c38b3c0852757d86fcf44c29e5bb3ef91d9dd9386')
 assert rm['scientific_input_actor']==sci and rm['original_run']==48697020982 and rm['all_two_jobs_terminal_success']and not rm['native_two_current_host_input_qualified']and lm['bounded_local_input_qualified']
 expected=json.loads(local.read(lm['files']['local/LOCAL_NATIVE_INPUT_PREFLIGHT_V1/INPUT_BOUNDARY.json']['member']));assert expected['actual_reader_source']==sci and expected['accepted_input_receipts']==12 and expected['actual_input_refusals']==120
 runs=json.loads(raw.read('ORIGINAL_NATIVE_INPUT_RUN_LOOKUP_API_V1.json'))['workflow_runs'];jobs=json.loads(raw.read('ORIGINAL_NATIVE_INPUT_JOBS_API_V1.json'))['jobs'];assert len(runs)==1 and runs[0]['id']==48697020982 and runs[0]['status']=='completed'and runs[0]['conclusion']=='success'and len(jobs)==2 and all(j['run_id']==48697020982 and j['status']=='completed'and j['conclusion']=='success'for j in jobs)
 contexts=set()
 for row in r['variants']:
  a=next(a for a in rm['actual_original_HTTP_artifacts']if a['id']==row['artifact_id']);b=raw.read('original-http/'+str(a['id'])+'.zip');assert a['workflow_run']['head_sha']==sci and len(b)==a['size_in_bytes']==row['original_HTTP_bytes']and H(b)==a['digest'][7:]==row['original_HTTP_sha256']
  zz=zipfile.ZipFile(io.BytesIO(b));assert zz.testzip()is None;assert json.loads(zz.read('INPUT_BOUNDARY.json'))==expected
  original=json.loads(zz.read('RESULT.json'));assert original['actual_source']==sci and original['system']==row['system']and original['accepted_input_receipts']==12 and original['actual_input_refusals']==120 and original['actual_physical_model_executions']==original['actual_compiler_executions']==0
  inventory=rm['original_HTTP_member_inventories'][str(a['id'])];assert {n for n in zz.namelist()if not n.endswith('/')}==set(inventory)
  for n,pin in inventory.items():
   body=zz.read(n);assert len(body)==pin['bytes']and H(body)==pin['sha256']
  assert row['all_actual_loaded_Python_source_HTTP_present_and_exact']and row['all_source_bytes_preserved_with_explicit_original_Git_workflow_locator'];contexts.add(row['system'])
 assert contexts=={'Windows','Linux'}and not r['new_native_four_physical_qualification']and not r['active_freezing_qualified']and not r['whole_SWAP_energy_qualified']and r['excluded_pair_actual_selections']==r['compiler_executions']==r['model_executions']==0
 return dict(status='ACTUAL_WINDOWS_LINUX_ORIGINAL_PRESSURE_PRESERVING_WARM_INPUT_BOUNDARY_QUALIFIED',actual_input_actor=sci,actual_independent_reader=reader,original_run=48697020982,compact_data=data,compact_sha256=sha,original_HTTP_data=r['original_HTTP_data'],actual_input_receipts=24,actual_intended_input_refusals=240,original_native_input_contexts=4,original_native_input_boundaries_per_host=12,actual_current_input_hosts=sorted(contexts),missing_original_HTTP_workflow_members_not_invented=True,retained_original_workflow_source_locations=r['retained_original_workflow_source_locations'],native_two_current_host_input_qualified=True,new_native_four_physical_qualification=False,active_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_closed_owner_executed=False,new_models=0)
