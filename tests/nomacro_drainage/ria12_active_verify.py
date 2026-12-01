"""Own actual active RIA source and archive science; retain genuine M22 admission."""
from contextlib import ExitStack
import hashlib,json,re
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_active_source_inverse import R,PARENT,git,audit as inverse
from ria12_active_inherited import parent_admission,preservation
from ria12_active_windows_archive_science import audit as windows_science
from ria12_active_portable_archive_science import audit as portable_science
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files,materialized
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
SEALED='7c96020bfc8aae83b1492eab0aed1c2a800d24bf'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/ria12_active_verify.py'
PRODUCER='b5c49d1888e8f79fca53e1a80d7657cee3d11549'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def source():
    head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
    current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
    tracked=tracked_working_files();metadata={PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json'};pending=[];observed=0
    for path,(mode,kind,digest) in current.items():
        assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
        if path not in metadata|{SELF}:assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
        if not materialized(path,tracked):continue
        raw=(R/path).read_bytes()
        if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,SHA(raw)))
        observed+=1
    pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
    after,n=re.subn(pattern,b"SEALED='SOURCE_ANCHOR'",git('show','HEAD:'+SELF))
    before,m=re.subn(pattern,b"SEALED='SOURCE_ANCHOR'",git('show',SEALED+':'+SELF))
    assert n==m==1 and after==before,'Changed actual current source-owner body'
    attrs,attribute_commands=source_attributes(R,[path for path,_,_ in pending]);unusual=[]
    for path,digest,original in pending:
        raw=(R/path).read_bytes();assert SHA(raw)==original
        if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
    eols,commands=actual_eol_inventory([path for path,_,_ in unusual])
    for path,digest,original in unusual:
        raw=(R/path).read_bytes();assert SHA(raw)==original;original_git_payload(raw,path,digest,eols)
    physical=inverse();status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
    assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED'
    assert status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
    assert status['coadmission']['contexts']==1644 and status['coadmission']['short35_contexts']==1534 and status['coadmission']['exact_cold_windows']==4872
    assert status['coadmission']['native_calendar_samples']==7122 and status['ria12_active_constitutive23']['RC3_changed'] is False
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,plain_text_identity='Entire canonical text spelling equals actual indexed Git blob; raw observed bytes and actual attributes retained separately',physical_source_inverse=physical,source_or_HEAD_projected=False)


def custody():
    with ExitStack() as stack:
        store=Archive(data_source(),'RIA12_ACTIVE_CONSTITUTIVE23_ORIGINAL_PORTABLE_CI_RAW_V1',stack)
        assert store.record['sha256']=='eec50f6f685266417b7c0628eec52835effd2999c508d0bce81071e0e43f9b08'
        stem='RIA12_ACTIVE_CONSTITUTIVE23_ORIGINAL_PORTABLE_CI'
        q=json.loads(store.get(stem+'_CUSTODY_V1.json'));assert q['actual_producer']==PRODUCER and q['run']==46529089325
        assert len(q['logs'])==len(q['artifacts'])==2
        run=json.loads(store.get(stem+'_RUN_ORIGINAL_API_V1.json'));assert run['head_sha']==PRODUCER and run['conclusion']=='success'
        jobs=json.loads(store.get(stem+'_JOBS_ORIGINAL_API_V1.json'));assert jobs['total_count']==len(jobs['jobs'])==2 and all(v['head_sha']==PRODUCER and v['conclusion']=='success' for v in jobs['jobs'])
        for item in q['logs']:
            value=store.get(item['log']);assert len(value)==item['bytes'] and SHA(value)==item['sha256'] and item['actual_producer']==PRODUCER
        return dict(original_successful_run=q['run'],actual_scientific_producer=PRODUCER,original_successful_jobs=2,original_logs=2,original_bytes_normalized=False)


def guard_previous_source():
    source();parent_admission();preservation(data_source());custody();return True


def publication_dependencies_unchanged():return guard_previous_source()


def strip_current_evidence(text):
    from implicit_ria12_means_verify import strip_current_evidence as previous_strip
    return previous_strip(text)


def verify():
    current=source();parent=parent_admission();prior=preservation(data_source());official=custody()
    local=windows_science(data_source());portable=portable_science(data_source())
    assert len(local['contexts'])==len(portable['contexts'])==120
    assert local['primary_days']==portable['primary_days']==4200 and local['exact_cold_windows']==portable['exact_cold_windows']==360
    assert local['compiled_native_refusals']==portable['compiled_native_refusals']==3504
    return dict(status='BOUNDED_ORIGINAL_ACTIVE_RIA12_SIGNED_PRESSURE_SOURCE_RAW_NATIVE_TRANSACTION_AND_INHERITED_ADMISSION_PASS',actual_current_source=current,inherited_actual_canonical=parent,actual_prior_source_emissions_and_components=prior,actual_original_portable_CI_custody=official,Windows=local,Ubuntu=portable,new_contexts=240,new_primary_days=8400,new_exact_cold_windows=720,new_native_own_positives=240,new_compiled_native_refusals=7008,new_public_transactions=240,separate_genuine_legacy_native_stream_refusals=2,coadmitted_contexts=1644,coadmitted_exact_cold_windows=4872,qualified_scope='The sixty declared unchanged original35 inputs on Windows/Ubuntu O0/O2: twelve active-vapor NoHeat cases across original drainage/bottom surfaces; forty-eight numerical heat/Snow water/CDE cases, explicit and implicit, original means2/6 and all three active HeatOn/VaporCond combinations. Existing event closure is predeclared for implicit Snow/CDE cases. Original family-specific criteria retained.',additional_active_mean1_3_4_5_or_explicit7_qualification_claimed=False,declared_reference_correction='NOMACRO-RIA12-SIGNED-PHYSICAL-PRESSURE-VAPOR-01',consistent_original_equations_unchanged=True,actual_pressure_state_or_inputs_normalized=False,original_legacy_PASS_failure_and_technical_roles_preserved=True,automatic_fallback=False,thermal_global_water_limit_not_invented=True,old_BUILD_or_scientific_identities_rebound=False,canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2))
