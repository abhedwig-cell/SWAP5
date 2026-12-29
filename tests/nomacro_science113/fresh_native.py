"""Read original native113 bytes and independently bind reused input objects."""
import argparse,io,json,pathlib,sys,traceback,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science113.inspect import observe,same

def inspect(read,head,host,pins):
 q=json.loads(read('NATIVE113.json'));assert q['actual_source']==head and q['status']=='NATIVE113_CURRENT_HOST_O0_O2_ORIGINAL_READER_ALLOCATED_N34_PRIVATE_EXTENT_DIRECT_RETRY_EXPORT_OWNER_PENDING_AND_REAL_WITNESS_PASS' and q['public_model_periods_reexecuted']==q['production_component_compiles']==0
 recovery=json.loads(read('INPUT_MATERIALIZATION113.json'));assert same(recovery,q['original_recovery']) and recovery['actual_recovery_source']==head and recovery['host']==host and recovery['compiler_executions']==recovery['model_executions']==0
 oldpin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['native112_'+host.lower()];assert same(recovery['original_native112_custody'],oldpin);old=Archive(oldpin);aid=str(oldpin['original_artifact_id']);body=old.read('original-http/'+aid+'.zip');assert H(body)==oldpin['original_HTTP_sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;local=Archive(pins['local113']);materialized=recovery['materialized']
 for name,row in materialized.items():
  locator=row['original_locator']
  if 'original_HTTP_member' in locator:assert same(locator['native112'],oldpin);raw=z.read(locator['original_HTTP_member'])
  else:assert same(locator['retained'],pins['local113']);raw=local.read(locator['logical'])
  assert len(raw)==row['bytes'] and H(raw)==row['sha256'],('Changed actual reused native input',host,name)
 reports={};source_files=0;object_inputs=0;executables=0
 for opt in ['O0','O2']:
  actual=observe(read,'raw/'+opt);assert same(actual,q['contexts'][opt]) and same(actual,json.loads(read('FRESH_NATIVE113_'+opt+'.json')));reports[opt]=actual;roll=json.loads(read('raw/'+opt+'/ROLLBACK113.json'));binding=recovery['current_build_bindings'][opt];assert actual['compiler_sha256']==binding['compiler_sha256'] and roll['actual_public_BUILD_sha256']['literal']==binding['literal_BUILD_sha256'] and roll['actual_public_BUILD_sha256']['selected']==binding['selected_BUILD_sha256']
  for route in ['literal','selected']:
   oldmeta=json.loads(z.read(opt+'/build/'+route+'/BUILD.json'));assert oldmeta['compiler_sha256']==roll['compiler_sha256'] and oldmeta['actual_source']==roll['actual_public_bundle_sources'][route]
  assert read('products/'+opt+'/driver113.f90')==read('raw/'+opt+'/ACTUAL_DRIVER113.f90');source_files+=1
  for event in roll['events']:
   for path,sha in event['input_object_sha256'].items():
    normalized=path.replace('\\','/')
    if '/input-cache/' in normalized:key=normalized.split('/input-cache/',1)[1];assert materialized[key]['sha256']==sha
    elif '/products/' in normalized:key='products/'+normalized.split('/products/',1)[1];assert H(read(key))==sha
    else:raise AssertionError(('Unbound native link input',path))
    object_inputs+=1
   if event['kind']=='thermal_driver_processes':
    name=event['argv'][0].replace('\\','/');assert '/products/' in name;key='products/'+name.split('/products/',1)[1];assert H(read(key))==event['executable_sha256'];executables+=1
 return dict(status='INDEPENDENT_ORIGINAL_NATIVE113_ALLOCATED_STATE_AND_EXACT_REUSED_INPUT_OBJECTS_READ_PASS',actual_native_source=head,host=host,contexts=reports,reused_actual_input_files_bound=len(materialized),prelink_object_inputs_bound=object_inputs,actual_executed_binary_calls_bound=executables,actual_driver_sources_bound=source_files,private_managed_refusals=sum(v['actual_private_managed_refusals'] for v in reports.values()),invalid_private_import_refusals=sum(v['actual_invalid_private_import_refusals'] for v in reports.values()),actual_omitted_restore_reader_refusals=sum(v['actual_omitted_restore_reader_refusal'] for v in reports.values()),production_component_compiles=0,public_model_periods_reexecuted=0,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)

def run(http,out):
 assert not out.exists();custody=json.loads((http/'ORIGINAL_HTTP_CUSTODY113.json').read_bytes());assert custody['actual_conclusion']=='success' and len(custody['original_HTTPs'])==2;pins=json.loads((R/'integration/nomacro-science113/CURRENT_CUSTODY_V1.json').read_bytes());q=dict(status='BEFORE_INDEPENDENT_ORIGINAL_NATIVE113_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_custody=custody,hosts={},model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)
 try:
  for row in custody['original_HTTPs']:
   body=(http/(str(row['artifact'])+'.zip')).read_bytes();assert len(body)==row['bytes'] and H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;members=json.loads((http/(str(row['artifact'])+'-MEMBERS.json')).read_bytes());assert len(members)==row['members']
   for name,r in members.items():raw=z.read(name);assert len(raw)==r['bytes'] and H(raw)==r['sha256']
   host='Windows' if 'windows' in row['name'] else 'Ubuntu';assert host not in q['hosts'];q['hosts'][host]=inspect(z.read,custody['actual_source'],host,pins);print('Independently read native113 '+host,flush=True)
  assert set(q['hosts'])=={'Windows','Ubuntu'};q.update(status='INDEPENDENT_ORIGINAL_NATIVE113_FOUR_PROFILE_ALLOCATED_STATE_EXACT_REUSED_INPUTS_EXTENT_DIRECT_RETRY_OWNER_PENDING_AND_REAL_WITNESS_PASS',actual_private_managed_refusals=sum(v['private_managed_refusals'] for v in q['hosts'].values()),actual_invalid_private_import_refusals=sum(v['invalid_private_import_refusals'] for v in q['hosts'].values()),actual_omitted_restore_reader_refusals=sum(v['actual_omitted_restore_reader_refusals'] for v in q['hosts'].values()))
 except BaseException as e:q.update(status='INDEPENDENT_NATIVE113_READER_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e),traceback=traceback.format_exc());raise
 finally:out.write_text(json.dumps(q,indent=2)+'\n')
 print(json.dumps({k:v for k,v in q.items() if k not in ['original_custody','hosts']}));return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--http-directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(a.http_directory,a.output)
