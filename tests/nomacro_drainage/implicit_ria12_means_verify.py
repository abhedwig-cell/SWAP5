"""Own both original mean families and retain genuine canonical M21 admission."""
from contextlib import ExitStack
import hashlib,json,re
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_ria12_means_source_inverse import R,PARENT,git,audit as inverse
from implicit_ria12_means_inherited import parent_admission,preservation
from implicit_ria12_means_archive_science import audit as noheat_science
from implicit_ria12_means_thermal_archive_science import audit as thermal_science
from implicit_ria12_means_event_archive_science import audit as event_science
from implicit_ria12_means_portable_science import audit as portable_science,PRODUCER
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files,materialized
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text

SEALED='0000000000000000000000000000000000000000'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/implicit_ria12_means_verify.py'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()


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
    assert n==m==1 and after==before,'Changed source-owner body'
    attrs,attribute_commands=source_attributes(R,[path for path,_,_ in pending]);unusual=[]
    for path,digest,original in pending:
        raw=(R/path).read_bytes();assert SHA(raw)==original
        if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
    eols,commands=actual_eol_inventory([path for path,_,_ in unusual])
    for path,digest,original in unusual:
        raw=(R/path).read_bytes();assert SHA(raw)==original;original_git_payload(raw,path,digest,eols)
    physical=inverse();status=json.loads((R/(PREFIX+'STATUS.json')).read_text())
    assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED'
    assert status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
    assert status['coadmission']['contexts']==1404 and status['coadmission']['short35_contexts']==1294 and status['coadmission']['exact_cold_windows']==4152
    assert status['coadmission']['native_calendar_samples']==7122 and status['implicit_ria12_means22']['RC3_changed'] is False
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,plain_text_identity='Entire canonical text spelling equals the actual indexed Git blob ID; fresh actual text/eol attributes, original raw bytes retained',physical_source_inverse=physical,source_or_HEAD_projected=False)



def custody():
    with ExitStack() as stack:
        store=Archive(data_source(),'IMPLICIT_RIA12_MEANS22_ORIGINAL_PORTABLE_CI_RAW_V1',stack)
        stem='IMPLICIT_RIA12_MEANS22_ORIGINAL_PORTABLE_CI'
        q=json.loads(store.get(stem+'_CUSTODY_V1.json'))
        assert q['actual_producer']==PRODUCER and q['run']==46499956679
        assert len(q['logs'])==len(q['artifacts'])==2
        run=json.loads(store.get(stem+'_RUN_ORIGINAL_API_V1.json'));assert run['head_sha']==PRODUCER and run['conclusion']=='success'
        for item in q['logs']:
            value=store.get(item['log']);assert len(value)==item['bytes'] and SHA(value)==item['sha256'] and item['actual_producer']==PRODUCER
        return dict(original_successful_run=q['run'],actual_scientific_producer=PRODUCER,original_logs=2,original_bytes_normalized=False)


def guard_previous_source():
    source();parent_admission();preservation(data_source());custody();return True


def publication_dependencies_unchanged():return guard_previous_source()


def strip_current_evidence(text):
    from implicit_ria12_verify import strip_current_evidence as previous_strip
    return previous_strip(text)


def verify():
    current=source();parent=parent_admission();prior=preservation(data_source());official=custody()
    dry=noheat_science(data_source());thermal=thermal_science(data_source());event=event_science(data_source());portable=portable_science(data_source())
    assert dry['primary_days']==2800 and thermal['primary_days']==1330 and event['primary_days']==70 and portable['primary_days']==4200
    assert dry['exact_cold_windows']+thermal['exact_cold_windows']+event['exact_cold_windows']==portable['exact_cold_windows']==360
    assert len(thermal['original_day7_refusals'])==2
    return dict(status='BOUNDED_ORIGINAL_IMPLICIT_RIA12_MEAN2_TO6_SOURCE_RAW_NATIVE_TRANSACTION_AND_INHERITED_ADMISSION_PASS',actual_current_source=current,inherited_actual_canonical=parent,actual_prior_source_emissions=prior,actual_original_portable_CI_custody=official,Windows_NoHeat=dry,Windows_default_thermal=thermal,Windows_explicit_event=event,Ubuntu=portable,new_contexts=240,new_primary_days=8400,new_exact_cold_windows=720,new_native_own_positives=240,new_compiled_native_refusals=4800,new_public_transactions=240,coadmitted_contexts=1404,coadmitted_exact_cold_windows=4152,qualified_scope='All12 original means2..6: eight NoHeat water/CDE boundary/drainage/wet surfaces and four numerical-heat/Snow primary1/6 surfaces. NoHeat wet-primary uses explicitly paired precision; Snow/CDE mean6 explicitly uses existing event closure. Original35 inputs/dates and family-specific criteria retained.',default_original_day7_refusals_preserved=True,all_build_preflight_refusals_preserved=True,automatic_fallback=False,thermal_global_water_limit_not_invented=True,B1_snapshot_admission_claimed=False,old_BUILD_or_scientific_identities_rebound=False,canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)



if __name__=='__main__':print(json.dumps(verify(),indent=2))
