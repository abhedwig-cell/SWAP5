"""Read both genuine Windows active RIA families with explicit immutable archive addresses."""
from contextlib import ExitStack
import hashlib,json
from ria12_active_source_inverse import R,git
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_active_context_archive_science import context
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from implicit_hydraulic_state_portable_source import sdk as verify_sdk
from ria12_active_inputs import BASE,NOHEAT_SHA,THERMAL_SHA
SHA=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='4303d13090feb765135454f79fac659424b5a380'
FIRST='aee587dc0c7422af0658b02c532a3caef9f5e5ec'
THERMAL_EXPECTED_SHA={'O0':'24b94d87386802ab4e42d0db3ec3255ff6c1df5b83605d1e0bcc13bae3dbb6f7','O2':'38dfb675dd20f1e2f1ec25f5c194933eaf0462f3b7da76d5badf1e629582bd26'}


def audit(proof,families=('noheat','thermal')):
    assert families in [('noheat',),('thermal',),('noheat','thermal')]
    reports=[];captures=[];pairs={}
    with ExitStack() as stack:
        originals={name:Archive(GitArchiveSource(R,BASE),stem,stack) for name,stem in [('noheat','RIA12_CORRECTED_KSAT_INPUTS_V1'),('thermal','IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1')]}
        assert originals['noheat'].record['sha256']==NOHEAT_SHA and originals['thermal'].record['sha256']==THERMAL_SHA
        sdk=Archive(GitArchiveSource(R,BASE),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
        assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e' and sdk.record['all_O0_provider_claimed'] is False
        sources=Archive(proof,'RIA12_ACTIVE_CONSTITUTIVE23_SIGNED_SOURCE_COMPONENT_RAW_V3',stack)
        capture=source_capture(sources,stack,SOURCE,'actual-source-custody')
        capture.update(controller(sources,stack,SOURCE,'observations-and-controllers/ria12-active-signed-Windows-controller-source-v3'));captures.append(capture)
        noheat=Archive(proof,'RIA12_ACTIVE_CONSTITUTIVE23_NOHEAT_WINDOWS_RAW_V1',stack)
        assert noheat.record['sha256']=='feca5adaa754159be25f7647686788e8f7a0bb8647705fe248c0589f7fefd66e'
        packs=[('noheat',noheat,None)] if 'noheat' in families else []
        if 'thermal' in families:
            for opt in ['O0','O2']:
                store=Archive(proof,'RIA12_ACTIVE_CONSTITUTIVE23_THERMAL_WINDOWS_'+opt+'_RAW_V1',stack)
                assert len(THERMAL_EXPECTED_SHA[opt])==64 and store.record['sha256']==THERMAL_EXPECTED_SHA[opt] and store.record['optimization']==opt
                packs.append(('thermal',store,opt))
        for family,store,pack_opt in packs:
            manifest=json.loads(store.get('inputs/SOURCE.json'));assert manifest['actual_observer']=='38b9cf1306d487d40988ef18e12e3d1143e95301'
            items={v['case']:v for v in manifest['records'] if v['family']==family};assert len(items)==(12 if family=='noheat' else 48)
            locations=json.loads(store.get('observations/EXACT_ORIGINAL_PATH_TO_ARCHIVE_LOCATIONS_V1.json'))['locations']
            pack_opts=['O0','O2'] if pack_opt is None else [pack_opt]
            assert len(locations)==len(pack_opts)*len(items) and {(v['optimization'],v['case']) for v in locations}=={(o,c) for o in pack_opts for c in items}
            for item in locations:
                opt=item['optimization'];case=item['case'];plan=items[case]
                observed,pair=context(store,item['archive_profile'],item['archive_build'],item['archive_inputs'],item['archive_native'],item['archive_transactions'],plan,originals[family])
                expected=FIRST if family=='noheat' and case=='noheat-water-d0-b5-mean2-i0-h0-v1' else SOURCE
                assert observed['science']['actual_binary_producer']==observed['science']['actual_trajectory_observer']==expected and observed['science']['optimization']==opt
                assert observed['science']['actual_raw_profile_sha256']==item['actual_original_profile_sha256']
                build=json.loads(store.get(item['archive_build']+'/BUILD.json'));observed['original_mixed_SDK_binding']=verify_sdk(sdk,build['identity'])
                oracle=json.loads(noheat.get('original-reader/'+opt+'/RESULT.json'))
                native_record=json.loads(store.get(item['archive_native']+'/RESULT.json'))
                assert SHA(noheat.get('original-reader/'+opt+'/original_reader.exe'))==oracle['executable_sha256']==native_record['original_reader_executable_sha256']
                driver=noheat.get('original-reader/'+opt+'/ria12_active_input_reference.f90')
                assert SHA(driver)==oracle['actual_driver_raw_sha256']
                assert not git('diff','--name-only',oracle['actual_source'],'HEAD','--','tests/nomacro_drainage/ria12_active_input_reference.f90')
                key=(family,case)
                if key in pairs:assert pairs[key]==pair,'Actual original Windows O0/O2 bytes differ: '+case
                else:pairs[key]=pair
                reports.append(dict(family=family,case=case,optimization=opt,science=observed));print('WINDOWS_ACTIVE_RIA_ARCHIVE_CONTEXT_PASS',opt,case,flush=True)
    contexts=sum(24 if f=='noheat' else 96 for f in families)
    assert len(reports)==contexts and len(pairs)==contexts//2
    return dict(status='GENUINE_WINDOWS_ACTIVE_RIA_ARCHIVE_SCIENCE_PASS_NOT_CURRENT_CANONICAL_ADMITTED',families=list(families),contexts=reports,actual_source_capture=captures,primary_days=35*contexts,exact_cold_windows=3*contexts,native_own_positives=contexts,compiled_native_refusals=sum(v['science']['native']['compiled_native_refusals'] for v in reports),public_transactions=contexts,original_O0_O2_ledger_and_eleven_native_pairs_exact=True,all_O0_SDK_claimed=False,old_source_BUILD_or_input_fields_rebound=False,compiler_executions=0,model_executions=0,canonical_admission=False)
