"""Own actual RIA/aquifer composition; inherit real M26 without frozen-HEAD projection."""
import hashlib,json,re,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from frost_boundary_git_archive import GitArchiveSource
from ria12_aquifer_composition_source_inverse import inverse
from ria12_aquifer_composition_inherited import parent_admission
from ria12_aquifer_composition_science import audit
from ria12_aquifer_composition_transaction_science import audit as transaction_audit
from ria12_aquifer_composition_custody import observe as official_custody
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
SEALED='784e4887c65d696f170eab6056b390ccc7b36bfc'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/ria12_aquifer_composition_verify.py'
PARENT='306589fea3353cde0fe61d04d018d3bf93cef759'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def source():
    head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
    assert re.fullmatch('[0-9a-f]{40}',SEALED),'Final real current source tree has not been sealed'
    current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
    tracked=tracked_working_files();metadata={PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json'};pending=[];observed=0
    present,actual_metadata=working_metadata(R,tracked)
    for path,(mode,kind,digest) in current.items():
        assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
        if path not in metadata|{SELF}:assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
        if not present[path]:continue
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
    route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py'
    actual=git('show','HEAD:'+route);prior=git('show',PARENT+':'+route)
    new=b' import ria12_aquifer_composition_verify as closed_owner\n';old=b' import ria12_inactive_aquifer_verify as closed_owner\n'
    assert actual.count(new)==4 and actual.replace(new,old)==prior
    physical=inverse();status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
    assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED'
    assert status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
    assert status['coadmission']['contexts']==1988 and status['coadmission']['short35_contexts']==1878
    assert status['coadmission']['exact_cold_windows']==5904 and status['coadmission']['native_calendar_samples']==7122
    assert status['ria_aquifer27']['RC3_changed'] is False
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,plain_text_identity='Entire canonical text spelling equals actual indexed Git blob; raw observed bytes and actual attributes retained separately',physical_source_inverse=physical,whole_previous_registration_body_inverse=True,source_or_HEAD_projected=False)



def guard_previous_source():
 source();proof=data_source();parent_admission(proof);official_custody(proof);return True


def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True


def strip_current_evidence(text):
 from implicit_ria12_means_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


def verify():
 current=source();proof=data_source();parent=parent_admission(proof);official=official_custody(proof)
 windows=audit(proof,'Windows');ubuntu=audit(proof,'Ubuntu')
 for report in [windows,ubuntu]:
  assert report['actually_new_full35_contexts']==44 and report['primary_days']==1540 and report['exact_cold_windows']==132
  assert report['native_own_positives']==88
 assert len(windows['contexts'])==len(ubuntu['contexts'])==44
 transaction_windows=transaction_audit(proof,'Windows');transaction_ubuntu=transaction_audit(proof,'Ubuntu')
 assert transaction_windows['public_transactions']==transaction_ubuntu['public_transactions']==44
 return dict(status='BOUNDED_ORIGINAL_ACTIVE_RIA_AQUIFER_FULL35_CURRENT_SOURCE_RAW_COLD_NATIVE_AND_INHERITED_ADMISSION_PASS',actual_current_source=current,inherited_actual_canonical=parent,original_official_portable_custody=official,Windows=windows,Ubuntu=ubuntu,public_transactions=dict(Windows=transaction_windows,Ubuntu=transaction_ubuntu),actual_public_transactions=88,actual_complete_native_transaction_endpoints=352,actually_new_full35_contexts=88,actual_primary_days=3080,actual_exact_cold_windows=264,actual_native_own_positives=176,actual_compiled_native_refusals=windows['compiled_native_refusals']+ubuntu['compiled_native_refusals'],actual_days_with_nonzero_soil_aquifer_exchange=windows['nonzero_exchange_days']+ubuntu['nonzero_exchange_days'],coadmitted_contexts=1988,coadmitted_short35_contexts=1878,coadmitted_exact_cold_windows=5904,existing_native_calendar_samples=7122,old_SOURCE_BUILD_or_reader_identities_rebound=False,existing_AQ_RIA_physical_equations_and_numerical_policy_unchanged=True,old_zero_aquifer_native_codecs_and_programs_preserved=True,new_bounded_composition_codec='S5RAQC01',original_pressure_input_dates_or_checkpoint_envelopes_normalized=False,canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)



if __name__=='__main__':print(json.dumps(verify(),indent=2))
