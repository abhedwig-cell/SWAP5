"""Preserve actual old failure roles and coherent public refusal observations."""
import io,json,zipfile
from mean7_constituents61_archive_science import H


def failures(archives):
    out={}
    a=archives[2];prefix='original-Windows-O0-pilot-and-native-observations/conservative-native-stock-gap-v2'
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='REAL_COMPILED_FINITE_CML_CMSY_INCONSISTENCY_REACHED_READY_GAP_NOT_QUALIFIED'
    assert q['model_days']==q['compiler_executions']==0 and q['required_refusal'] is False
    assert [v['ready'] for v in q['controls']]==[True,True,True]
    for i,item in enumerate(q['controls']):
        stdout=a.get(prefix+'/control-'+str(i)+'/donor.stdout');assert H(stdout)==item['stdout_sha256']
        assert b'HYBRID_READY' in stdout and b'HYBRID_DAY_RETURN' not in stdout
    out['original_native_stock_gap']=dict(report_sha256=H(raw),original_status=q['status'],role='ORIGINAL_REAL_NATIVE_CML_CMSY_GAP_NOT_SILENTLY_PROMOTED_TO_PASS')
    for opt in ('O0','O2'):
        a=archives[4];prefix='original-Windows-'+opt+'-stopped-matrix/reactive-cde-ordinary-profile'
        raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
        assert q['status']=='FAILED_BOUNDED_MEAN7_CONSTITUENT61_FEEDBACK_NOT_QUALIFIED'
        daily=a.get(prefix+'/trajectory/daily.jsonl');assert len(daily.splitlines())==1
        stdout=a.get(prefix+'/trajectory/original/donor.stdout');stderr=a.get(prefix+'/trajectory/original/donor.stderr')
        assert b'Foreign mean7 constituent61 CDE constitutive state' in stdout+stderr
        out['original_sorption_inverse_'+opt]=dict(report_sha256=H(raw),original_status=q['status'],accepted_primary_prefix_days=1,role='ORIGINAL_RELATIVE_STOP_NATIVE_PUBLICATION_FAILURE_NOT_QUALIFIED')
        a=archives[5];prefix='actual-A/'+opt+'/sorption-A-v1';raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
        assert q['status']=='RUNNING_REAL_ORIGINAL_MEAN7_CDE_SORPTION_PROCESS_CONTRACT_NOT_ADMITTED'
        error=a.get(prefix+'/original-relative-stop/swap.err');assert b'S_CONC' in error and b'Adjust inlist_csv' in error
        out['original_sorption_SDK_output_'+opt]=dict(report_sha256=H(raw),original_status=q['status'],error_sha256=H(error),role='ORIGINAL_SDK_OUTPUT_LIST_REFUSAL_WITHOUT_COMPLETED_MODULE_A_STATUS')
    a=archives[5];prefix='original-AGE-missing-required-table-refusal';raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='FAILED_BOUNDED_MEAN7_CONSTITUENT61_FEEDBACK_NOT_QUALIFIED'
    error=a.get(prefix+'/trajectory/original/swap.err');stdout=a.get(prefix+'/trajectory/original/donor.stdout')
    assert b'Variable AGEMLTB not present' in error and b'HYBRID_READY' not in stdout and b'HYBRID_DAY_RETURN' not in stdout
    out['original_AGE_missing_required_table']=dict(report_sha256=H(raw),error_sha256=H(error),role='ORIGINAL_REQUIRED_INPUT_REFUSAL_BEFORE_READY_NOT_MODEL_SCIENCE')
    a=archives[6];prefix='actual-Windows-O2/age-ordinary-profile-v2';raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='FAILED_BOUNDED_MEAN7_CONSTITUENT61_FEEDBACK_NOT_QUALIFIED'
    assert q['error']=="ValueError('Original age candidate exceeds accepted age balance policy')"
    assert a.get(prefix+'/trajectory/daily.jsonl')==b''
    stdout=a.get(prefix+'/trajectory/original/donor.stdout');assert stdout.count(b'HYBRID_DAY_RETURN')==1
    out['original_AGE_moment']=dict(report_sha256=H(raw),stdout_sha256=H(stdout),accepted_days=0,private_executed_days=1,role='ORIGINAL_SCALED_MOMENT_FAILURE_RETAINED_NOT_RELAXED')
    a=archives[7]
    for version,expected,role in [('v1',"ValueError('Foreign actual original age provider')",'ORIGINAL_TRANSFORMED_PROVIDER_VALIDATION_REFUSAL_BEFORE_MODEL'),
                                  ('v2',"ValueError('Missing actual AGE61 cache receipt')",'ORIGINAL_HOST_RECEIPT_INTERFACE_FAILURE_NO_DURABLE_ACCEPTANCE')]:
        prefix='actual-first-compensated-AGE/age-ordinary-compensated-'+version;raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
        assert q['status']=='FAILED_BOUNDED_MEAN7_CONSTITUENT61_FEEDBACK_NOT_QUALIFIED' and q['error']==expected
        if version=='v1':assert not any(n.startswith(prefix+'/trajectory/') for n in a.names)
        else:
            assert a.get(prefix+'/trajectory/daily.jsonl')==b''
            assert a.get(prefix+'/trajectory/original/donor.stdout').count(b'HYBRID_DAY_RETURN')==1
        out['original_AGE_compensated_'+version]=dict(report_sha256=H(raw),original_status=q['status'],role=role)
    return dict(status='ORIGINAL_NATIVE_INPUT_MODULE_NUMERIC_AND_HOST_FAILURE_ROLES_INDEPENDENTLY_READ_WITHOUT_RECLASSIFICATION',observations=out,compiler_executions=0,model_executions=0)


def coherent_public(a):
    prefix='actual-corrected-O0-B-C/reactive-coherent-CML-public-refusal-v1';raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='PUBLIC_COHERENT_CML_CMSY_INCONSISTENCY_REFUSED_BEFORE_READY_WITHOUT_ACCEPTED_STATE_ADVANCE_PASS'
    assert q['physical_model_days']==0 and q['original_BUILD_or_checkpoint_rebound'] is False
    assert q['public_constructor_structural_acceptance'] and q['native_restore_refused_before_READY']
    assert q['accepted_day_unchanged']==2 and q['accepted_revision_unchanged']==0 and q['original_checkpoint_and_BUILD_unchanged']
    forged=a.get(prefix+'/coherent-negative-CML-only.zip');assert H(forged)==q['forged_zip_sha256']
    original=a.get('actual-corrected-O0-B-C/reactive-ordinary-corrected-v1/trajectory/accepted-column-1-day-2.zip')
    assert H(original)==q['original_checkpoint_sha256']
    with zipfile.ZipFile(io.BytesIO(forged)) as z,zipfile.ZipFile(io.BytesIO(original)) as o:
        m=json.loads(z.read('checkpoint.json'));assert z.read('macro.bin')==o.read('macro.bin')
        assert z.read('result.end')!=o.read('result.end')
        assert all(H(z.read(n))==pin for n,pin in m['files'].items())
    stdout=a.get(prefix+'/public/trial-1/original/donor.stdout')
    assert b'HYBRID_READY' not in stdout and b'HYBRID_DAY_RETURN' not in stdout
    assert b'Foreign mean7 constituent61 CDE constitutive state' in stdout+a.get(prefix+'/public/trial-1/original/donor.stderr')
    return dict(status='INDEPENDENT_COHERENT_CML_FORGERY_PUBLIC_PREPARE_REFUSAL_WITHOUT_ACCEPTED_STATE_ADVANCE_PASS',result_sha256=H(raw),forged_zip_sha256=H(forged),compiler_executions=0,model_executions=0)
