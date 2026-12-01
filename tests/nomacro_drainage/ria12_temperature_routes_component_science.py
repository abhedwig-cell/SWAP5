"""Read actual strict same-policy production operators and separate mixed diagnostic."""
from pathlib import Path
import hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()
POLICY='same-platform-scalar-original-and-current-strict-bit-identity-v2'
SOURCE='2c7936ce7ea861de2874029bb02debdaf2cded16'
SCALAR=['-fno-tree-loop-vectorize','-fno-tree-slp-vectorize']
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def observe(store,prefix,opt,provider_get,prepared_raw,compiled_prefix,controller_raw=None):
 raw=store.get(prefix+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='ACTUAL_ORIGINAL_CURRENT_ANALYTICAL_TEMPERATURE_COMPONENT_30_BIT_EXACT_ROWS_PASS_NOT_RUNTIME_ADMITTED'
 assert q['actual_source']==SOURCE and q['optimization']==opt
 assert q['model_days']==q['model_executions']==0 and q['runtime_admission'] is q['canonical_admission'] is False
 assert q['component_transcendental_policy']==POLICY and q['component_only_scalar_flags']==SCALAR
 prepared=json.loads(prepared_raw);assert SHA(prepared_raw)==q['actual_PREPARED_sha256'] and q['actual_toolchain']==prepared['toolchain']
 assert q['historical_project_claim'] is False
 if controller_raw is None:controller_raw=store.get(prefix+'/ria12_temperature_routes_component.py')
 assert SHA(controller_raw)==q['actual_controller_sha256']
 assert controller_raw.replace(b'\r\n',b'\n')==git('show',SOURCE+':tests/nomacro_drainage/ria12_temperature_routes_component.py')
 for item in q['original_object_closure']:
  assert item['name']!='temperature.o' and SHA(provider_get('swap-obj/'+item['name']))==item['sha256']
 assert len(q['original_object_closure'])==39
 assert SHA(provider_get('swap-obj/temperature.o'))==q['original_mixed_SDK_temperature_object']['sha256']
 assert SHA(provider_get('ttutil-obj/libttutil.a'))==q['actual_TTUtil_library_sha256']
 oracle=q['same_policy_original_temperature_oracle']
 assert oracle['original_source_modified'] is oracle['original_SDK_object_modified'] is False
 assert oracle['original_mixed_SDK_temperature_replaced_only_in_component_link'] is True
 assert SHA(provider_get('swap-selected/temperature.f90'))==oracle['source_sha256']
 assert SHA(store.get(compiled_prefix+'/same_policy_original_temperature.o'))==oracle['object_sha256']
 sources={}
 for name,item in q['source_files'].items():
  basename=Path(name).name
  if name.startswith(('src/','tests/')):
   value=store.get(prefix+'/'+basename);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
   assert value.replace(b'\r\n',b'\n')==git('show',SOURCE+':'+name)
   sources[name]=value
 assert len(sources)==6
 template=store.get(prefix+'/ria12_temperature_routes_probe.f90')
 assert SHA(template)==q['actual_driver_sha256']
 assert template.replace(b'\r\n',b'\n')==git('show',SOURCE+':tests/nomacro_drainage/ria12_temperature_routes_probe.f90')
 assert q['original_input_bytes_unchanged'] and q['actual_original_reader_argument']=='actual.swp'
 assert SHA(store.get(prefix+'/actual-original-input.swp'))==q['actual_original_input']['sha256']=='4f1bbd1eea49481fce9ce88b2dff92f18c9daf8cbc49071ec8df0b9a19809355'
 labels=['compile-exact-original-temperature-same-policy',*[f'compile-{i}' for i in range(6)],'link-original-mixed-SDK-diagnostic','link-actual-same-policy-production-providers']
 assert len(q['compiler'])==len(labels)
 for item,label in zip(q['compiler'],labels):
  assert item['returncode']==0 and '-'+opt in item['command']
  for flag in [*SCALAR,'-ffp-contract=off','-ffpe-trap=invalid,zero,overflow']:assert flag in item['command']
  for kind in ['stdout','stderr']:assert SHA(store.get(prefix+'/'+label+'.'+kind))==item[kind+'_sha256']
 assert len(q['symbol_inspections'])==3
 for item in q['symbol_inspections']:
  streams={kind:store.get(prefix+'/'+item['label']+'.'+kind) for kind in ['stdout','stderr']}
  for kind,value in streams.items():assert SHA(value)==item[kind+'_sha256']
  if item['label']!='original-mixed-SDK-temperature-undefined-symbols':assert b'_ZGV' not in streams['stdout']
 labels=['actual-mixed-SDK-diagnostic-not-qualification','actual-original-and-current-profiles'];assert len(q['native'])==2
 outcomes={}
 for item,label in zip(q['native'],labels):
  streams={kind:store.get(prefix+'/'+label+'.'+kind) for kind in ['stdout','stderr']}
  assert item['returncode']==0 and not streams['stderr']
  for kind,value in streams.items():assert SHA(value)==item[kind+'_sha256']
  outcomes[label]=streams['stdout']
 diagnostic=outcomes[labels[0]];qualified=outcomes[labels[1]]
 assert diagnostic.count(b'ORIGINAL_MIXED_PROFILE_DIAGNOSTIC ')==30
 assert b'ORIGINAL_MIXED_PROFILE_DIAGNOSTIC_COMPLETE_NOT_A_QUALIFICATION_PASS' in diagnostic
 assert q['mixed_original_SDK_diagnostic']['status']=='DIAGNOSTIC_ONLY_NEVER_A_QUALIFICATION_PASS'
 assert diagnostic.count(b'ORIGINAL_MIXED_COMPONENT_WORD_DIFFERENCE ')==q['mixed_original_SDK_diagnostic']['different_words']
 assert qualified.count(b'ACTUAL_ANALYTICAL_PROFILE_EXACT ')==30
 assert b'ORIGINAL_CURRENT_ANALYTICAL_COMPONENT_30_EXACT_ROWS_TWO_INVALID_DAYS_REFUSED' in qualified
 assert q['current_original_profile_bit_exact_rows']==30 and q['current_invalid_day_contract_refusals']==2
 assert q['original_reader_initialization_exact'] and q['original_temperature_module_modified'] is False
 for stem,field in [('temperature_routes',q['actual_executable_sha256']),('mixed_sdk_temperature_diagnostic',q['mixed_original_SDK_diagnostic']['executable_sha256'])]:
  names=[prefix+'/'+stem+ending for ending in ['', '.exe'] if prefix+'/'+stem+ending in store.names];assert len(names)==1 and SHA(store.get(names[0]))==field
 return dict(status='REAL_ORIGINAL_CURRENT_SAME_POLICY_TEMPERATURE_COMPONENT_AND_SEPARATE_DIAGNOSTIC_PASS',actual_source=SOURCE,optimization=opt,strict_original_current_rows=30,invalid_day_refusals=2,original_reader_reinitialization_exact=True,linked_original_SDK_objects=39,recompiled_byte_exact_original_temperature_modules=1,mixed_SDK_different_words_recorded_without_qualification=q['mixed_original_SDK_diagnostic']['different_words'],model_executions=0,compiler_executions=0)
