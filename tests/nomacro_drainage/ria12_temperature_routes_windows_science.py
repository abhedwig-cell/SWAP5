"""Independent original-input, whole-ledger and native science for both Windows builds."""
from contextlib import ExitStack
import hashlib,json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_hydraulic_state_portable_source import sdk as verify_sdk
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from ria12_active_inputs import BASE,NOHEAT_SHA,THERMAL_SHA
from ria12_temperature_routes_context_science import observe
from ria12_temperature_routes_component_science import observe as component
from ria12_active_mean_limits_accepted_sources import AcceptedMembers,STEM as SUBSET_STEM,EXPECTED_SHA as SUBSET_SHA
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
PRODUCER='1b1bbfdfb457fccaad77e14fef4ebd9797d88c16'
PARENT='0805908fc55c5c74951053a4803a6e6134311523'
CAPSULE='HYDRAULIC25_SOURCE_CONTROLLER_AND_COMPONENT_RAW_V2'
CAPSULE_SHA='a6e4c8d3591de600680d64bffcb76a66ec26a08a2f0433c975190016092c0229'
EXPECTED={'O0':'8c3be070c7d7e401a12e87de33baef6eca82f6c90fa395c460abdea11dcfb49a','O2':'1861a9e0e2532ecf6ac755a437856368c82623e2dbdd6fc0e1da767ecc1f91b7'}
BATCH_STATUS='FORTY_ACTUAL_ORIGINAL_TEMPERATURE_COMPOSITIONS_FULL35_NATIVE_COLD_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED'


def originals(stack):
 result={name:Archive(GitArchiveSource(R,BASE),stem,stack) for name,stem in [('constant','RIA12_CORRECTED_KSAT_INPUTS_V1'),('analytical','IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1')]}
 assert result['constant'].record['sha256']==NOHEAT_SHA and result['analytical'].record['sha256']==THERMAL_SHA
 return result


def batch(store,opt,path,producer):
 q=json.loads(store.get(path));assert q['status']==BATCH_STATUS and q['actual_source']==producer and q['optimization']==opt
 assert q['primary_days']==1400 and q['exact_cold_windows']==120 and q['native_own_positives']==40 and q['compiled_native_refusals']==1152 and q['public_transactions']==40
 items=json.loads(store.get('inputs/SOURCE.json'))['records'];assert len(items)==40 and len({v['case'] for v in items})==40
 assert sum(v['family']=='constant' for v in items)==16 and sum(v['family']=='analytical' for v in items)==24
 assert len(q['contexts'])==40 and {v['case'] for v in q['contexts']}=={v['case'] for v in items}
 assert all(v['actual_binary_producer']==v['actual_trajectory_observer']==producer for v in q['contexts'])
 return {v['case']:v for v in items}


def finish(reports,pairs,captures,components,optimizations):
 assert len(reports)==40*len(optimizations) and len(pairs)==40
 refusals=sum(v['science']['native']['compiled_native_refusals'] for v in reports);assert refusals==1152*len(optimizations)
 return dict(status='ACTUAL_ORIGINAL_TEMPERATURE_COMPOSITIONS_ARCHIVE_SCIENCE_PASS_NOT_CANONICAL_ADMITTED',contexts=reports,actual_source_and_controller_capture=captures,actual_same_policy_temperature_components=components,optimizations=list(optimizations),physically_executed_contexts=len(reports),actually_new_contexts=len(reports),primary_days=35*len(reports),exact_cold_windows=3*len(reports),native_own_positives=len(reports),compiled_native_refusals=refusals,public_transactions=len(reports),original_O0_O2_whole_ledger_and_eleven_native_pairs_exact=len(optimizations)==2,all_O0_SDK_claimed=False,old_source_BUILD_or_input_fields_rebound=False,compiler_executions=0,model_executions=0,canonical_admission=False)


def audit(proof,optimizations=('O0','O2')):
 assert optimizations in [('O0',),('O2',),('O0','O2')]
 assert not git('diff','--name-only',PRODUCER,'HEAD','--','app','src','tools','reference')
 reports=[];pairs={};components=[]
 with ExitStack() as stack:
  captures=Archive(proof,CAPSULE,stack);assert captures.record['sha256']==CAPSULE_SHA
  captured=source_capture(captures,stack,PRODUCER,'actual-source-custody');captured.update(controller(captures,stack,PRODUCER,'actual-controller-source'))
  inputs=originals(stack)
  sdk=Archive(GitArchiveSource(R,PARENT),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
  assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e'
  subset=Archive(proof,SUBSET_STEM,stack);assert subset.record['sha256']==SUBSET_SHA
  reader=AcceptedMembers(subset,'RIA12_ACTIVE_CONSTITUTIVE23_NOHEAT_WINDOWS_RAW_V1')
  for opt in optimizations:
   components.append(component(captures,'current-component/'+opt,opt,lambda name:sdk.get('original-provider-build/'+name),sdk.get('original-PREPARED.json'),'compiled-current-component/'+opt))
   with ExitStack() as current:
    store=Archive(proof,'HYDRAULIC25_WINDOWS_'+opt+'_FULL40_RAW_V1',current);assert store.record['sha256']==EXPECTED[opt]
    items=batch(store,opt,'observations/ORIGINAL_COMPLETE_'+opt+'_BATCH.json',PRODUCER)
    locations=json.loads(store.get('observations/EXACT_ORIGINAL_PATH_TO_ARCHIVE_LOCATIONS_V1.json'))['locations']
    assert len(locations)==40 and {v['case'] for v in locations}==set(items)
    oracle=json.loads(reader.get('original-reader/'+opt+'/RESULT.json'));assert SHA(reader.get('original-reader/'+opt+'/original_reader.exe'))==oracle['executable_sha256']
    for location in locations:
     case=location['case'];item=items[case];assert location['optimization']==opt
     observed,pair=observe(store,location,item,inputs[item['family']],sdk.get('original-provider-build/swap-selected/functions.f90'))
     science=observed['science'];assert science['actual_binary_producer']==science['actual_trajectory_observer']==PRODUCER and science['optimization']==opt
     assert science['actual_raw_profile_sha256']==location['actual_original_profile_sha256']
     build=json.loads(store.get(location['archive_build']+'/BUILD.json'));observed['original_mixed_SDK_binding']=verify_sdk(sdk,build['identity'])
     native=json.loads(store.get(location['archive_native']+'/RESULT.json'));assert native['original_reader_executable_sha256']==oracle['executable_sha256']
     if case in pairs:assert pairs[case]==pair,'Actual Windows O0/O2 physical bytes differ: '+case
     else:pairs[case]=pair
     reports.append(dict(case=case,family=item['family'],optimization=opt,science=observed))
     print('WINDOWS_TEMPERATURE_ARCHIVE_CONTEXT_PASS',opt,case,flush=True)
 return finish(reports,pairs,captured,components,optimizations)
