"""Read both actual full35 platforms without executing compiler or model periods."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM as SDK_STEM
from ria12_aquifer_composition_accepted_programs import AcceptedPrefix,STEM as ACCEPTED_STEM,EXPECTED_SHA as ACCEPTED_SHA
from ria12_aquifer_composition_preflight_science import preflight
from ria12_aquifer_composition_archive_science import context
from ria12_inactive_aquifer_preflight import archive_identity
R=Path(__file__).resolve().parents[2]
PARENT='306589fea3353cde0fe61d04d018d3bf93cef759'
WINDOWS='184bd0a5849286c90e274628cbb1af4429e0ae98'
UBUNTU='5384eafc1db12ed1794de495492b4169233131f2'
WIN_STEM='RIA_AQUIFER27_WINDOWS_FULL35_NATIVE_AND_SOURCE_RAW_V1'
WIN_SHA='21b87df031c631176ed1dc54a5fa6edab485c6b42a90ff3c1e0df6eb03ecad90'
PORTABLE={'O0':(15481113472,'e05624967f319fc15ca1325cef8008a01891ef922b2792186d70f16a5a96d128'),'O2':(15481013837,'81ffc3212a0614a5f6e389c0e8e33b7146038450d4bbff4d45e471a499df7837')}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


class WithInputs:
 def __init__(self,store,inputs):
  self.store,self.inputs=store,inputs
  self.names=set(store.names)|{'retained-inputs/'+name for name in inputs.names}
 def get(self,name):
  return self.inputs.get(name.removeprefix('retained-inputs/')) if name.startswith('retained-inputs/') else self.store.get(name)


def reuse(store,original,opt,observer=UBUNTU):
 raw=store.get('original-reuse/RESULT.json');q=json.loads(raw)
 assert q['status']=='EXACT_ACCEPTED_ORIGINAL_PLATFORM_SDK_AND_READER_RESTORED_NO_MODELS_OR_BUILD_REBINDING'
 assert q['actual_source']==observer and q['optimization']==opt
 # The accepted SDK owner remains M25; transporting its bytes does not make
 # it a new M26/M27 scientific source or rewrite its original BUILD records.
 assert q['actual_admitted_parent']=='b574e1b677ceead5a80ccafb0bf28c3d9b571a4c'
 assert q['actual_parent_admission_source']=='22dc808d77fda62f1377cc8626c50eabb4427571'
 assert q['old_SOURCE_BUILD_or_path_fields_rewritten'] is False and q['current_toolchain_exact'] is True
 assert q['model_executions']==q['compiler_executions']==0
 for name,item in q['restored'].items():
  value=original.get(name);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
  expected='/home/runner/work/_temp/'+('provider/'+name.removeprefix('original-provider/') if name.startswith('original-provider/') else 'proof/'+name)
  assert item['path']==expected
 oracle=json.loads(original.get('reader/RESULT.json'))
 assert oracle['executable']==q['original_reader_executable_path_preserved']=='/home/runner/work/_temp/proof/compiled-reader/original_reader.exe'
 assert SHA(original.get('reader/original_reader.exe'))==oracle['executable_sha256']==q['original_reader_executable_sha256']
 assert SHA(original.get('original-provider/PREPARED.json'))==q['original_provider_record_sha256'] and SHA(original.get('reader/RESULT.json'))==q['original_oracle_record_sha256']
 return dict(actual_result_sha256=SHA(raw),actual_original_reader_and_SDK_bytes_and_paths_preserved=True,original_admission_owner_not_rebound=True)


def audit(proof,platform):
 assert platform in ['Windows','Ubuntu'];producer=WINDOWS if platform=='Windows' else UBUNTU
 assert not git('diff','--name-only',producer,'HEAD','--','app','src','tools','reference')
 head=git('rev-parse','HEAD').decode().strip();reports=[];captures=[];pref_reports=[];restorations=[]
 with ExitStack() as stack:
  transport=Archive(proof,ACCEPTED_STEM,stack);assert transport.record['sha256']==ACCEPTED_SHA
  inputs=Archive(proof,'RIA_AQUIFER27_ORIGINAL_PARAMETER_INPUTS_RAW_V1',stack)
  assert inputs.record['sha256']=='4a9ec0d0701d2db6b62f859267f74c8e4dd89e6082e4482f11f8b3cd59527561'
  source=json.loads(inputs.get('SOURCE.json'));assert source['actual_source']=='bc9bbc5cb625f112dd1c912568b0156b6fd05e8e' and source['actual_admitted_parent']==PARENT and len(source['records'])==22
  if platform=='Windows':
   shared=Archive(proof,WIN_STEM,stack);assert shared.record['sha256']==WIN_SHA
   initial=Archive(proof,'RIA_AQUIFER27_INITIAL_PREFLIGHT_NATIVE_FAILURE_AND_CORRECTION_RAW_V1',stack)
   assert initial.record['sha256']=='2f1094dae1bec4e7cfea6f98c07a7f154f0668cc0b917b94a46e9a03a6d71e14'
   captured=source_capture(shared,stack,producer,'actual-source-custody');captured.update(controller(shared,stack,producer,'actual-controller-source'));captures.append(captured)
  else:dependencies=Archive(GitArchiveSource(R,PARENT),SDK_STEM,stack)
  for opt in ['O0','O2']:
   with ExitStack() as current:
    if platform=='Windows':
     store=shared;root='windows/'+opt+'/observations';compiled='windows/'+opt+'/compiled'
     assert store.get('passed-source-preflight/RESULT.json')==initial.get('observations/ria-aquifer-composition27-preflight-v7/RESULT.json')
     pref,emissions=preflight(initial,'observations/ria-aquifer-composition27-preflight-v7',initial,'actual-products/ria-aquifer27-source-preflight-v7',inputs,transport,platform,opt)
    else:
     store=Archive(proof,'RIA_AQUIFER27_FIRST_SUCCESS_UBUNTU_'+opt+'_ORIGINAL_V1',current)
     identifier,digest=PORTABLE[opt];assert store.record['sha256']==digest and store.record['official_artifact_id']==identifier
     assert store.record['actual_scientific_producer']==producer and store.record['original_run']==46633576281
     captured=source_capture(store,current,producer);captured.update(controller(store,current,producer,'controller-source'));captures.append(captured)
     workflow='.github/workflows/nomacro-ria-aquifer-composition27-ubuntu.yml';expected=git('show',producer+':'+workflow)
     assert store.get('actual-workflow.yml')==expected and store.get('actual-workflow-git-blob.txt').decode().strip()==git('rev-parse',producer+':'+workflow).decode().strip()
     assert store.get('inputs/SOURCE.json')==inputs.get('SOURCE.json')
     for name in inputs.names:assert store.get('inputs/'+name)==inputs.get(name)
     restorations.append(reuse(store,AcceptedPlatform(dependencies,opt),opt))
     pref,emissions=preflight(store,'source-preflight',store,'source-emissions',inputs,transport,platform,opt)
     root='runtime';compiled='compiled-runtime'
    pref_reports.append(pref)
    assert not git('diff','--name-only',pref['actual_source'],producer,'--','app','src','tools','reference')
    batch_raw=store.get(root+'/BATCH.json');batch=json.loads(batch_raw)
    assert batch['status']=='TWENTY_TWO_FRESH_FULL35_RIA_AQUIFER_CURRENT_NATIVE_COLD_AND_INDEPENDENT_COMPOUND_BUDGET_PASS'
    assert batch['actual_source']==producer and batch['platform']==platform and batch['optimization']==opt
    assert batch['actual_input_SOURCE_sha256']==SHA(inputs.get('SOURCE.json'))
    assert len(batch['contexts'])==22 and [v['case'] for v in batch['contexts']]==[v['case'] for v in source['records']]
    joined=WithInputs(store,inputs);selected=[]
    for index,(item,record) in enumerate(zip(source['records'],batch['contexts']),1):
     slot='c'+str(index).zfill(2);assert record['actual_output_slot']==slot and record['actual_binary_producer']==producer
     profile=root+'/profiles/'+slot;build=compiled+'/'+slot+'/bundle';controls=root+'/native/'+slot
     name,digest=archive_identity(item['actual_original_input_archive'],'Windows','O0');original=AcceptedPrefix(transport,name);assert original.record['sha256']==digest
     report=context(joined,profile,build,'retained-inputs/'+item['case'],controls,item,original)
     assert report['actual_binary_producer']==producer and report['actual_profile_sha256']==record['actual_profile_sha256'] and report['actual_BUILD_sha256']==record['actual_BUILD_sha256']
     meta=json.loads(store.get(build+'/BUILD.json'));emitted=emissions[item['case']]
     assert meta['identity']['donor_generated']==emitted['generated']
     for field,before in [('donor_flags','donor_flags'),('donor_objects','unchanged_donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert meta['identity'][field]==emitted[before]
     assert report['compiled_native']['actual_compiled_native_refusals']==record['actual_native_refusals']
     assert report['independent_compound_mass']['actual_nonzero_exchange_days']==record['independent_budget']['actual_days_with_nonzero_aquifer_soil_exchange']
     selected.append(report);reports.append(report)
    assert batch['actual_primary_days']==770 and batch['actual_exact_cold_windows']==66
    assert batch['actual_native_own_positives']==sum(v['compiled_native']['actual_native_own_positives'] for v in selected)==44
    assert batch['actual_native_refusals']==sum(v['compiled_native']['actual_compiled_native_refusals'] for v in selected)
    assert batch['actual_days_with_nonzero_soil_aquifer_exchange']==sum(v['independent_compound_mass']['actual_nonzero_exchange_days'] for v in selected)
 assert len(reports)==44
 return dict(status='INDEPENDENT_ACTUAL_PLATFORM44_ORIGINAL_FULL35_COMPOSED_RIA_AQUIFER_SOURCE_SDK_INPUT_BUDGET_COLD_NATIVE_PASS',platform=platform,actual_scientific_producer=producer,contexts=reports,source_captures=captures,source_preflights=pref_reports,original_SDK_and_reader_restorations=restorations,actually_new_full35_contexts=44,primary_days=1540,exact_cold_windows=132,native_own_positives=88,compiled_native_refusals=sum(v['compiled_native']['actual_compiled_native_refusals'] for v in reports),nonzero_exchange_days=sum(v['independent_compound_mass']['actual_nonzero_exchange_days'] for v in reports),compiler_executions=0,model_executions=0)
