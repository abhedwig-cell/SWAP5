"""Current61 source owner: bounded constituent science and genuine60 admission."""
import hashlib,json,re,subprocess,sys
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_constituents61_parent_admission import parent_admission
from mean7_constituents61_source_inheritance import PROGRAM_FILES,verify_record
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/';SELF='tests/nomacro_drainage/mean7_constituents61_verify.py'
PARENT='a7487e29266cdd93a50072e6e973a428eb6c5f59'
QUALIFIED_DATA='6f48e0d645d3f958e959aa8a98370b614b503ee6'
METHOD_SOURCE='466d0d9e1a146819355edf8bc3c9fd94817374de'
RECEIPT_SHA256='fe034cdeedfdd98ed0f6cfa7306a7da8b97113193ff9b9ce71a94aef76e1eb40'
SCIENCE_ARCHIVE='SWKMEAN61_QUALIFIED_INDEPENDENT_SCIENCE_METHODS_PARENT_AND_OBSERVER_FAILURE_CUSTODY_RAW_V10'
SCIENCE_SHA256='445bb0399569183ecee8ddac10d6a4fd07a1b13e0a5dd2e3323da2bc4414ab0c'
WINDOWS_SOURCE_ARCHIVE='SWKMEAN61_WINDOWS_ORIGINAL_NATIVE_THETA_CONSTITUTIVE_WITNESSES_CURRENT_SOURCE_AND_INDEPENDENT_READERS_RAW_V9'
SEALED='76922e68133c0fa782808132b391f8b3dd2fe621'
SHA=lambda b:hashlib.sha256(b).hexdigest();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def inherited_tree():
    before,now=tree(PARENT),tree('HEAD');assert before.keys()<=now.keys()
    allowed=PROGRAM_FILES|{'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json',
             'docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
    for path in before:
        if path not in allowed:assert now[path]==before[path],'Changed inherited admitted dependency: '+path


def inheritance(a):
    record=json.loads(a.get('original-records/SWKMEAN61_FINAL_PRODUCTION_SOURCE_INVERSES_V1.json'));assert verify_record(record)
    raw=a.get('original-records/SWKMEAN61_FINAL_CANDIDATE_ORIGINAL_AND_PRIOR60_SOURCE_CONTRACT_V1.json');q=json.loads(raw)
    assert q['status']=='SIX_MEAN7_CONSTITUENT_SOURCE_NATIVE_INVERSES_AND_TWO_ACTUAL_WATER60_COMPLETE_GENERATED_PROVIDER_CONTRACTS_PASS'
    assert q['actual_parent']==PARENT and len(q['contexts'])==6 and len(q['prior60_contexts'])==2
    assert q['compiler_executions']==q['model_executions']==q['excluded_tillage9_model_selections']==0
    assert not q['new_CDE_AGE_native_flux_state_or_reaction_qualification_inherited'] and not q['old_SOURCE_BUILD_or_HEAD_rebound']
    assert q['admitted_water60_decoder_and_native_generator_Git_blobs_unchanged'] and q['original_interpolation_and_reader_procedures_unchanged']
    assert not git('diff','--name-only',q['actual_candidate'],'HEAD','--','app','src','tools','reference')
    emitted=json.loads(a.get('original-records/SWKMEAN61_FINAL_CANDIDATE_SOURCE_INTERFACES_V1.json'))
    assert emitted['actual_source']==q['actual_candidate'] and len(emitted['contexts'])==6 and not emitted['blocked_calls']
    assert emitted['compiler_executions']==emitted['model_executions']==0
    manifest=json.loads((data_source()/(WINDOWS_SOURCE_ARCHIVE+'.json')).read_bytes());members=manifest['members']
    for i,(current,item) in enumerate(zip(emitted['contexts'],q['contexts'])):
        assert current['name']==item['name'] and item['whole_original_numeric_module_inverse_exact'] and item['whole_original_constituent_native_parent_inverse_exact']
        emission=current['emission'];assert emission['actual_head']==emitted['actual_source'] and emission['compiler_executions']==emission['model_executions']==0
        for name,pin in emission['generated'].items():assert members['actual-final-candidate-source-interfaces/c'+str(i)+'/'+name]['sha256']==pin
    for item in q['prior60_contexts']:
        assert item['actual_admitted_data']=='634bcc90edcf2105726a8acd9729fe878a8fee44'
        assert item['complete_generated_source_and_provider_object_module_and_numerical_flag_bytes_exact'] and item['original_BUILD_not_rebound']
    return record


def source():
    head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
    assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source61 anchor not sealed'
    current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys();inherited_tree()
    with ExitStack() as stack:
        a=Archive(data_source(),SCIENCE_ARCHIVE,stack);physical=inheritance(a)
    tracked=tracked_working_files();pending=[];observed=0;present,metadata=working_metadata(R,tracked)
    for path,(mode,kind,digest) in current.items():
        assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
        if path!=SELF:assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
        if not present[path]:continue
        raw=(R/path).read_bytes()
        if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,SHA(raw)))
        observed+=1
    pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
    after,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('cat-file','blob','HEAD:'+SELF));before,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('cat-file','blob',SEALED+':'+SELF))
    assert n==m==1 and after==before,'Changed current source-owner body'
    attrs,attribute_commands=source_attributes(R,[p for p,_,_ in pending]);unusual=[]
    for path,digest,original in pending:
        raw=(R/path).read_bytes();assert SHA(raw)==original
        if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
    eols,commands=actual_eol_inventory([p for p,_,_ in unusual])
    for path,digest,original in unusual:
        raw=(R/path).read_bytes();assert SHA(raw)==original;original_git_payload(raw,path,digest,eols)
    route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py';actual,prior=git('cat-file','blob','HEAD:'+route),git('cat-file','blob',PARENT+':'+route)
    new=b' import mean7_constituents61_verify as closed_owner\n';old=b' import mean7_table60_verify as closed_owner\n'
    assert actual.count(new)==4 and actual.replace(new,old)==prior
    status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
    assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,
                actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)


def validate_raw(proof):
    raw=(proof/'SWKMEAN61_QUALIFICATION_RECEIPT_V1.json').read_bytes();assert SHA(raw)==RECEIPT_SHA256
    assert raw==git('cat-file','blob',QUALIFIED_DATA+':'+PREFIX+'SWKMEAN61_QUALIFICATION_RECEIPT_V1.json')
    q=json.loads(raw);current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);checked=0
    assert len(q['qualified_raw_records'])==15
    for stem,pin in q['qualified_raw_records'].items():
        body=(proof/(stem+'.json')).read_bytes();v=json.loads(body)
        assert SHA(body)==pin['manifest_sha256'] and v['sha256']==pin['sha256'] and v['parts']==pin['parts']
        for path in [PREFIX+stem+'.json']+[PREFIX+p['file'] for p in v['parts']]:
            assert current[path]==qualified[path],'Changed actually qualified constituent61 raw Git object: '+path;checked+=1
    for path in [PREFIX+SCIENCE_ARCHIVE+'.json',PREFIX+SCIENCE_ARCHIVE+'.zip']:
        assert current[path]==qualified[path],'Changed actual independent science methods/custody: '+path
    return dict(actual_qualified_data=QUALIFIED_DATA,actual_archives=16,actual_manifest_and_part_Git_objects_checked=checked+2,original_SHA256_and_failure_roles_retained=True)


def science(proof,parent):
    raw=(proof/'SWKMEAN61_QUALIFICATION_RECEIPT_V1.json').read_bytes();q=json.loads(raw);assert SHA(raw)==RECEIPT_SHA256
    assert q['status']=='SELECTED_ORIGINAL_MEAN7_CDE_AGE_SIX_CONTEXTS_FOUR_HOSTS_QUALIFIED_CANONICAL_ADMISSION_PENDING'
    assert q['actual_science_checkpoint_source']==METHOD_SOURCE and q['actual_parent_canonical']==parent['actual_parent']==PARENT
    assert tuple(q[k] for k in ('current_contexts','current_primary_days','exact_full_native_and_original_user_output_cold_windows','compiled_footer_and_cache_refusals','genuine_footer_and_cache_controls','public_early_refusals','public_endpoints','public_one_day_physical_trials_separate','numeric_A_queries','numeric_A_exact_parameter_node_bits','native_pointwise_nodes'))==(24,96,24,896,64,896,192,96,80400,79320,2448)
    from decimal import Decimal
    for key in ('maximum_daily_water_cm','maximum_every_prefix_water_cm','maximum_daily_CDE_mg_cm2','maximum_every_prefix_CDE_mg_cm2','maximum_native_pointwise_CDE_integrated_absolute_error_mg_cm2'):
        assert Decimal(q[key])<=Decimal('1e-10')
    assert q['original_noheat_decomposition']=='INACTIVE_ORIGINAL_FTEMP_ZERO_NOT_ACTIVE_DECAY_EVIDENCE'
    assert q['excluded_tillage9_model_or_negative_selections']==0 and q['mean7_original_implicit_forbidden'] and not q['canonical_admission']
    assert q['original_all_failure_roles_retained'] and q['independent_reader_errors_and_metadata_recoveries_retained']
    assert not q['physics_or_numeric_acceptance_limits_relaxed'] and not q['old_SOURCE_BUILD_checkpoint_or_failure_roles_rewritten']
    reports={}
    with ExitStack() as stack:
        a=Archive(proof,SCIENCE_ARCHIVE,stack);assert a.record['sha256']==SCIENCE_SHA256
        assert a.get('original-records/SWKMEAN61_QUALIFICATION_RECEIPT_V1.json')==raw
        for name in a.names:a.get(name)
        for name,pin in q['independent_reports_sha256'].items():
            body=a.get('original-records/'+name);assert SHA(body)==pin;reports[name]=json.loads(body)
        host=reports['SWKMEAN61_FOUR_HOST_INDEPENDENT_GIT_SCIENCE_V1.json']
        assert host['status']=='FOUR_HOST_TWENTY_FOUR_ORIGINAL_GIT_CONTEXTS_INDEPENDENT_NATIVE_STOCK_LEDGER_COLD_REFUSAL_AND_PUBLIC_PASS_NOT_ADMITTED'
        assert {(v['host'],v['optimization']) for v in host['contexts']}=={('Windows','O0'),('Windows','O2'),('Ubuntu','O0'),('Ubuntu','O2')}
        assert sum(len(v['contexts']) for v in host['contexts'])==24
        module=reports['SWKMEAN61_FOUR_HOST_INDEPENDENT_GIT_MODULE_A_AND_FRONTEND_V4.json'];assert module['status']=='FOUR_HOST_INDEPENDENT_ORIGINAL_NUMERIC_REAL_CDE_AND_AGE_MODULE_A_AND_FRONTEND_GIT_READ_PASS'
        for name in ('SWKMEAN61_WINDOWS_INDEPENDENT_NATIVE_NODE_LAW_GIT_READ_V1.json','SWKMEAN61_INDEPENDENT_NATIVE_LAWS_AND_ORIGINAL_FAILURE_ROLES_V3.json'):
            assert 'PASS' in reports[name]['status'] and len(reports[name]['contexts'])==12
        for path,pin in q['actual_method_Git_sha256'].items():assert SHA(git('cat-file','blob','HEAD:'+path))==pin,'Changed actually qualified61 method: '+path
    return dict(qualification_receipt=q,independent_reports_checked=len(reports),prior_actual_canonical=PARENT,old_frozen_owner_executed=False,compiler_executions=0,model_executions=0)


def inherited_parent(proof):
    admission='634bcc90edcf2105726a8acd9729fe878a8fee44';raw=(proof/'SWKMEAN60_MERGE_RECEIPT_V1.json').read_bytes()
    assert SHA(raw)=='d91f75bfd60f5e1a4a777f2f0d2881eec2e66208f3808f693f9855738edf7a59'
    assert raw==git('cat-file','blob',admission+':'+PREFIX+'SWKMEAN60_MERGE_RECEIPT_V1.json'),'Changed actual inherited60 admission receipt'
    q=json.loads(raw);current,accepted=tree(proof.revision),tree(admission)
    stems=set(q['qualified_raw_records'])|{'SWKMEAN60_ADMISSION_RAW_V1','SWKMEAN60_ACTUAL_CANDIDATE_AND_FOUR_GENUINE_NEGATIVE_CONTROLS_RAW_V7','SWKMEAN60_PR1853_PREMERGE_CI_CUSTODY_RAW_V1'}
    for stem in stems:
        path=PREFIX+stem+'.json';meta=json.loads(git('cat-file','blob',admission+':'+path))
        for p in [path]+[PREFIX+v['file'] for v in meta['parts']]:assert current[p]==accepted[p],'Changed inherited60 final admission custody: '+p
    return parent_admission(git('rev-parse','HEAD').decode().strip())


def verify():
    current=source();proof=data_source();raw=validate_raw(proof);parent=inherited_parent(proof);checked=science(proof,parent)
    return dict(status='BOUNDED_ORIGINAL_MEAN7_CONSTITUENT61_CURRENT_SOURCE_DUAL_HOST_NATIVE_NODE_LAWS_COLD_PUBLIC_AND_TRUE60_ADMISSION_PASS',
                actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,
                actual_primary_days=96,actual_cold_windows=24,compiled_native_control_refusals=896,compiled_genuine_controls=64,
                public_native_endpoints=192,early_public_refusals=896,CDE_constitutive_zero_day_controls=48,native_pointwise_nodes=2448,
                numeric_A_queries=80400,numeric_A_exact_parameter_bits=79320,source_only_prior_contexts_preserved=2,
                excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,
                default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',
                whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True


def publication_dependencies_unchanged():
    guard_previous_source();assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90');return True


def strip_current_evidence(text):
    from active_tillage48_verify import strip_current_evidence as previous_strip
    return previous_strip(text)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
