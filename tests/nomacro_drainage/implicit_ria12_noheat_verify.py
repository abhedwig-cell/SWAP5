"""Own actual implicit NoHeat evidence and preserve genuine canonical M20 admission."""
from contextlib import ExitStack
import hashlib,json,re
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_ria12_noheat_source_inverse import R,PARENT,git,audit as inverse
from implicit_ria12_noheat_inherited import parent_admission,preservation
from implicit_ria12_noheat_archive_science import audit as science,PRODUCER
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files,materialized
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text

SEALED='e9b856d8c43accaa9edda0c93b5394dbb881fa4c'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/implicit_ria12_noheat_verify.py'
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
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,plain_text_identity='Entire canonical text spelling equals the actual indexed Git blob ID; fresh actual text/eol attributes, original raw bytes retained',physical_source_inverse=physical,source_or_HEAD_projected=False)



def custody():
    with ExitStack() as stack:
        store=Archive(data_source(),'IMPLICIT_RIA12_NOHEAT_STATE21_ORIGINAL_PORTABLE_CI_RAW_V1',stack)
        stem='IMPLICIT_RIA12_NOHEAT_STATE21_ORIGINAL_PORTABLE_CI'
        q=json.loads(store.get(stem+'_CUSTODY_V1.json'))
        assert q['actual_producer']==PRODUCER and q['run']==46466556873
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
    local=science(data_source(),'Windows');portable=science(data_source(),'Ubuntu')
    assert local['primary_days']==portable['primary_days']==1120 and local['exact_cold_windows']==portable['exact_cold_windows']==96
    return dict(status='BOUNDED_ORIGINAL_IMPLICIT_NOHEAT_RIA12_SOURCE_RAW_NATIVE_TRANSACTION_AND_INHERITED_ADMISSION_PASS',actual_current_source=current,inherited_actual_canonical=parent,actual_prior_source_emissions=prior,actual_original_portable_CI_custody=official,Windows=local,Ubuntu=portable,new_contexts=64,new_primary_days=2240,new_exact_cold_windows=192,coadmitted_contexts=1164,coadmitted_exact_cold_windows=3432,qualified_scope='All12 Mean1 original NoHeat water/CDE bottom5/6/8 drainage0/1 with original35 periods; fourteen default and two explicitly selected precision inputs per optimization and platform',default_wet_failures_relabelled=False,B1_snapshot_admission_claimed=False,old_BUILD_or_scientific_identities_rebound=False,canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2))
