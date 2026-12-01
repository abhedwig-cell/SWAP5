"""Read exact new Ubuntu artifacts and the actual unchanged original SDK/oracle."""
from contextlib import ExitStack
import hashlib,json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from ria12_active_inputs import BASE,NOHEAT_SHA,THERMAL_SHA
from ria12_active_mean_limits_context_science import observe
from ria12_active_mean_limits_component_science import observe as component_science
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
PRODUCER='b211e133cc657d53b13c1a2a26f25050bd425afa'
ORIGINAL='b5c49d1888e8f79fca53e1a80d7657cee3d11549'
PARENT='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'
EXPECTED={'O0':(15447179098,'8d9cf5a658ffe87db3e61e60e3c74e902393f5dd45d9d80bb9b9adfb9e975002'),'O2':(15446844374,'7fbe64c5b879db755ca3fa58a4f297a8f211eb0edeab8ab4decb099f6b293d27')}
ORIGINAL_SHA={'O0':'22f5ebcebfa36b9871ba9514e407ecb9b608b513033926cfb171282d84307360','O2':'18cd7464f5c05e99bbdc5b120cece1440b32089cad103bfb18ae9c2c78fb68cd'}


def reuse(store,original,opt):
    raw=store.get('original-reuse/RESULT.json');q=json.loads(raw)
    assert q['status']=='ACCEPTED_ORIGINAL_UBUNTU_PROVIDER_AND_ORACLE_REUSED_WITH_EXACT_BYTES_NO_REBINDING'
    assert q['actual_source']==PRODUCER and q['original_component_and_reader_source']==ORIGINAL
    assert q['actual_admitted_parent']==PARENT and q['actual_admission_source']=='5a139aea8d4ec3ead69edf22b14dd936aa47fcff'
    assert q['optimization']==opt and q['original_archive_sha256']==ORIGINAL_SHA[opt]
    assert q['original_BUILD_or_metadata_rewritten'] is False and q['current_toolchain_exact'] is True
    assert q['compiler_executions']==q['model_executions']==q['unchanged_original_component_models_replayed']==0
    assert q['unchanged_original_mean2_contexts_not_replayed']==30
    for name,item in q['restored'].items():
        value=original.get(name);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
        if name.startswith('original-provider/'):expected='/home/runner/work/_temp/provider/'+name.removeprefix('original-provider/')
        else:expected='/home/runner/work/_temp/proof/'+name
        assert item['path']==expected
    prepared_raw=original.get('original-provider/PREPARED.json');oracle_raw=original.get('reader/RESULT.json')
    assert SHA(prepared_raw)==q['original_provider_record_sha256'] and SHA(oracle_raw)==q['original_oracle_record_sha256']
    oracle=json.loads(oracle_raw);assert oracle['actual_source']==ORIGINAL and oracle['optimization']==opt
    assert oracle['executable']==q['original_executable_path_preserved']=='/home/runner/work/_temp/proof/compiled-reader/original_reader.exe'
    assert SHA(original.get('reader/original_reader.exe'))==oracle['executable_sha256']==q['original_executable_sha256']
    inputs=json.loads(original.get('inputs/SOURCE.json'));items={v['case']:v for v in inputs['records'] if v['mean']==2}
    source_contexts=q['actual_mean2_source_preservation'];assert len(source_contexts)==len(items)==30
    assert {v['case'] for v in source_contexts}==set(items)
    for record in source_contexts:
        emission=record['actual_emission'];case=record['case']
        assert emission['actual_head']==PRODUCER and emission['compiler_executions']==emission['model_executions']==0
        assert 'functions.f90' not in emission['generated']
        for name,digest in emission['generated'].items():
            value=store.get('original-reuse/mean2-source-preservation/'+case+'/'+name)
            assert SHA(value)==digest and value==original.get('compiled-runtime/'+case+'/bundle/'+name)
    return dict(status='EXACT_ORIGINAL_PROVIDER_ORACLE_AND_THIRTY_CURRENT_MEAN2_SOURCE_CONTEXTS_PASS',actual_original_record_sha256=SHA(raw),actual_current_source=PRODUCER,original_provider_and_oracle_source=ORIGINAL,unchanged_mean2_emitted_source_contexts=30,old_source_or_BUILD_or_path_rebound=False,compiler_executions=0,model_executions=0)


def audit(proof,optimizations=('O0','O2')):
    assert optimizations in [('O0',),('O2',),('O0','O2')]
    reports=[];captures=[];components=[];reuse_reports=[];pairs={}
    assert not git('diff','--name-only',PRODUCER,'HEAD','--','app','src','tools','reference')
    with ExitStack() as stack:
        originals={name:Archive(GitArchiveSource(R,BASE),stem,stack) for name,stem in [('noheat','RIA12_CORRECTED_KSAT_INPUTS_V1'),('thermal','IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1')]}
        assert originals['noheat'].record['sha256']==NOHEAT_SHA and originals['thermal'].record['sha256']==THERMAL_SHA
        for opt in optimizations:
            with ExitStack() as current_stack:
                store=Archive(proof,'HYDRAULIC24_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1',current_stack)
                assert store.record['actual_scientific_producer']==PRODUCER and store.record['original_run']==46561482184
                assert (store.record['official_artifact_id'],store.record['sha256'])==EXPECTED[opt]
                assert store.record['official_digest']=='sha256:'+store.record['sha256']
                captured=source_capture(store,current_stack,PRODUCER);captured.update(controller(store,current_stack,PRODUCER,'controller-source'));captures.append(captured)
                workflow='.github/workflows/nomacro-hydraulic-remainder24-ubuntu.yml';expected=git('show',PRODUCER+':'+workflow)
                assert store.get('actual-workflow.yml')==expected
                assert store.get('actual-workflow-git-blob.txt').decode().strip()==hashlib.sha1(b'blob '+str(len(expected)).encode()+b'\0'+expected).hexdigest()
                original=Archive(GitArchiveSource(R,PARENT),'RIA12_ACTIVE_CONSTITUTIVE23_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1',current_stack)
                assert original.record['sha256']==ORIGINAL_SHA[opt] and original.record['actual_scientific_producer']==ORIGINAL
                reuse_reports.append(reuse(store,original,opt))
                components.append(component_science(store,'component',opt,lambda name:original.get('original-provider/build/'+name),original.get('original-provider/PREPARED.json')))
                prepared=json.loads(original.get('original-provider/PREPARED.json'))
                component=json.loads(store.get('component/RESULT.json'));assert component['actual_source']==PRODUCER
                assert component['actual_toolchain']==prepared['toolchain']
                original_functions=original.get('original-provider/build/swap-selected/functions.f90')
                oracle=json.loads(original.get('reader/RESULT.json'))
                manifest=json.loads(store.get('inputs/SOURCE.json'));assert len(manifest['records'])==54 and manifest['actual_observer']==PRODUCER
                batch=json.loads(store.get('runtime/BATCH.json'))
                assert batch['status']=='FIFTY_FOUR_ACTUAL_ACTIVE_RIA_MEAN_LIMITS_FULL35_NATIVE_COLD_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED'
                assert batch['actual_source']==PRODUCER and len(batch['contexts'])==54
                assert {v['case'] for v in batch['contexts']}=={v['case'] for v in manifest['records']}
                assert sum(v['role']=='existing-mean6-requalification' for v in manifest['records'])==30
                assert sum(v['role']=='new-representative-mean-composition' for v in manifest['records'])==24
                for item in manifest['records']:
                    case=item['case'];location=dict(archive_profile='runtime/current/'+case,archive_build='compiled-runtime/'+case+'/bundle',archive_inputs='inputs/'+case,archive_native='runtime/native-'+case,archive_transactions='runtime/transactions-'+case)
                    observed,pair=observe(store,location,item,originals[item['family']],original_functions)
                    science=observed['science'];assert science['actual_binary_producer']==science['actual_trajectory_observer']==PRODUCER and science['optimization']==opt
                    native=json.loads(store.get(location['archive_native']+'/RESULT.json'));assert native['original_reader_executable_sha256']==oracle['executable_sha256']
                    build=json.loads(store.get(location['archive_build']+'/BUILD.json'));identity=build['identity']
                    for field,path in [('donor_objects','swap-obj'),('donor_modules','swap-obj'),('ttutil_modules','ttutil-obj')]:
                        assert identity[field]
                        for name,digest in identity[field].items():assert SHA(original.get('original-provider/build/'+path+'/'+name))==digest
                    assert SHA(original.get('original-provider/build/ttutil-obj/libttutil.a'))==identity['ttutil_library']
                    if case in pairs:assert pairs[case]==pair,'Actual new Ubuntu O0/O2 physical bytes differ: '+case
                    else:pairs[case]=pair
                    reports.append(dict(case=case,family=item['family'],optimization=opt,role=item['role'],science=observed))
                    print('UBUNTU_ACTIVE_RIA_MEAN_LIMIT_ARCHIVE_CONTEXT_PASS',opt,case,flush=True)
    assert len(reports)==54*len(optimizations) and len(pairs)==54
    new=[v for v in reports if v['role']=='new-representative-mean-composition'];assert len(new)==24*len(optimizations)
    return dict(status='GENUINE_ORIGINAL_UBUNTU_CURRENT_MEAN_LIMIT_ARCHIVE_SCIENCE_PASS_NOT_CANONICAL_ADMITTED',contexts=reports,actual_source_captures=captures,original_provider_and_mean2_source_reuse=reuse_reports,actual_current_platform_operator_components=components,optimizations=list(optimizations),physically_executed_contexts=len(reports),affected_existing_requalified_contexts=30*len(optimizations),actually_new_contexts=len(new),primary_days=35*len(reports),exact_cold_windows=3*len(reports),native_own_positives=len(reports),compiled_native_refusals=sum(v['science']['native']['compiled_native_refusals'] for v in reports),public_transactions=len(reports),new_scope_primary_days=35*len(new),new_scope_exact_cold_windows=3*len(new),new_scope_native_own_positives=len(new),new_scope_compiled_native_refusals=sum(v['science']['native']['compiled_native_refusals'] for v in new),new_scope_public_transactions=len(new),original_O0_O2_ledger_and_eleven_native_pairs_exact=len(optimizations)==2,old_source_BUILD_or_input_fields_rebound=False,compiler_executions=0,model_executions=0,canonical_admission=False)
