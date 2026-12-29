"""Read exact official Ubuntu artifacts at their genuine original source and SDK identities."""
from contextlib import ExitStack
import hashlib,json
from ria12_active_source_inverse import R,git
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_active_context_archive_science import context
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from ria12_active_inputs import BASE,NOHEAT_SHA,THERMAL_SHA
SHA=lambda b:hashlib.sha256(b).hexdigest()
PRODUCER='b5c49d1888e8f79fca53e1a80d7657cee3d11549'
ARTIFACTS={'O0':(15432083024,'22f5ebcebfa36b9871ba9514e407ecb9b608b513033926cfb171282d84307360'),'O2':(15431848991,'18cd7464f5c05e99bbdc5b120cece1440b32089cad103bfb18ae9c2c78fb68cd')}


def audit(proof):
    reports=[];captures=[];pairs={}
    with ExitStack() as stack:
        originals={name:Archive(GitArchiveSource(R,BASE),stem,stack) for name,stem in [('noheat','RIA12_CORRECTED_KSAT_INPUTS_V1'),('thermal','IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1')]}
        assert originals['noheat'].record['sha256']==NOHEAT_SHA and originals['thermal'].record['sha256']==THERMAL_SHA
        for opt in ['O0','O2']:
            store=Archive(proof,'RIA12_ACTIVE_CONSTITUTIVE23_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
            assert store.record['actual_scientific_producer']==PRODUCER and store.record['original_run']==46529089325
            assert (store.record['official_artifact_id'],store.record['sha256'])==ARTIFACTS[opt] and store.record['official_digest']=='sha256:'+store.record['sha256']
            captured=source_capture(store,stack,PRODUCER);captured.update(controller(store,stack,PRODUCER,'controller-source'));captures.append(captured)
            workflow='.github/workflows/nomacro-ria12-active-constitutive23-ubuntu.yml';expected=git('show',PRODUCER+':'+workflow)
            assert store.get('actual-workflow.yml')==expected and store.get('actual-workflow-git-blob.txt').decode().strip()==hashlib.sha1(b'blob '+str(len(expected)).encode()+b'\0'+expected).hexdigest()
            prepared=json.loads(store.get('original-provider/PREPARED.json'))
            assert prepared['status']=='SOURCE_PROVIDER_READY_NO_MODEL_EXECUTED' and prepared['original_model_executions']==prepared['active_macro_executions']==0
            assert prepared['source_archives']['SWAP.ZIP']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
            for name,digest in prepared['provider_files'].items():assert SHA(store.get('original-provider/'+name))==digest
            assert store.get('actual-compiler.txt') and store.get('actual-compiler-sha256.txt')
            original_reader=json.loads(store.get('reader/RESULT.json'))
            assert original_reader['actual_source']==PRODUCER and original_reader['optimization']==opt
            assert SHA(store.get('reader/original_reader.exe'))==original_reader['executable_sha256']
            assert SHA(store.get('reader/ria12_active_input_reference.f90'))==original_reader['actual_driver_raw_sha256']
            assert not git('diff','--name-only',PRODUCER,'HEAD','--','tests/nomacro_drainage/ria12_active_input_reference.f90')
            component=json.loads(store.get('component/RESULT.json'))
            assert component['actual_observer']==PRODUCER and component['optimization']==opt
            assert component['status']=='ACTUAL_COMMITTED_SIGNED_PRESSURE_RIA_COMPONENT_AND_NATIVE_PROVIDER_COMPILATION_PASS_NOT_RUNTIME_ADMITTED'
            assert component['whole_original_module_inverse'] and component['unchanged_original_physical_branch_rows']==6960 and component['declared_positive_pressure_reference_correction_rows']==48
            assert component['original_RIA_sha256']=='a8695bbcb45ae4967686ae4dfbb7e365e91658a190165e86487ee9e5f1ffa9b3'
            manifest=json.loads(store.get('inputs/SOURCE.json'));assert len(manifest['records'])==60 and manifest['actual_observer']==PRODUCER
            batch=json.loads(store.get('runtime/BATCH.json'))
            assert batch['status']=='SIXTY_ACTUAL_ACTIVE_RIA_FULL35_NATIVE_COLD_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED' and batch['actual_source']==PRODUCER
            assert len(batch['contexts'])==60 and {v['case'] for v in batch['contexts']}=={v['case'] for v in manifest['records']}
            for item in manifest['records']:
                case=item['case'];profile='runtime/current/'+case;compiled='compiled-runtime/'+case+'/bundle'
                observed,pair=context(store,profile,compiled,'inputs/'+case,'runtime/native-'+case,'runtime/transactions-'+case,item,originals[item['family']])
                assert observed['science']['actual_binary_producer']==observed['science']['actual_trajectory_observer']==PRODUCER and observed['science']['optimization']==opt
                native=json.loads(store.get('runtime/native-'+case+'/RESULT.json'));assert native['original_reader_executable_sha256']==original_reader['executable_sha256']
                build=json.loads(store.get(compiled+'/BUILD.json'));identity=build['identity']
                for field,path in [('donor_objects','swap-obj'),('donor_modules','swap-obj'),('ttutil_modules','ttutil-obj')]:
                    assert identity[field]
                    for name,digest in identity[field].items():assert SHA(store.get('original-provider/build/'+path+'/'+name))==digest
                assert SHA(store.get('original-provider/build/ttutil-obj/libttutil.a'))==identity['ttutil_library']
                if case in pairs:assert pairs[case]==pair,'Actual original Ubuntu O0/O2 bytes differ: '+case
                else:pairs[case]=pair
                reports.append(dict(family=item['family'],case=case,optimization=opt,science=observed));print('UBUNTU_ACTIVE_RIA_ARCHIVE_CONTEXT_PASS',opt,case,flush=True)
    assert len(reports)==120 and len(pairs)==60
    assert not git('diff','--name-only',PRODUCER,'HEAD','--','app','src','tools','reference')
    return dict(status='GENUINE_ORIGINAL_UBUNTU_ACTIVE_RIA_ARCHIVE_SCIENCE_PASS_NOT_CURRENT_CANONICAL_ADMITTED',contexts=reports,actual_source_captures=captures,primary_days=4200,exact_cold_windows=360,native_own_positives=120,compiled_native_refusals=sum(v['science']['native']['compiled_native_refusals'] for v in reports),public_transactions=120,original_O0_O2_ledger_and_eleven_native_pairs_exact=True,old_source_BUILD_or_input_fields_rebound=False,compiler_executions=0,model_executions=0,canonical_admission=False)
