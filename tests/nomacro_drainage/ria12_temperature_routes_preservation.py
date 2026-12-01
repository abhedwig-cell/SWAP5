"""Whole physical-source inverses, unchanged default programs and old native trajectories."""
from contextlib import ExitStack
import hashlib,io,json,re,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_temperature_routes_context_archive_science import native
from ria12_temperature_routes_context_science import producer_sources
from ria12_temperature_routes_parent_feedback import CASES
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
PARENT='0805908fc55c5c74951053a4803a6e6134311523'
EMITTER='c132fc9aece36635e99986517c99853006594836'
PREFLIGHT='HYDRAULIC25_WINDOWS_PREFLIGHT_RAW_V1'
PREFLIGHT_SHA='409f9e575e0e264f372aa97c5f9234927894413129707d689b4580241ac90c10'


def inverse():
 path='integration/f-ci/nomacro-complete01/HYDRAULIC25_PHYSICAL_SOURCE_EDITS_V1.json'
 q=json.loads(git('show','HEAD:'+path));assert q['actual_parent']==PARENT and len(q['files'])==7
 changed=git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines();assert set(changed)==set(q['files'])
 for name,item in q['files'].items():
  actual=git('show','HEAD:'+name);before=git('show',PARENT+':'+name)
  assert SHA(actual)==item['staged_git_sha256'] and SHA(before)==item['parent_git_sha256']
  restored=actual.decode('utf-8')
  for edit in reversed(item['literal_edits']):
   assert restored.count(edit['after'])==1;restored=restored.replace(edit['after'],edit['before'],1)
  assert restored.encode()==before
 assert q['physical_equations_changed'] is q['native_codec_changed'] is False
 return dict(complete_literal_parent_inverse_files=7,parent=PARENT,physical_equations_changed=False,native_codec_changed=False)


def sources(proof):
 assert not git('diff','--name-only',EMITTER,'HEAD','--','app','src','tools','reference')
 with ExitStack() as stack:
  store=Archive(proof,PREFLIGHT,stack);assert store.record['sha256']==PREFLIGHT_SHA
  old=Archive(GitArchiveSource(R,PARENT),'HYDRAULIC24_COMPONENT_AND_SOURCE_RAW_V1',stack)
  assert old.record['sha256']=='34c7d53c0e7725f56c732f416b5d10919569ca720d89f953272aaef1b79acfd8'
  default=json.loads(store.get('actual-observations/HYDRAULIC25_DEFAULT_SOURCE_EMISSIONS_V1.json'))
  previous=json.loads(old.get('observations/HYDRAULIC24_DEFAULT_SOURCE_EMISSIONS_V1.json'))
  assert default['actual_source']==EMITTER and default['passes']==64 and len(default['contexts'])==64
  key=lambda v:tuple(v[k] for k in ['family','case','optimization'])
  baseline={key(v):v for v in previous['contexts']};assert len(baseline)==64
  fields=['generated','donor_flags','donor_modules','ttutil_modules','ttutil_library','unchanged_donor_objects','implicit_tabular_witness_selected']
  for item in default['contexts']:
   address=key(item);before=baseline[address];actual=item['actual_emission']
   assert actual['actual_head']==EMITTER and actual['compiler_executions']==actual['model_executions']==0
   assert item['inputs']==before['inputs'] and item['options']==before['options']
   for field in fields:assert actual[field]==before['actual_emission'][field]
   for name,digest in actual['generated'].items():
    raw=store.get('actual-default-source-emissions/DEFAULT/'+'/'.join(address)+'/'+name)
    assert SHA(raw)==digest and raw==old.get('actual-emissions/DEFAULT/'+'/'.join(address)+'/'+name)
  active=json.loads(store.get('actual-observations/HYDRAULIC25_CURRENT_SOURCE_EMISSIONS_V1.json'))
  assert active['actual_source']==EMITTER and len(active['contexts'])==80 and not active['failures']
  for item in active['contexts']:
   opt=item['optimization'];case=item['case'];emission=item['actual_emission'];assert emission['actual_head']==EMITTER and emission['compiler_executions']==emission['model_executions']==0
   actual_manifest=json.loads((proof/('HYDRAULIC25_WINDOWS_'+opt+'_FULL40_RAW_V1.json')).read_bytes())
   for name,digest in emission['generated'].items():
    # Fixed whole-archive hashes are independently enforced by the Windows reader.
    assert actual_manifest['members']['windows/'+opt+'/'+case+'/compiled/'+name]['sha256']==digest
    raw=store.get('actual-new-source-emissions/'+case+'/'+opt+'/'+name);assert SHA(raw)==digest
  return dict(status='WHOLE_SEVEN_FILE_PARENT_INVERSES_DEFAULT64_EXACT_AND_NEW80_PROGRAM_EMISSIONS_PASS',physical_source=inverse(),default_complete_source_flags_and_SDK_closures_exact=64,new_full_cohort_generated_program_contexts_exact=80,old_BUILD_rebound=False,compiler_executions=0,model_executions=0)


def old_native(proof,platform):
 assert platform in ['Windows','Ubuntu'];reports=[];pairs={}
 with ExitStack() as stack:
  preflight=Archive(proof,PREFLIGHT,stack) if platform=='Windows' else None
  if preflight:assert preflight.record['sha256']==PREFLIGHT_SHA
  for opt in ['O0','O2']:
   with ExitStack() as current:
    if platform=='Windows':
     store=preflight;root='current-parent-native/'+opt;compiled='compiled-current-parent-native/'+opt
     old=Archive(GitArchiveSource(R,PARENT),'HYDRAULIC24_WINDOWS_'+opt+'_FULL54_RAW_V1',current)
     locations={v['case']:v for v in json.loads(old.get('observations/EXACT_ORIGINAL_PATH_TO_ARCHIVE_LOCATIONS_V1.json'))['locations']}
     old_profiles={case:locations[case]['archive_profile'] for case in CASES};old_inputs={case:locations[case]['archive_inputs'] for case in CASES}
    else:
     store=Archive(proof,'HYDRAULIC25_FIRST_SUCCESS_UBUNTU_'+opt+'_ORIGINAL_V2',current);root='parent-native-preservation';compiled='compiled-parent'
     old=Archive(GitArchiveSource(R,PARENT),'HYDRAULIC24_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1',current)
     old_profiles={case:'runtime/current/'+case for case in CASES};old_inputs={case:'inputs/'+case for case in CASES}
     restored=json.loads(store.get('original-reuse/RESULT.json'))
     assert restored['actual_original_M24_prior_reference_archive_sha256']==old.record['sha256']
     for name,item in restored['actual_original_M24_prior_references_restored_without_rebinding'].items():
      raw=old.get(name);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
    q=json.loads(store.get(root+'/PRESERVATION.json'));assert q['status']=='THREE_CURRENT_OLD_NUMERIC_NATIVE_CONTEXTS_TWO_DAY_LEDGER_COMPLETE_NATIVE_EXACT_AND_COMPILED_REFUSALS_PASS'
    assert q['optimization']==opt and len(q['contexts'])==3 and {v['case'] for v in q['contexts']}==set(CASES)
    for item in q['contexts']:
     case=item['case'];profile=root+'/'+case;build=compiled+'/'+case+'/bundle';prior=old_profiles[case]
     raw=store.get(profile+'/RESULT.json');before=old.get(prior+'/RESULT.json');fresh=json.loads(raw);accepted=json.loads(before)
     assert SHA(raw)==item['current_profile_sha256'] and SHA(before)==item['original_profile_sha256']
     assert fresh['days']==2 and accepted['days']==35 and fresh['selected']==accepted['selected'] and fresh['input_inventory']==accepted['input_inventory']
     assert fresh['actual_binary_producer_source']==item['actual_current_binary_producer'] and accepted['actual_binary_producer_source']==item['actual_original_binary_producer']
     assert not git('diff','--name-only',fresh['actual_binary_producer_source'],'HEAD','--','app','src','tools','reference')
     daily=store.get(profile+'/trajectory/daily.jsonl');assert len(daily.splitlines())==2 and daily.splitlines()==old.get(prior+'/trajectory/daily.jsonl').splitlines()[:2]
     with zipfile.ZipFile(io.BytesIO(store.get(profile+'/trajectory/accepted-column-1-day-2.zip'))) as z,zipfile.ZipFile(io.BytesIO(old.get(prior+'/trajectory/accepted-column-1-day-2.zip'))) as old_z:
      payload={name:z.read(name) for name in ['macro.bin','result.end']}
      for name,raw in payload.items():assert raw==old_z.read(name) and SHA(raw)==item['complete_native_payload_exact'][name]['sha256']
     text=old.get(old_inputs[case]+'/swap.swp').decode('cp1252')
     table=re.findall(r'(?mi)^\s*ISUBLAY\s+ISOILLAY\s+HSUBLAY\s+NCOMP\s*\n(.*?)^\* End of table',text,re.S);assert len(table)==1
     nodes=sum(int(line.split('!')[0].split()[3]) for line in table[0].splitlines() if line.split('!')[0].strip())
     result=native(store,root+'/native-'+case,profile,build,fresh['selected'],nodes,2)
     assert result['compiled_native_refusals']==item['current_compiled_native_refusals']
     pair=(daily,payload)
     if case in pairs:assert pair==pairs[case]
     else:pairs[case]=pair
     reports.append(dict(case=case,optimization=opt,actual_binary_producer=fresh['actual_binary_producer_source'],whole_two_day_original_ledger_and_native_bytes_exact=True,native=result))
 return dict(status='THREE_EXISTING_NATIVE_ROUTES_CURRENT_O0_O2_COMPLETE_ORIGINAL_LEDGER_AND_NATIVE_PAYLOAD_EXACT',platform=platform,contexts=reports,unchanged_full35_periods_replayed=0,actual_original_payload_or_BUILD_rebound=False,compiler_executions=0,model_executions=0)
