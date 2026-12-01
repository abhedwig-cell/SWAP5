"""Read both actual platforms and optimizations without compiler or model execution."""
from contextlib import ExitStack
import hashlib,json,subprocess
from pathlib import Path
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from implicit_hydraulic_state_portable_source import sdk as verify_sdk
from ria12_inactive_aquifer_accepted_prefixes import capsule,AcceptedPrefix
from ria12_inactive_aquifer_preflight import archive_identity,locations
from ria12_inactive_aquifer_archive_science import observe,input_identity
from ria12_temperature_routes_portable_bootstrap import native_parent
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM as SDK_STEM
from ria12_active_mean_limits_accepted_sources import AcceptedMembers,STEM as READER_STEM
R=Path(__file__).resolve().parents[2]
PARENT='b574e1b677ceead5a80ccafb0bf28c3d9b571a4c'
WINDOWS='15312801064deef71e86a43169bb87713df9d206'
UBUNTU='b5769544b2bec81e3a1018edba5b3d6af25aec30'
WIN_STEM='INACTIVE_AQUIFER26_WINDOWS_FRESH_NATIVE_AND_SOURCE_RAW_V1'
WIN_SHA='1a712bf4f64be46a1327cdcb64f21d61ec4042e47ffc86139ce39f82e760dfc9'
PORTABLE={'O0':(15466945224,'581fd3b4b23e896941801e56ad00f879c636db8bb596fa2e106933b092fea4d5'),'O2':(15465613889,'0f5f0525e9b3f8f12787d2ea49187573acdc5621cd5ffc030208b48dfa37dbc9')}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def preflight(store,root,emissions,inputs,transport,platform,opt):
 raw=store.get(root+'/RESULT.json');q=json.loads(raw);source=json.loads(store.get(inputs+'/SOURCE.json'))
 assert q['status'] in ['TWENTY_FOUR_LITERAL_INACTIVE_CARD_DOMAINS_AND48_CURRENT_PROGRAM_SDK_CLOSURES_PASS_ACTIVE_CDE_STILL_REFUSED','TWENTY_FOUR_LITERAL_INACTIVE_CARD_DOMAINS_CURRENT_PROGRAM_SDK_CLOSURES_PASS_ACTIVE_CDE_STILL_REFUSED']
 assert q['actual_input_SOURCE_sha256']==SHA(store.get(inputs+'/SOURCE.json')) and q['compiler_executions']==q['model_executions']==0
 selected=[v for v in q['contexts'] if v['optimization']==opt];assert len(selected)==24
 items={(v['case'],v['variant']):v for v in source['records']};assert len(items)==24
 for record in selected:
  case,variant=record['case'],record['variant'];item=items[(case,variant)]
  name,digest=archive_identity(item['actual_immutable_input_archive'],platform,opt);old=AcceptedPrefix(transport,name);assert old.record['sha256']==digest
  input_identity(store,inputs+'/'+variant+'/'+case,item,old)
  address=locations(old,platform)[case];before=json.loads(old.get(address['archive_build']+'/BUILD.json'))['identity'];emitted=record['actual_emission']
  assert emitted['actual_head']==q['actual_source'] and emitted['compiler_executions']==emitted['model_executions']==0
  assert set(emitted['generated'])==set(before['donor_generated'])
  for filename,digest in emitted['generated'].items():
   value=store.get(emissions+'/'+variant+'/'+case+'/'+opt+'/'+filename);assert SHA(value)==digest
   expected=old.get(address['archive_build']+'/'+filename)
   if name.startswith('HYDRAULIC24_') and filename=='ria12_active_native.f90':assert native_parent(value)==expected
   else:assert value==expected
  for field,old_field in [('donor_flags','donor_flags'),('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert emitted[field]==before[old_field]
 assert len(q['active_CDE_aquifer_refusals'])==2
 for refusal in q['active_CDE_aquifer_refusals']:
  # The producer records its declared input-family key. Resolve the actual
  # same-platform old member separately; preserve the original metadata.
  name,digest=archive_identity(refusal['actual_input_archive'],platform,opt);old=AcceptedPrefix(transport,name)
  original=old.get('inputs/'+refusal['case']+'/swap.swp');assert SHA(original)==refusal['original_sha256']
  mutant=store.get(root+'/'+refusal['actual_input_archive']+'-CDE-SWBR1-refused.swp');assert SHA(mutant)==refusal['mutant_sha256']
  assert 'bounded original primary daily water/CDE state domain' in refusal['actual_error']
 return dict(actual_source=q['actual_source'],actual_result_sha256=SHA(raw),optimization=opt,actual_variant_programs_and_SDK_closures=24,actual_active_CDE_aquifer_refusals=2,old_metadata_family_keys_preserved=True,actual_original_same_platform_bytes_verified=True,compiler_executions=0,model_executions=0)


def portable_reuse(store,original,opt):
 q=json.loads(store.get('original-reuse/RESULT.json'))
 assert q['status']=='EXACT_ACCEPTED_ORIGINAL_PLATFORM_SDK_AND_READER_RESTORED_NO_MODELS_OR_BUILD_REBINDING'
 assert q['actual_source']==UBUNTU and q['optimization']==opt and q['actual_admitted_parent']==PARENT
 assert q['old_SOURCE_BUILD_or_path_fields_rewritten'] is False and q['current_toolchain_exact'] is True
 assert q['compiler_executions']==q['model_executions']==0
 for name,item in q['restored'].items():
  raw=original.get(name);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
  expected='/home/runner/work/_temp/'+('provider/'+name.removeprefix('original-provider/') if name.startswith('original-provider/') else 'proof/'+name)
  assert item['path']==expected
 assert SHA(original.get('original-provider/PREPARED.json'))==q['original_provider_record_sha256']
 assert SHA(original.get('reader/RESULT.json'))==q['original_oracle_record_sha256']
 oracle=json.loads(original.get('reader/RESULT.json'))
 assert oracle['executable']==q['original_reader_executable_path_preserved']=='/home/runner/work/_temp/proof/compiled-reader/original_reader.exe'
 assert SHA(original.get('reader/original_reader.exe'))==oracle['executable_sha256']==q['original_reader_executable_sha256']
 return dict(actual_restore_result_sha256=SHA(store.get('original-reuse/RESULT.json')),original_provider_and_reader_bytes_and_paths_exact=True,old_source_or_BUILD_rebound=False)


def audit(proof,platform):
 assert platform in ['Windows','Ubuntu'];producer=WINDOWS if platform=='Windows' else UBUNTU
 assert not git('diff','--name-only',producer,'HEAD','--','app','src','tools','reference')
 reports=[];pairs={};captures=[];pref=[];reuse=[]
 head=git('rev-parse','HEAD').decode().strip()
 with ExitStack() as stack:
  transport=capsule(head,stack)
  if platform=='Windows':
   raw=Archive(proof,WIN_STEM,stack);assert raw.record['sha256']==WIN_SHA
   captured=source_capture(raw,stack,WINDOWS,'actual-source-custody');captured.update(controller(raw,stack,WINDOWS,'actual-controller-source'));captures.append(captured)
   sdk=Archive(GitArchiveSource(R,PARENT),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
   assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e'
   readers=AcceptedMembers(Archive(GitArchiveSource(R,PARENT),READER_STEM,stack),'RIA12_ACTIVE_CONSTITUTIVE23_NOHEAT_WINDOWS_RAW_V1')
  else:dependencies=Archive(GitArchiveSource(R,PARENT),SDK_STEM,stack)
  for opt in ['O0','O2']:
   with ExitStack() as current:
    if platform=='Windows':
     store=raw;root='windows/'+opt+'/observations';compiled='windows/'+opt+'/compiled';inputs='inputs';pref_root='passed-source-preflight';emissions='actual-source-emissions'
     oracle=json.loads(readers.get('original-reader/'+opt+'/RESULT.json'));assert SHA(readers.get('original-reader/'+opt+'/original_reader.exe'))==oracle['executable_sha256']
    else:
     store=Archive(proof,'INACTIVE_AQUIFER26_FIRST_SUCCESS_UBUNTU_'+opt+'_ORIGINAL_V1',current)
     assert (store.record['official_artifact_id'],store.record['sha256'])==PORTABLE[opt] and store.record['original_run']==46605885118 and store.record['actual_scientific_producer']==UBUNTU
     captured=source_capture(store,current,UBUNTU);captured.update(controller(store,current,UBUNTU,'controller-source'));captures.append(captured)
     workflow='.github/workflows/nomacro-inactive-aquifer-reader26-ubuntu.yml';expected=git('show',UBUNTU+':'+workflow)
     assert store.get('actual-workflow.yml')==expected and store.get('actual-workflow-git-blob.txt').decode().strip()==hashlib.sha1(b'blob '+str(len(expected)).encode()+b'\0'+expected).hexdigest()
     original=AcceptedPlatform(dependencies,opt);reuse.append(portable_reuse(store,original,opt));oracle=json.loads(original.get('reader/RESULT.json'))
     root='runtime';compiled='compiled-runtime';inputs='inputs';pref_root='source-preflight';emissions='source-emissions'
    pref.append(preflight(store,pref_root,emissions,inputs,transport,platform,opt))
    source=json.loads(store.get(inputs+'/SOURCE.json'));items=[v for v in source['records'] if v['selected_short_native_discriminator']];assert len(items)==12
    batch=json.loads(store.get(root+'/BATCH.json'));assert batch['actual_source']==producer and batch['optimization']==opt
    assert batch['status']=='TWELVE_FRESH_CURRENT_INACTIVE_AQUIFER_CARD_TWO_DAY_COLD_WHOLE_ORIGINAL_LEDGER_NATIVE_AND_REFUSALS_PASS'
    assert len(batch['contexts'])==12 and batch['actual_primary_days']==24 and batch['actual_exact_cold_windows']==12 and batch['actual_compiled_native_refusals']==351
    for item in items:
     case=item['case'];name,digest=archive_identity(item['actual_immutable_input_archive'],platform,opt);old=AcceptedPrefix(transport,name);assert old.record['sha256']==digest
     location=dict(profile=root+'/'+case,build=compiled+'/'+case+'/bundle',inputs=inputs+'/'+item['variant']+'/'+case,native=root+'/native-'+case)
     observed,pair=observe(store,location,item,old,locations(old,platform)[case]);assert observed['actual_binary_producer']==observed['actual_trajectory_observer']==producer
     native_record=json.loads(store.get(location['native']+'/RESULT.json'));assert native_record['original_reader_executable_sha256']==oracle['executable_sha256']
     identity=json.loads(store.get(location['build']+'/BUILD.json'))['identity']
     if platform=='Windows':observed['actual_original_mixed_SDK_binding']=verify_sdk(sdk,identity)
     else:
      for field,path in [('donor_objects','swap-obj'),('donor_modules','swap-obj'),('ttutil_modules','ttutil-obj')]:
       for filename,digest in identity[field].items():assert SHA(original.get('original-provider/build/'+path+'/'+filename))==digest
      assert SHA(original.get('original-provider/build/ttutil-obj/libttutil.a'))==identity['ttutil_library']
     if case in pairs:assert pair==pairs[case],'Actual O0/O2 whole physical bytes differ: '+case
     else:pairs[case]=pair
     reports.append(observed);print('INACTIVE_CARD_INDEPENDENT_ARCHIVE_SCIENCE_PASS',platform,opt,case,flush=True)
 assert len(reports)==24 and sum(v['compiled_native']['compiled_native_refusals'] for v in reports)==702
 return dict(status='ACTUAL_CURRENT_INACTIVE_CARD_INPUT_PROGRAM_COLD_NATIVE_ORIGINAL_PREFIX_ARCHIVE_SCIENCE_PASS',platform=platform,contexts=reports,actual_source_and_controller_captures=captures,source_preflight=pref,original_portable_SDK_reuse=reuse,physically_executed_short_contexts=24,primary_days=48,exact_cold_windows=24,native_own_positives=24,compiled_native_refusals=702,whole_O0_O2_primary_ledgers_and_native_payloads_exact=True,old_full35_periods_replayed=0,new_full35_coverage_claimed=False,new_thermal_global_water_limit_invented=False,old_source_BUILD_or_checkpoint_envelopes_rebound=False,compiler_executions=0,model_executions=0,canonical_admission=False)
