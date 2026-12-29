"""Read exact original program closure and matching platform SDK proof."""
import hashlib,json,subprocess
from pathlib import Path
from ria12_inactive_aquifer_preflight import archive_identity,locations
from ria12_temperature_routes_portable_bootstrap import native_parent
from ria12_aquifer_composition_accepted_programs import AcceptedPrefix
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def preflight(store,record_root,emissions,emission_root,input_store,transport,platform,opt):
 raw=store.get(record_root+'/RESULT.json');q=json.loads(raw)
 assert q['status'] in ['TWENTY_TWO_CURRENT_AQUIFER_RIA_DOMAINS44_SOURCE_SDK_CLOSURES_OLD_PROGRAMS_EXACT_PASS_NOT_MODEL_QUALIFIED','TWENTY_TWO_CURRENT_AQUIFER_RIA_DOMAINS_SOURCE_SDK_CLOSURES_OLD_PROGRAMS_EXACT_PASS_NOT_MODEL_QUALIFIED']
 assert q.get('platform','Windows')==platform and q['compiler_executions']==q['model_executions']==0
 source_raw=input_store.get('SOURCE.json');source=json.loads(source_raw)
 assert SHA(source_raw)==q['actual_input_SOURCE_sha256']
 items={v['case']:v for v in source['records']};assert len(items)==22
 selected=[v for v in q['contexts'] if v['optimization']==opt];assert len(selected)==22 and {v['case'] for v in selected}==set(items)
 closures={}
 for record in selected:
  case=record['case'];item=items[case];before=record['actual_zero_aquifer_emission'];after=record['actual_aquifer_emission']
  assert before['actual_head']==after['actual_head']==q['actual_source']
  assert before['compiler_executions']==before['model_executions']==after['compiler_executions']==after['model_executions']==0
  name,digest=archive_identity(item['actual_original_input_archive'],platform,opt);old=AcceptedPrefix(transport,name)
  assert old.record['sha256']==digest==record['actual_accepted_archive_sha256']
  address=locations(old,platform)[item['actual_original_case']]['archive_build'];old_raw=old.get(address+'/BUILD.json');identity=json.loads(old_raw)['identity']
  assert SHA(old_raw)==record['actual_original_BUILD_sha256']
  assert before['generated'].keys()==identity['donor_generated'].keys()
  parent_root=emission_root+'/parent-programs/'+case+'/'+opt;current_root=emission_root+'/aquifer-programs/'+case+'/'+opt
  for filename,digest in before['generated'].items():
   current=emissions.get(parent_root+'/'+filename);original=old.get(address+'/'+filename)
   assert SHA(current)==digest
   if name.startswith('HYDRAULIC24_') and filename=='ria12_active_native.f90':assert native_parent(current)==original
   else:assert current==original
  for filename,digest in after['generated'].items():assert SHA(emissions.get(current_root+'/'+filename))==digest
  for field,old_field in [('donor_flags','donor_flags'),('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert after[field]==before[field]==identity[old_field]
  providers={'mod_aquifer_solute_reservoir.f90':'src/process/mod_aquifer_solute_reservoir.f90','original_output_aquifer_domain.f90':'app/hybrid_water/original_output_aquifer_domain.f90','ria12_active_native.f90':'app/hybrid_water/ria12_active_native.f90','ria12_active_aquifer_native.f90':'app/hybrid_water/ria12_active_aquifer_native.f90'}
  for filename,path in providers.items():
   custody=record['actual_provider_custody'][filename];canonical=git('show',q['actual_source']+':'+path)
   assert custody['actual_Git_sha256']==SHA(canonical) and custody['actual_Git_blob']==git('rev-parse',q['actual_source']+':'+path).decode().strip()
   actual=emissions.get(current_root+'/'+filename);assert SHA(actual)==custody['actual_emitted_sha256']
   if custody['actual_writer']=='existing-canonical-text-writer':assert actual==canonical
   else:
    assert custody['actual_writer']=='existing-raw-byte-copy' and SHA(actual)==custody['actual_working_raw_sha256']
    # This proves the recorded actual writer's bytes without rewriting them.
    assert actual==canonical or (custody['actual_attributes']['text']=='unspecified' and actual.replace(b'\r\n',b'\n')==canonical)
  solute=emissions.get(current_root+'/solute.f90').decode('cp1252')
  lines=solute.splitlines();anchor="          call rdsdor ('cdraini',0.0d0,100.0d0,cdrain)";capture_inputs='          call ria12_aquifer_inputs_capture([daquif,poros,kfsat,decsat,cdrain])'
  assert lines.count(anchor)==lines.count(capture_inputs)==1 and lines.index(capture_inputs)==lines.index(anchor)+1
  native=emissions.get(current_root+'/macropore.f90').decode('cp1252');parent=emissions.get(parent_root+'/macropore.f90').decode('cp1252')
  # read_text in the producer performs universal newline decoding. Here the
  # bytes remain intact; decode individual split lines for the same anchors.
  native_lines=native.splitlines();parent_lines=parent.splitlines()
  capture='      call ria12_active_capture()';restore='      if (restoring) then'
  assert native_lines.count(capture)==parent_lines.count(capture)==1
  begin=native_lines.index(capture);prior=parent_lines.index(capture)
  assert native_lines[begin+1:native_lines.index(restore,begin)]==parent_lines[prior+1:parent_lines.index(restore,prior)]
  for flag in ['.true.','.false.']:
   first='        call ria12_aquifer_inputs_checkpoint(unit,'+flag+')';second='        call ria12_active_checkpoint(unit,'+flag+')'
   assert native_lines.count(first)==native_lines.count(second)==1 and native_lines.index(second)==native_lines.index(first)+1
  closures[case]=after
 return dict(actual_source=q['actual_source'],actual_result_sha256=SHA(raw),optimization=opt,actual_original_program_and_SDK_closures=22,original_metadata_and_emitted_bytes_rewritten=False,compiler_executions=0,model_executions=0),closures
