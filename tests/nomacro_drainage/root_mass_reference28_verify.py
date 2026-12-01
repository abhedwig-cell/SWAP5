"""Own explicit corrected root reference; preserve real M27 without source projection."""
import hashlib,json,re,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from frost_boundary_git_archive import GitArchiveSource
from root_mass_reference28_source_inverse import inverse
from root_mass_reference28_inherited import parent_admission
from root_mass_reference28_archive_science import observe
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
SEALED='296b866e1914d7df54245612ae74acaf453e997a'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/root_mass_reference28_verify.py'
PARENT='03ed8c1158115a7d949c5b9ab1abb551bd438af3'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def science(proof):
 return observe(proof,git('show','HEAD:research/nomacro-audit-response-spatial01/evidence/A_G_RAW_V1.zip'))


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
    new=b' import root_mass_reference28_verify as closed_owner\n';old=b' import ria12_aquifer_composition_verify as closed_owner\n'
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
 source();proof=data_source();parent_admission(proof);science(proof);return True


def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True


def strip_current_evidence(text):
 from implicit_ria12_means_verify import strip_current_evidence as previous_strip
 # Exact one-line operational checkout addition; original job bodies survive.
 extra='            /integration/f-ci/nomacro-complete01/*.json\n'
 assert text.count(extra)==1,'Missing/ambiguous current MC metadata checkout'
 return previous_strip(text.replace(extra,'',1))


def verify():
 current=source();proof=data_source();parent=parent_admission(proof);checked=science(proof)
 assert checked['actual_primary_Ubuntu_days']==2400 and checked['actual_Ubuntu_cold_days']==12
 assert checked['actual_public_trial_days']==24 and checked['earlier_corrected_Windows_400day_trajectories_inherited']==6
 return dict(status='BOUNDED_EXPLICIT_CORRECTED_ROOT_REFERENCE_SOURCE_ORACLE_NATIVE_PUBLIC_AND_INHERITED_ADMISSION_PASS',
   actual_current_source=current,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,
   inherited_default_contexts=1988,corrected_reference_contexts=12,corrected_reference_windows_full_periods_inherited=6,
   actual_new_Ubuntu400_day_contexts=6,actual_new_Ubuntu_primary_days=2400,
   existing_native_calendar_samples=7122,old_SOURCE_BUILD_or_reader_identities_rebound=False,
   literal_B0_and_corrected_reference_separate=True,new_bounded_codec='S5RCU001',
   mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,
   functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',
   global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',
   compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
