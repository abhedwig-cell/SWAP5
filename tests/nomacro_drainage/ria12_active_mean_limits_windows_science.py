"""Read actual Windows54 cohorts; separate changed requalifications from new scope."""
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
from ria12_active_mean_limits_context_science import observe
from ria12_active_mean_limits_accepted_sources import AcceptedMembers,STEM as SUBSET_STEM,EXPECTED_SHA as SUBSET_SHA
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
PRODUCER='b211e133cc657d53b13c1a2a26f25050bd425afa'
FEEDBACK='71da1d18c1c05c2e2ae06d8087a18892124b9946'
PARENT='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'
EXPECTED={'O0':'7b37689229c5ca9e0d209da1c12311e1c2f33e49c4417d8d4e357bdb23cdeae7','O2':'5be4a87f97df30ca97ef732d638787546856075f67ee55fb90839b3177323837'}


def audit(proof,optimizations=('O0','O2')):
    assert optimizations in [('O0',),('O2',),('O0','O2')]
    reports=[];pairs={}
    assert not git('diff','--name-only',PRODUCER,'HEAD','--','app','src','tools','reference')
    with ExitStack() as stack:
        captures=Archive(proof,'HYDRAULIC24_SOURCE_AND_READER_DRAFT_CUSTODY_RAW_V1',stack)
        assert captures.record['sha256']=='494e1a7f2a991518f7dfe56cffacefcfceb4f0a822e89c8dd14d2f51e581a13f'
        captured=source_capture(captures,stack,PRODUCER,'actual-source-custody')
        captured.update(controller(captures,stack,PRODUCER,'actual-controller-source'))
        assert not git('diff','--name-only',FEEDBACK,PRODUCER,'--','app','src','tools','reference','tests')
        originals={name:Archive(GitArchiveSource(R,BASE),stem,stack) for name,stem in [('noheat','RIA12_CORRECTED_KSAT_INPUTS_V1'),('thermal','IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1')]}
        assert originals['noheat'].record['sha256']==NOHEAT_SHA and originals['thermal'].record['sha256']==THERMAL_SHA
        sdk=Archive(GitArchiveSource(R,PARENT),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
        assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e'
        original_functions=sdk.get('original-provider-build/swap-selected/functions.f90')
        subset=Archive(proof,SUBSET_STEM,stack);assert subset.record['sha256']==SUBSET_SHA
        original_reader=AcceptedMembers(subset,'RIA12_ACTIVE_CONSTITUTIVE23_NOHEAT_WINDOWS_RAW_V1')
        assert original_reader.original_record['sha256']=='feca5adaa754159be25f7647686788e8f7a0bb8647705fe248c0589f7fefd66e'
        for opt in optimizations:
            with ExitStack() as current_stack:
                store=Archive(proof,'HYDRAULIC24_WINDOWS_'+opt+'_FULL54_RAW_V1',current_stack)
                assert store.record['sha256']==EXPECTED[opt] and store.record['contexts']==54
                manifest=json.loads(store.get('inputs/SOURCE.json'));assert manifest['actual_observer']==FEEDBACK
                items={v['case']:v for v in manifest['records']};assert len(items)==54
                assert sum(v['role']=='existing-mean6-requalification' for v in items.values())==30
                assert sum(v['role']=='new-representative-mean-composition' for v in items.values())==24
                batch=json.loads(store.get('observations/ORIGINAL_COMPLETE_'+opt+'_BATCH.json'))
                assert batch['status']=='FIFTY_FOUR_ACTUAL_ACTIVE_RIA_MEAN_LIMITS_FULL35_NATIVE_COLD_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED'
                assert batch['actual_source']==PRODUCER and batch['optimization']==opt
                assert len(batch['contexts'])==54 and {v['case'] for v in batch['contexts']}==set(items)
                locations=json.loads(store.get('observations/EXACT_ORIGINAL_PATH_TO_ARCHIVE_LOCATIONS_V1.json'))['locations']
                assert len(locations)==54 and {v['case'] for v in locations}==set(items)
                oracle=json.loads(original_reader.get('original-reader/'+opt+'/RESULT.json'))
                executable=original_reader.get('original-reader/'+opt+'/original_reader.exe')
                assert SHA(executable)==oracle['executable_sha256']
                for location in locations:
                    case=location['case'];item=items[case];assert location['optimization']==opt
                    observed,pair=observe(store,location,item,originals[item['family']],original_functions)
                    science=observed['science'];producer=science['actual_binary_producer']
                    assert producer==science['actual_trajectory_observer']==location['actual_binary_producer']==location['actual_trajectory_observer']
                    assert producer in [PRODUCER,FEEDBACK] and science['optimization']==opt
                    if producer==FEEDBACK:
                        assert case in ['noheat-cde-d1-b5-mean6-i1-h0-v1','thermal-cde-snow1-mean6-i1-h1-v1']
                    assert not git('diff','--name-only',producer,PRODUCER,'--','app','src','tools','reference')
                    assert science['actual_raw_profile_sha256']==location['actual_original_profile_sha256']
                    build=json.loads(store.get(location['archive_build']+'/BUILD.json'))
                    observed['original_mixed_SDK_binding']=verify_sdk(sdk,build['identity'])
                    native=json.loads(store.get(location['archive_native']+'/RESULT.json'))
                    assert native['original_reader_executable_sha256']==oracle['executable_sha256']
                    if case in pairs:assert pairs[case]==pair,'Actual new Windows O0/O2 physical bytes differ: '+case
                    else:pairs[case]=pair
                    reports.append(dict(case=case,family=item['family'],optimization=opt,role=item['role'],science=observed))
                    print('WINDOWS_ACTIVE_RIA_MEAN_LIMIT_ARCHIVE_CONTEXT_PASS',opt,case,flush=True)
    assert len(reports)==54*len(optimizations) and len(pairs)==54
    new=[v for v in reports if v['role']=='new-representative-mean-composition']
    previous=[v for v in reports if v['role']=='existing-mean6-requalification']
    assert len(new)==24*len(optimizations) and len(previous)==30*len(optimizations)
    return dict(status='GENUINE_WINDOWS_CURRENT_MEAN_LIMIT_ARCHIVE_SCIENCE_PASS_NOT_CANONICAL_ADMITTED',contexts=reports,actual_source_and_controller_capture=captured,first_feedback_and_current_complete_production_and_test_sources_unchanged=True,optimizations=list(optimizations),physically_executed_contexts=len(reports),affected_existing_requalified_contexts=len(previous),actually_new_contexts=len(new),primary_days=35*len(reports),exact_cold_windows=3*len(reports),native_own_positives=len(reports),compiled_native_refusals=sum(v['science']['native']['compiled_native_refusals'] for v in reports),public_transactions=len(reports),new_scope_primary_days=35*len(new),new_scope_exact_cold_windows=3*len(new),new_scope_native_own_positives=len(new),new_scope_compiled_native_refusals=sum(v['science']['native']['compiled_native_refusals'] for v in new),new_scope_public_transactions=len(new),original_O0_O2_ledger_and_eleven_native_pairs_exact=len(optimizations)==2,all_O0_SDK_claimed=False,old_source_BUILD_or_input_fields_rebound=False,compiler_executions=0,model_executions=0,canonical_admission=False)
