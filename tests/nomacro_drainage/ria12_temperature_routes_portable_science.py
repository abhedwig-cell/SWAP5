"""Read original Ubuntu artifacts, actual SDK bytes and current strict operators."""
from contextlib import ExitStack
import hashlib,io,json,subprocess,tarfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from analytical_hydraulic_archives import Archive
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM,EXPECTED_SHA,ORIGINAL_SHA
from ria12_temperature_routes_context_science import observe
from ria12_temperature_routes_component_science import observe as component
from ria12_temperature_routes_portable_bootstrap import native_parent
from ria12_temperature_routes_windows_science import originals,batch,finish
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
PRODUCER='2c7936ce7ea861de2874029bb02debdaf2cded16'
ORIGINAL='b5c49d1888e8f79fca53e1a80d7657cee3d11549'
EXPECTED={'O0':(15457897939,'905e6c1b2a50fdd101da5b99ac756edb6f4fe9d44ec80cf8aa7850d453bd5320'),'O2':(15459470355,'1506a429d54a0efe11ef4906512394484a0faffd138fd3130e040f1e3aebdcc2')}


def reuse(store,original,opt):
 raw=store.get('original-reuse/RESULT.json');q=json.loads(raw)
 assert q['status']=='ACCEPTED_ORIGINAL_UBUNTU_PROVIDER_AND_ORACLE_REUSED_WITH_EXACT_BYTES_NO_REBINDING'
 assert q['actual_source']==PRODUCER and q['original_component_and_reader_source']==ORIGINAL
 assert q['actual_admitted_parent']=='49ce65ebbba6791eb1a9790295ea7ae28d507e4a' and q['actual_admission_source']=='5a139aea8d4ec3ead69edf22b14dd936aa47fcff'
 assert q['optimization']==opt and q['original_archive_sha256']==ORIGINAL_SHA[opt]
 assert q['original_BUILD_or_metadata_rewritten'] is False and q['current_toolchain_exact'] is True
 assert q['compiler_executions']==q['model_executions']==q['unchanged_original_component_models_replayed']==0 and q['unchanged_original_mean2_contexts_not_replayed']==30
 for name,item in q['restored'].items():
  value=original.get(name);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
  expected='/home/runner/work/_temp/'+('provider/'+name.removeprefix('original-provider/') if name.startswith('original-provider/') else 'proof/'+name)
  assert item['path']==expected
 prepared=original.get('original-provider/PREPARED.json');oracle_raw=original.get('reader/RESULT.json')
 assert SHA(prepared)==q['original_provider_record_sha256'] and SHA(oracle_raw)==q['original_oracle_record_sha256']
 oracle=json.loads(oracle_raw);assert oracle['actual_source']==ORIGINAL and oracle['optimization']==opt
 assert oracle['executable']==q['original_executable_path_preserved']=='/home/runner/work/_temp/proof/compiled-reader/original_reader.exe'
 assert SHA(original.get('reader/original_reader.exe'))==oracle['executable_sha256']==q['original_executable_sha256']
 manifest=json.loads(original.get('inputs/SOURCE.json'));items={v['case']:v for v in manifest['records'] if v['mean']==2}
 contexts=q['actual_mean2_source_preservation'];assert len(contexts)==len(items)==30 and {v['case'] for v in contexts}==set(items)
 for record in contexts:
  emitted=record['actual_emission'];case=record['case']
  assert emitted['actual_head']==PRODUCER and emitted['compiler_executions']==emitted['model_executions']==0 and 'functions.f90' not in emitted['generated']
  for name,digest in emitted['generated'].items():
   raw=store.get('original-reuse/mean2-source-preservation/'+case+'/'+name);assert SHA(raw)==digest
   parent=native_parent(raw) if name=='ria12_active_native.f90' else raw
   assert parent==original.get('compiled-runtime/'+case+'/bundle/'+name)
 return dict(status='ORIGINAL_PROVIDER_READER_AND_THIRTY_MEAN2_SOURCE_CONTEXTS_EXACT_EXCEPT_TWO_DECLARED_PERMISSION_GUARDS',actual_original_record_sha256=SHA(store.get('original-reuse/RESULT.json')),source_contexts=30,old_BUILD_or_namespace_rebound=False,compiler_executions=0,model_executions=0)


def audit(proof,optimizations=('O0','O2')):
 assert optimizations in [('O0',),('O2',),('O0','O2')]
 assert not git('diff','--name-only',PRODUCER,'HEAD','--','app','src','tools','reference')
 reports=[];pairs={};captures=[];components=[];reused=[]
 with ExitStack() as stack:
  inputs=originals(stack);dependencies=Archive(proof,STEM,stack);assert dependencies.record['sha256']==EXPECTED_SHA
  for opt in optimizations:
   with ExitStack() as current:
    store=Archive(proof,'HYDRAULIC25_FIRST_SUCCESS_UBUNTU_'+opt+'_ORIGINAL_V2',current)
    assert store.record['actual_scientific_producer']==PRODUCER and store.record['original_run']==46586353732
    assert (store.record['official_artifact_id'],store.record['sha256'])==EXPECTED[opt] and store.record['official_digest']=='sha256:'+store.record['sha256']
    captured=source_capture(store,current,PRODUCER);captured.update(controller(store,current,PRODUCER,'controller-source'));captures.append(captured)
    workflow='.github/workflows/nomacro-temperature-composition25-ubuntu.yml';expected=git('show',PRODUCER+':'+workflow)
    assert store.get('actual-workflow.yml')==expected and store.get('actual-workflow-git-blob.txt').decode().strip()==hashlib.sha1(b'blob '+str(len(expected)).encode()+b'\0'+expected).hexdigest()
    original=AcceptedPlatform(dependencies,opt);reused.append(reuse(store,original,opt))
    with tarfile.open(fileobj=io.BytesIO(store.get('controller-source.tar'))) as tar:controller_raw=tar.extractfile('tests/nomacro_drainage/ria12_temperature_routes_component.py').read()
    components.append(component(store,'component',opt,lambda name:original.get('original-provider/build/'+name),original.get('original-provider/PREPARED.json'),'compiled-component',controller_raw))
    assert components[-1]['mixed_SDK_different_words_recorded_without_qualification']==4
    original_functions=original.get('original-provider/build/swap-selected/functions.f90');oracle=json.loads(original.get('reader/RESULT.json'))
    items=batch(store,opt,'runtime/BATCH.json',PRODUCER)
    for case,item in items.items():
     location=dict(archive_profile='runtime/current/'+case,archive_build='compiled-runtime/'+case+'/bundle',archive_inputs='inputs/'+case,archive_native='runtime/native-'+case,archive_transactions='runtime/transactions-'+case)
     observed,pair=observe(store,location,item,inputs[item['family']],original_functions)
     science=observed['science'];assert science['actual_binary_producer']==science['actual_trajectory_observer']==PRODUCER and science['optimization']==opt
     native=json.loads(store.get(location['archive_native']+'/RESULT.json'));assert native['original_reader_executable_sha256']==oracle['executable_sha256']
     build=json.loads(store.get(location['archive_build']+'/BUILD.json'));identity=build['identity']
     for field,path in [('donor_objects','swap-obj'),('donor_modules','swap-obj'),('ttutil_modules','ttutil-obj')]:
      assert identity[field]
      for name,digest in identity[field].items():assert SHA(original.get('original-provider/build/'+path+'/'+name))==digest
     assert SHA(original.get('original-provider/build/ttutil-obj/libttutil.a'))==identity['ttutil_library']
     if case in pairs:assert pairs[case]==pair,'Actual Ubuntu O0/O2 physical bytes differ: '+case
     else:pairs[case]=pair
     reports.append(dict(case=case,family=item['family'],optimization=opt,science=observed))
     print('UBUNTU_TEMPERATURE_ARCHIVE_CONTEXT_PASS',opt,case,flush=True)
 result=finish(reports,pairs,captures,components,optimizations);result['original_provider_and_mean2_source_reuse']=reused;return result
