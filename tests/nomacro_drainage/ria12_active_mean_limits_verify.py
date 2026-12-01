"""Own actual dry-mean limits, targeted science and genuine unchanged M23 admission."""
from contextlib import ExitStack
import hashlib,json,re,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_active_mean_limits_source_inverse import audit as inverse
from ria12_active_mean_limits_inherited import parent_admission
from ria12_active_mean_limits_preservation import preservation
from ria12_active_mean_limits_windows_science import audit as windows_science
from ria12_active_mean_limits_portable_science import audit as portable_science
from ria12_active_mean_limits_component_science import observe as component_science
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files,materialized
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
SEALED='3dadaf774f6d8b6feb2ed82fe63d1034acfe9c07'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/ria12_active_mean_limits_verify.py'
PRODUCER='b211e133cc657d53b13c1a2a26f25050bd425afa'
PARENT='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'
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
    new=b' import ria12_active_mean_limits_verify as closed_owner\n';old=b' import ria12_active_verify as closed_owner\n'
    assert actual.count(new)==4 and actual.replace(new,old)==prior
    physical=inverse();status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
    assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED'
    assert status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
    assert status['coadmission']['contexts']==1740 and status['coadmission']['short35_contexts']==1630
    assert status['coadmission']['exact_cold_windows']==5160 and status['coadmission']['native_calendar_samples']==7122
    assert status['hydraulic_remainder24']['RC3_changed'] is False
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,plain_text_identity='Entire canonical text spelling equals actual indexed Git blob; raw observed bytes and actual attributes retained separately',physical_source_inverse=physical,whole_previous_registration_body_inverse=True,source_or_HEAD_projected=False)


def custody():
    with ExitStack() as stack:
        store=Archive(data_source(),'HYDRAULIC24_ORIGINAL_PORTABLE_CI_RAW_V1',stack)
        assert store.record['sha256']=='f9846780aa3bf6417f7c91e73664bc20b8fbbcce94164b6591d8737b4126be50'
        stem='HYDRAULIC24_ORIGINAL_PORTABLE_CI'
        q=json.loads(store.get(stem+'_CUSTODY_V1.json'))
        assert q['status']=='ORIGINAL_PORTABLE_RUN_TWO_SUCCESS_JOBS_AND_EXACT_ARTIFACTS_RETAINED'
        assert q['actual_producer']==PRODUCER and q['run']==46561482184
        assert len(q['logs'])==len(q['artifacts'])==2
        run=json.loads(store.get(stem+'_RUN_ORIGINAL_API_V1.json'));assert run['head_sha']==PRODUCER and run['conclusion']=='success'
        jobs=json.loads(store.get(stem+'_JOBS_ORIGINAL_API_V1.json'))
        assert jobs['total_count']==len(jobs['jobs'])==2
        assert all(v['head_sha']==PRODUCER and v['conclusion']=='success' for v in jobs['jobs'])
        official=json.loads(store.get(stem+'_ARTIFACTS_ORIGINAL_API_V1.json'))['artifacts']
        assert len(official)==2
        from ria12_active_mean_limits_portable_science import EXPECTED
        for opt,(identifier,digest) in EXPECTED.items():
            item=next(v for v in official if v['name']=='hydraulic-remainder24-'+opt)
            assert item['id']==identifier and item['digest']=='sha256:'+digest and item['workflow_run']['head_sha']==PRODUCER
        for item in q['logs']:
            value=store.get(item['log']);assert len(value)==item['bytes'] and SHA(value)==item['sha256'] and item['actual_producer']==PRODUCER
        return dict(original_successful_run=q['run'],actual_scientific_producer=PRODUCER,original_successful_jobs=2,original_logs=2,original_bytes_normalized=False)


def operator_components():
    with ExitStack() as stack:
        store=Archive(data_source(),'HYDRAULIC24_SAME_PLATFORM_ORIGINAL_OPERATOR_COMPONENT_RAW_V2',stack)
        assert store.record['sha256']=='73d9a4010779bbf6a7b6f395d6f318760a3eb8f46b530c29144ca95dda128dcf'
        sdk=Archive(GitArchiveSource(R,PARENT),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
        assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e'
        return [component_science(store,'actual-components/'+opt,opt,lambda name:sdk.get('original-provider-build/'+name),sdk.get('original-PREPARED.json')) for opt in ['O0','O2']]


def guard_previous_source():
    source();parent_admission();preservation();operator_components();custody();return True


def publication_dependencies_unchanged():return guard_previous_source()


def strip_current_evidence(text):
    from implicit_ria12_means_verify import strip_current_evidence as previous_strip
    return previous_strip(text)


def verify():
    current=source();parent=parent_admission();prior=preservation();components=operator_components();official=custody()
    local=windows_science(data_source());portable=portable_science(data_source())
    for result in [local,portable]:
        assert len(result['contexts'])==result['physically_executed_contexts']==108
        assert result['affected_existing_requalified_contexts']==60 and result['actually_new_contexts']==48
        assert result['primary_days']==3780 and result['exact_cold_windows']==324
        assert result['compiled_native_refusals']==3168 and result['new_scope_compiled_native_refusals']==1416
    return dict(status='BOUNDED_ORIGINAL_ACTIVE_RIA_EXACT_ZERO_MEAN_LIMITS_CURRENT_SOURCE_RAW_NATIVE_TRANSACTION_AND_INHERITED_ADMISSION_PASS',actual_current_source=current,inherited_actual_canonical=parent,actual_default_and_active_source_preservation=prior,actual_Windows_operator_components=components,actual_original_portable_CI_custody=official,Windows=local,Ubuntu=portable,physically_executed_current_contexts=216,affected_existing_requalified_contexts=120,actually_new_contexts=96,new_scope_primary_days=3360,new_scope_exact_cold_windows=288,new_scope_native_own_positives=96,new_scope_compiled_native_refusals=2832,new_scope_public_transactions=96,physically_executed_primary_days=7560,physically_executed_exact_cold_windows=648,coadmitted_contexts=1740,coadmitted_short35_contexts=1630,coadmitted_exact_cold_windows=5160,existing_native_calendar_samples=7122,unchanged_original_mean2_contexts_inherited_without_model_replay=120,qualified_scope='Thirty affected original mean6 cases requalified and24 selected new representative mean1/3/4/5 cases, each on Windows/Ubuntu O0/O2. Six representatives per new mean span two original NoHeat drainage/bottom inputs and four original thermal/Snow water/CDE inputs with all active HeatOn/VaporCond modes. Existing event closure is predeclared for implicit Snow/CDE. All original35 dates, other input bytes and family-specific criteria retained.',declared_numerical_correction='NOMACRO-RIA12-EXACT-ZERO-MEAN-LIMITS-01',positive_K_expressions_and_multiplication_order_unchanged=True,undefined_nonzero_bare_geometric_tangent_still_refused=True,actual_K_or_pressure_state_or_inputs_normalized=False,original_legacy_PASS_failure_and_technical_roles_preserved=True,automatic_fallback=False,thermal_global_water_limit_not_invented=True,old_BUILD_or_scientific_identities_rebound=False,new_physical_state_or_codec=False,coefficient_or_Szymkiewicz_table_inputs_invented=False,canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2))
