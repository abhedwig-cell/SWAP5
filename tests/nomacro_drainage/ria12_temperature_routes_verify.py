"""Own actual current temperature composition and inherit immutable M24 admission."""
from contextlib import ExitStack
import hashlib,json,re,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from frost_boundary_git_archive import GitArchiveSource
from ria12_temperature_routes_inherited import parent_admission
from ria12_temperature_routes_preservation import inverse,sources,old_native
from ria12_temperature_routes_windows_science import audit as windows_science
from ria12_temperature_routes_portable_science import audit as portable_science
from ria12_temperature_routes_custody import observe as official_custody
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
SEALED='2c1c8dcf09bca3d0143771ee4180c67fbc792df9'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/ria12_temperature_routes_verify.py'
PARENT='0805908fc55c5c74951053a4803a6e6134311523'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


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
    new=b' import ria12_temperature_routes_verify as closed_owner\n';old=b' import ria12_active_mean_limits_verify as closed_owner\n'
    assert actual.count(new)==4 and actual.replace(new,old)==prior
    physical=inverse();status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
    assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED'
    assert status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
    assert status['coadmission']['contexts']==1900 and status['coadmission']['short35_contexts']==1790
    assert status['coadmission']['exact_cold_windows']==5640 and status['coadmission']['native_calendar_samples']==7122
    assert status['temperature_routes25']['fixed_RC3_changed'] is False
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,plain_text_identity='Entire canonical text spelling equals actual indexed Git blob; raw observed bytes and actual attributes retained separately',physical_source_inverse=physical,whole_previous_registration_body_inverse=True,source_or_HEAD_projected=False)



def guard_previous_source():
 source();proof=data_source();parent_admission(proof);sources(proof);official_custody(proof);return True


def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True


def strip_current_evidence(text):
 from implicit_ria12_means_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


def verify():
 current=source();proof=data_source();parent=parent_admission(proof);prior=sources(proof);official=official_custody(proof)
 existing=[old_native(proof,platform) for platform in ['Windows','Ubuntu']]
 local=windows_science(proof);portable=portable_science(proof)
 for result in [local,portable]:
  assert result['physically_executed_contexts']==result['actually_new_contexts']==80
  assert result['primary_days']==2800 and result['exact_cold_windows']==240
  assert result['compiled_native_refusals']==2304 and result['native_own_positives']==result['public_transactions']==80
 return dict(status='BOUNDED_ORIGINAL_CONSTANT_ANALYTICAL_RIA_TEMPERATURE_CURRENT_SOURCE_RAW_NATIVE_TRANSACTION_AND_INHERITED_ADMISSION_PASS',actual_current_source=current,inherited_actual_canonical=parent,actual_default_and_new_source_preservation=prior,actual_existing_numeric_native_preservation=existing,original_failed_and_successful_CI=official,Windows=local,Ubuntu=portable,actually_new_contexts=160,primary_days=5600,exact_cold_windows=480,native_own_positives=160,compiled_native_refusals=4608,public_transactions=160,coadmitted_contexts=1900,coadmitted_short35_contexts=1790,coadmitted_exact_cold_windows=5640,existing_native_calendar_samples=7122,actual_physical_equations_changed=False,new_physical_state_or_codec=False,original_default_temperature_c=12,actual_pressure_or_input_dates_normalized=False,mass_or_nonlinear_limits_relaxed=False,thermal_global_water_limit_invented=False,old_source_BUILD_or_input_fields_rebound=False,original_failures_relabelled=False,automatic_fallback=False,coefficient_or_Szymkiewicz_or_tillage_inputs_invented=False,canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2))
