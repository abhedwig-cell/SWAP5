"""Read original native refusal, compiled witness and public transaction bytes."""
import io,json,struct,zipfile
from pathlib import Path
from mean7_constituents61_archive_science import H,checkpoint


def refusals(a,prefix,build,origin,*,cache=False):
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw);br=a.get(build+'/BUILD.json')
    count=25 if cache else 29
    status=('TWENTY_FIVE_COMPILED_AGE61_NUMERIC_CACHE_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS' if cache else
            'TWENTY_NINE_COMPILED_CONSTITUENT61_FOOTER_KIND_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS')
    assert q['status']==status and q['actual_BUILD_sha256']==H(br)
    assert q['Fortran_compiler_executions']==q['physical_model_days']==0
    assert q['compiled_refusals']==q['public_early_refusals']==count and q['genuine_compiled_controls']==2
    assert len(q['controls'])==count+2 and len({v['role'] for v in q['controls']})==count+2
    with zipfile.ZipFile(io.BytesIO(origin)) as z:
        native=z.read('macro.bin');end=z.read('result.end');manifest=json.loads(z.read('checkpoint.json'))
    assert H(origin)==q['actual_original_checkpoint_sha256']
    for item in q['controls']:
        base=prefix+'/'+item['role'];b=a.get(base+'/origin/macro.bin');out=a.get(base+'/donor.stdout');err=a.get(base+'/donor.stderr')
        genuine=item['role'].startswith('genuine')
        assert H(b)==item['native_sha256'] and (b'HYBRID_READY' in out)==item['ready']==genuine
        assert b'HYBRID_DAY_RETURN' not in out
        if genuine:assert b==native and item['returncode']==100 and b'Swap normal completion!' in out
        else:
            assert b!=native and item['returncode'] not in (0,100)
            assert item['python_structural_refusal'] and item['public_constructor_refusal'] and not item['public_model_process_attempts']
            forged=a.get(base+'/coherent-manifest-forgery.zip');assert H(forged)==item['forged_zip_sha256']
            with zipfile.ZipFile(io.BytesIO(forged)) as z:
                m=json.loads(z.read('checkpoint.json'))
                assert z.read('macro.bin')==b and z.read('result.end')==end
                assert m['files']['macro.bin']==H(b) and m['files']['result.end']==H(end)
                assert m['binding']==manifest['binding'] and m['receipt']==manifest['receipt']
    return dict(result_sha256=H(raw),compiled_refusals=count,public_early_refusals=count,genuine_compiled_controls=2,
                actual_BUILD_sha256=H(br),compiler_executions=0,model_days=0)


def stock(a,prefix,build,origin):
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='REAL_COMPILED_CDE_NATIVE_STOCK_INCONSISTENCY_REFUSED_BEFORE_READY_PASS'
    assert q['actual_BUILD_sha256']==H(a.get(build+'/BUILD.json')) and q['model_days']==q['compiler_executions']==0
    assert H(origin)==q['actual_original_checkpoint_sha256'] and len(q['controls'])==3
    with zipfile.ZipFile(io.BytesIO(origin)) as z:native=z.read('macro.bin');end=z.read('result.end')
    ends=[]
    for index,item in enumerate(q['controls']):
        base=prefix+'/control-'+str(index);b=a.get(base+'/origin/result.end');out=a.get(base+'/donor.stdout');err=a.get(base+'/donor.stderr')
        genuine=index!=1
        assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256']
        assert H(b)==item['actual_result_end_sha256'] and H(native)==item['actual_macro_sha256']
        assert (b'HYBRID_READY' in out)==item['ready']==genuine and b'HYBRID_DAY_RETURN' not in out
        if genuine:assert b==end and item['returncode'] in (0,100)
        else:
            assert item['returncode'] not in (0,100) and b'Foreign mean7 constituent61 CDE constitutive state' in out+err
            assert b!=end and len(b)==len(end)
        ends.append(b)
    # Exactly one original binary64 CML word changed; CMSY remains untouched.
    differences=[i for i,(x,y) in enumerate(zip(ends[0],ends[1])) if x!=y]
    assert differences and max(differences)-min(differences)<8
    assert q['single_CML_changed']==q['single_CML_original']*1.01 and q['CMSY_macro_bytes_unchanged']
    return dict(result_sha256=H(raw),compiled_constitutive_refusals=1,genuine_constitutive_controls=2,
                compiler_executions=0,model_days=0)


def witness(a,prefix,build,parameters,*,original=None,old_build=None):
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw);br=a.get(build+'/BUILD.json')
    assert q['status']=='ACTUAL_PRODUCTION_MEAN7_OBJECT_ALL_LOADED_PARAMETER_BITS_AND_READONLY_MAIN_INVERSE_PASS_ZERO_MODEL_DAYS'
    assert q['actual_BUILD_sha256']==H(br)
    source=original or prefix;bits=a.get(source+'/original/mean7-input-witness.bin')
    assert struct.unpack('<6i',bits[:24])==tuple(parameters['header']) and bits[24:]==parameters['native_parameter_bits']
    assert H(bits)==q['actual_native_witness_sha256'] and q['actual_native_parameter_words']==parameters['words']
    out=a.get(source+'/actual-original-initialization.stdout')
    assert b'HYBRID_READY' in out and b'HYBRID_DAY_RETURN' not in out and b'Swap normal completion!' in out
    main=a.get((old_build or build)+'/swap_main.f90')
    assert a.get(source+'/original-swap_main.f90')==main and b'Call Exit(100)' in main
    assert q['all_uninstrumented_model_source_BUILD_and_linked_object_bytes_unchanged']
    if original:
        prior=a.get(original+'/RESULT.json');old=json.loads(prior)
        assert H(prior)==q['original_failed_report_sha256'] and old['status']=='FAILED_READONLY_MEAN7_NATIVE_WITNESS_NOT_MODEL_OR_ADMISSION'
        assert [v['returncode'] for v in old['commands']]==[0,0,100]
        assert q['Fortran_compiler_commands_executed_this_read']==q['native_initializations_executed_this_read']==0
    return dict(result_sha256=H(raw),actual_loaded_parameter_words=parameters['words'],
                compiled_original_parameter_bits_exact=True,original_failed_observer_retained=original is not None,
                compiler_executions_this_read=0,model_executions_this_read=0)


def public(a,prefix,build,profile,meta,parameters,inputs,coupling_source):
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='PUBLIC_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS'
    assert q['actual_BUILD_sha256']==H(a.get(build+'/BUILD.json'))
    assert q['actual_original_profile_result_sha256']==H(a.get(profile+'/RESULT.json'))
    assert q['physical_Fortran_compiler_executions']==0 and q['support_C_compiler_executions']==len(q['support_C_compiler_commands'])==2
    for cmd in q['support_C_compiler_commands']:
        assert Path(cmd['command'][0]).stem.lower() in ('cc','gcc','clang') and cmd['returncode']==0
    assert (q['public_endpoints'],q['one_day_physical_trials'],q['accepted_public_days'])==(8,4,2)
    assert q['discard_no_state_advance'] and q['replay_exact'] and q['disk_recovery_following_day_exact'] and q['complete_native_endpoint_exact']
    accepted=a.get(prefix+'/recovered/'+q['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
    with zipfile.ZipFile(io.BytesIO(accepted)) as z:sha=json.loads(z.read('checkpoint.json'))['binding']['external_daily']['source_sha256']
    assert sha in {H(coupling_source),H(coupling_source.replace(b'\r\n',b'\n')),H(coupling_source.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))}
    endpoint=checkpoint(accepted,meta,parameters,inputs,4,public_source_sha=sha)
    reference=checkpoint(a.get(profile+'/trajectory/accepted-column-1-day-4.zip'),meta,parameters,inputs,4)
    assert endpoint['native']==reference['native'] and endpoint['end']==reference['end']
    return dict(result_sha256=H(raw),public_endpoints=8,one_day_trials_separate=4,accepted_public_days=2,
                coupling_source_sha256=sha,exact_native_public_endpoint=True,compiler_executions_this_read=0,model_executions_this_read=0)


def first_adoption(a,base,old_build,build,parameters,inputs,coupling_source):
    """The actual old primary, read-only guard, and new public origin stay distinct."""
    profile=base+'/conservative-ordinary-v1';bridge=base+'/conservative-stock-bridge-v1'
    raw=a.get(bridge+'/RESULT.json');q=json.loads(raw)
    old_meta=json.loads(a.get(old_build+'/BUILD.json'));meta=json.loads(a.get(build+'/BUILD.json'))
    assert q['status']=='EXPLICIT_OLD_ORIGIN_NEW_READONLY_GUARD_NATIVE_REFUSAL_AND_DAY2_TO4_EXACT_PASS_NOT_ADMITTED'
    assert q['actual_original_model_source']=='0bc5da3a9218468fd4c43afba7de691e0b7966be'
    assert q['actual_original_BUILD_sha256']==H(a.get(old_build+'/BUILD.json'))
    assert q['actual_new_BUILD_sha256']==H(a.get(build+'/BUILD.json'))
    assert q['original_source_BUILD_or_manifest_rebound'] is False and q['old_prefix_days_reexecuted']==q['compiler_executions']==0
    assert old_meta['inputs']==meta['inputs'] and old_meta['project']==meta['project']
    for item in q['compatibility']['generated_sources']:
        left=a.get(old_build+'/'+item['path']);right=a.get(build+'/'+item['path'])
        assert H(left)==item['old_sha256']==old_meta['identity']['donor_generated'][item['path']]
        assert H(right)==item['new_sha256']==meta['identity']['donor_generated'][item['path']]
        if item['path']!='solute.f90':assert left==right
        else:assert item['exact_original_inverse'] and b'Foreign mean7 constituent61 CDE constitutive state' in right
    assert a.get(old_build+'/MOD_Kavg_Szym.o')==a.get(build+'/MOD_Kavg_Szym.o')
    old_day2=a.get(profile+'/trajectory/accepted-column-1-day-2.zip')
    with zipfile.ZipFile(io.BytesIO(old_day2)) as z:native=z.read('macro.bin');end=z.read('result.end')
    for index,item in enumerate(q['controls']):
        prefix=bridge+'/control-'+str(index);out=a.get(prefix+'/donor.stdout');err=a.get(prefix+'/donor.stderr')
        assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256']
        assert item['unchanged_macro_sha256']==H(native)
        genuine=index!=1
        assert (b'HYBRID_READY' in out)==item['ready']==genuine and b'HYBRID_DAY_RETURN' not in out
        if genuine:assert item['returncode']==100 and item['result_end_sha256']==H(end)
        else:assert item['returncode'] not in (0,100) and b'Foreign mean7 constituent61 CDE constitutive state' in out+err
    guarded=a.get(bridge+'/trajectory/accepted-column-1-day-4.zip')
    n=refusals(a,base+'/conservative-native-guard-controls-v1',build,guarded)
    w=witness(a,base+'/conservative-native-witness-v1',old_build,parameters)
    pub=base+'/conservative-complete-public-B-v1';pr=a.get(pub+'/RESULT.json');p=json.loads(pr)
    assert p['status']=='FIRST_CONSERVATIVE_REAL_GUARD_DAY2_ORIGIN_AND_TWO_DAY_PUBLIC_DISCARD_REPLAY_ACCEPT_DISK_RECOVERY_EXACT_PASS_NOT_ADMITTED'
    assert p['actual_BUILD_sha256']==H(a.get(build+'/BUILD.json')) and p['actual_reference_model_producer']==q['actual_original_model_source']
    assert p['new_primary_days']==0 and p['new_native_adoption_days']==1 and p['public_one_day_trials']==4
    assert p['public_endpoints']==8 and p['accepted_public_days']==2 and p['old_BUILD_SOURCE_or_manifest_rebound'] is False
    assert H(a.get(profile+'/RESULT.json'))==p['original_primary_profile_sha256']
    origin=a.get(pub+'/actual-guard-day2/accepted-column-1-day-2.zip')
    assert H(origin)==p['actual_new_guard_day2_sha256']
    new=checkpoint(origin,meta,parameters,inputs,2);old=checkpoint(old_day2,old_meta,parameters,inputs,2)
    assert new['native']==old['native'] and new['end']==old['end']
    accepted=a.get(pub+'/recovered/accepted-column-1-day-4.zip')
    with zipfile.ZipFile(io.BytesIO(accepted)) as z:sha=json.loads(z.read('checkpoint.json'))['binding']['external_daily']['source_sha256']
    assert sha in {H(coupling_source),H(coupling_source.replace(b'\r\n',b'\n')),H(coupling_source.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))}
    actual=checkpoint(accepted,meta,parameters,inputs,4,public_source_sha=sha)
    original=checkpoint(a.get(profile+'/trajectory/accepted-column-1-day-4.zip'),old_meta,parameters,inputs,4)
    assert actual['native']==original['native'] and actual['end']==original['end']
    return dict(status='INDEPENDENT_FIRST_OLD_PRIMARY_NEW_GUARD_NATIVE_REFUSAL_AND_PUBLIC_ADOPTION_PASS',
                original_primary_BUILD_sha256=H(a.get(old_build+'/BUILD.json')),guard_BUILD_sha256=H(a.get(build+'/BUILD.json')),
                bridge_result_sha256=H(raw),public_result_sha256=H(pr),native=n,witness=w,
                compiled_constitutive_refusals=1,genuine_constitutive_controls=2,public_endpoints=8,public_one_day_trials=4,
                old_SOURCE_BUILD_or_manifest_rebound=False,compiler_executions_this_read=0,model_executions_this_read=0)
