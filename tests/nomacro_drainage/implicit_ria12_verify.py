"""Own bounded implicit RIA12 and retain actual admitted M19 without replays."""
from contextlib import ExitStack
import hashlib,json,re
from decimal import Decimal,localcontext
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_ria12_source_inverse import R,PARENT,git,audit as inverse
from implicit_ria12_archive_science import audit as science,PRODUCER,source_capture
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files,materialized
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text

SEALED='95cdee441412b433ece27c432939cb5ebd49be24'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/implicit_ria12_verify.py'
SHA=lambda b:hashlib.sha256(b).hexdigest()
COMPONENT_PRODUCER='dc9e9e5bea1c371383fc219114d8f942c1b3677e'
COMPONENT_ARTIFACTS={'O0':'1e39cf08f3ce4fefbec4bbc0b6b068d0cb5a239f8e98e84ca064ee2ef0787e08','O2':'7d5697b73915d95d833daa3d3ad70806c62fc12e1dda924be792e007369c7ffa'}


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


def parent_admission():
    data=data_source();name='HISTORICAL_TABULAR_IMPLICIT_STATE19_MERGE_RECEIPT_V1.json';raw=(data/name).read_bytes()
    assert raw==git('show','7627a305b4:'+PREFIX+name)
    receipt=json.loads(raw);assert receipt['actual_merge']==PARENT and receipt['canonical_admission'] is True
    assert receipt['coadmission']['contexts']==1084 and receipt['coadmission']['exact_cold_windows']==3192
    assert git('rev-parse',PARENT+'^{tree}').decode().strip()==receipt['whole_tree']
    assert git('show','-s','--format=%P',PARENT).decode().split()==receipt['ordered_parents']
    with ExitStack() as stack:
        store=Archive(data,'HISTORICAL_TABULAR_IMPLICIT_STATE19_ADMISSION_RAW_V1',stack)
        assert store.record['sha256']==receipt['admission_archive']['sha256']=='5e439f828d3e627bbf35a28b4d9f849e1eca12443be70a0496ad3deb3448da85'
        for role in ['PUBLIC','PUBLICATION']:
            stem='observations/HISTORICAL_TABULAR_IMPLICIT_STATE19_ACTUAL_MERGE1_'+role+'_V1'
            q=json.loads(store.get(stem+'.json'));assert q['returncode']==0 and q['error'] is None and q['before']==q['after']
            assert q['before']['head']==PARENT and q['before']['tree']==receipt['whole_tree'] and q['before']['status']==''
            assert q['before']['sparse']==['/*','!/integration/**/*.zip','!/integration/**/*.zip.part*'] and len(q['before']['original_project_files'])==56
            assert not store.get(stem+'.stderr.txt')
            for ext,item in receipt['actual_public_observations'][stem.split('/',1)[1]]['streams'].items():
                value=store.get(stem+'.'+ext);assert len(value)==item['bytes'] and SHA(value)==item['sha256']
    return dict(admitted_parent=PARENT,inherited_admitted_contexts=1084,inherited_exact_cold_windows=3192,actual_public_and_ordinary_publication_commands_passed=True,scientific_producer_identities_rebound=False,model_periods_replayed=0)


def custody():
    with ExitStack() as stack:
        store=Archive(data_source(),'IMPLICIT_RIA12_STATE20_ORIGINAL_PORTABLE_CI_RAW_V1',stack)
        assert store.record['sha256']=='c7682a2be1175a1f25d775815111b38f27daefb9cf12d85e90ff73805ffd6002'
        stem='IMPLICIT_RIA12_STATE20_ORIGINAL_PORTABLE_CI'
        q=json.loads(store.get(stem+'_CUSTODY_V1.json'));assert q['actual_producer']==PRODUCER and q['run']==46428502348
        assert len(q['logs'])==len(q['artifacts'])==2
        run=json.loads(store.get(stem+'_RUN_ORIGINAL_API_V1.json'));assert run['head_sha']==PRODUCER and run['conclusion']=='success'
        for item in q['logs']:
            raw=store.get(item['log']);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256'] and item['actual_producer']==PRODUCER
        return dict(original_successful_run=q['run'],actual_scientific_producer=PRODUCER,original_logs=2,original_bytes_normalized=False)


def preservation():
    with ExitStack() as stack:
        store=Archive(data_source(),'IMPLICIT_RIA12_STATE20_UNSELECTED_EMISSIONS_RAW_V1',stack)
        assert store.record['sha256']=='5cb218038b36b7c3eb11d05c737ba4c1d07f4988d6dac12c5671e888d81c6bed'
        prefix='observations/IMPLICIT_RIA12_STATE20_'
        proof=json.loads(store.get(prefix+'UNSELECTED_SOURCE_PRESERVATION_V1.json'))
        assert proof['status']=='TWELVE_ACTUAL_CURRENT_GENERATED_FORTRAN_AND_SDK_CLOSURES_EXACT_TO_REAL_CANONICAL_M19'
        assert proof['admitted_parent']==PARENT and proof['actual_current_source']==PRODUCER
        assert proof['compiler_executions']==proof['model_executions']==0 and proof['HEAD_or_source_namespaces_projected'] is False
        old=json.loads(store.get(prefix+'M19_ACTUAL_UNSELECTED_EMISSIONS_V1.json'));new=json.loads(store.get(prefix+'CURRENT_ACTUAL_UNSELECTED_EMISSIONS_V1.json'))
        assert old['actual_head']==PARENT and new['actual_head']==PRODUCER and len(old['contexts'])==len(new['contexts'])==12
        for a,b in zip(old['contexts'],new['contexts']):
            for key in ['family','case','optimization','inputs']:assert a[key]==b[key]
            for key in ['generated','donor_flags','donor_modules','ttutil_modules','ttutil_library','unchanged_donor_objects','implicit_tabular_witness_selected']:assert a['actual_emission'][key]==b['actual_emission'][key]
            suffix=a['family']+'/'+a['case']+'/'+a['optimization']+'/'
            for name,digest in a['actual_emission']['generated'].items():
                before=store.get('actual-emissions/M19/'+suffix+name);after=store.get('actual-emissions/CURRENT/'+suffix+name)
                assert before==after and SHA(before)==digest
        assert not git('diff','--name-only',PRODUCER,'HEAD','--','app','src','tools','reference')
        return dict(actual_prior_source=PARENT,actual_current_emission_source=PRODUCER,exact_entire_generated_Fortran_and_SDK_contexts=12,compiler_executions=0,model_executions=0)


def components():
    from implicit_ria12_state import source as corrected_source
    reports=[]
    with ExitStack() as stack:
        official=Archive(data_source(),'IMPLICIT_RIA12_STATE20_COMPONENT_ORIGINAL_CI_RAW_V2',stack)
        assert official.record['sha256']=='d796036050a151ba3d6e6e44f280c763017d8142d5b66d3ed375d1bffc67612b'
        stem='IMPLICIT_RIA12_STATE20_COMPONENT_ORIGINAL_CI_V2'
        custody=json.loads(official.get(stem+'_CUSTODY_V1.json'))
        assert custody['actual_producer']==COMPONENT_PRODUCER and custody['run']==46435127359
        assert len(custody['logs'])==len(custody['artifacts'])==2
        run=json.loads(official.get(stem+'_RUN_ORIGINAL_API_V1.json'))
        assert run['head_sha']==COMPONENT_PRODUCER and run['conclusion']=='success'
        for item in custody['logs']:
            raw=official.get(item['log']);assert SHA(raw)==item['sha256'] and len(raw)==item['bytes']
        windows=Archive(data_source(),'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack)
        assert windows.record['sha256']=='65ce8a454e5355c4ebeadc0f9f6376fa901092876b79dfc11f1d9e0c5aaf550b'
        for platform in ['Windows','Ubuntu']:
            for opt in ['O0','O2']:
                store=windows if platform=='Windows' else Archive(data_source(),'IMPLICIT_RIA12_STATE20_COMPONENT_UBUNTU_'+opt+'_ORIGINAL_V2',stack)
                if platform=='Ubuntu':
                    assert store.record['sha256']==COMPONENT_ARTIFACTS[opt] and store.record['actual_scientific_producer']==COMPONENT_PRODUCER
                    source_capture(store,stack,COMPONENT_PRODUCER,'.github/workflows/nomacro-implicit-ria12-component20-ubuntu.yml')
                prefix='observations/implicit-ria12-state20-component-'+opt+'-v1' if platform=='Windows' else 'component-observation'
                compiled='compiled/closure20-implicit-ria12-component-'+opt+'-v1' if platform=='Windows' else 'component-build'
                q=json.loads(store.get(prefix+'/RESULT.json'))
                if platform=='Ubuntu':
                    assert q['actual_source']==COMPONENT_PRODUCER and q['driver_output_naming']=='SOURCE_FILENAME_PRESERVED_DISTINCT_EXECUTABLE_STEM_V2'
                    for name,digest in q['executable_sha256'].items():
                        raw=store.get(compiled+'/'+name);assert raw.startswith(b'\x7fELF') and SHA(raw)==digest
                assert q['status']=='ACTUAL_RIA12_LIQUID_DERIVATIVE_COMPONENT_PASS_NOT_RUNTIME_QUALIFIED'
                assert q['queries']==430 and q['actual_original_function_comparisons']==830 and q['original_whole_module_inverse']
                assert q['derivative_component_relative_limit']=='2e-9' and Decimal(q['maximum_relative_error'])<=Decimal('2e-9')
                original=store.get(compiled+'/original_MOD_RIA.f90');corrected=store.get(compiled+'/MOD_RIA.f90')
                assert SHA(original)==q['original_RIA_raw_sha256'] and SHA(corrected)==q['corrected_RIA_raw_sha256']
                assert corrected_source(original,'MOD_RIA.f90')==corrected
                assert store.get(prefix+'/corrected-original-functions.stdout')==store.get(prefix+'/actual-original-functions.stdout')
                assert store.get(compiled+'/corrected-parameters.bin')==store.get(compiled+'/original-parameters.bin')
                for item in q['compiler']+q['native']:assert item['returncode']==0
                for name,digest in q['driver_raw_sha256'].items():
                    raw=store.get(compiled+'/'+name);assert SHA(raw)==digest
                    declared=git('show',q['actual_source']+':tests/nomacro_drainage/'+name)
                    assert raw in (declared,declared.replace(b'\n',b'\r\n'))
                lines=[line.split() for line in store.get(prefix+'/corrected-derivative.stdout').decode().splitlines() if line.startswith('ACTUAL_RIA12_DERIVATIVE ')]
                assert len(lines)==430
                with localcontext() as context:
                    context.prec=80
                    for row in lines:
                        branch,before,after=map(int,row[2:5]);values=list(map(Decimal,row[5:]));assert all(v.is_finite() for v in values)
                        h,k,d,fd,fd2,delta,error,maximum=values
                        if branch==0:assert d==0
                        if branch==before==after:
                            measured=abs(d-fd2)/max(abs(d),abs(fd2),Decimal('1e-70'))
                            assert measured<=Decimal('2e-9') and 0<=error<=Decimal('2e-9')
                reports.append(dict(platform=platform,optimization=opt,actual_source=q['actual_source'],actual_liquid_derivative_queries=430,actual_original_function_samples_exact=830,max_relative_error=q['maximum_relative_error'],original_parameters_and_retention_capacity_K_exact=True))
    return dict(status='FOUR_REAL_RIA12_COMPONENT_ORIGINAL_SOURCE_AND_FD_CONTROLS_PASS',contexts=reports,compiler_executions=0,model_executions=0)


def guard_previous_source():
    source();parent_admission();custody();preservation();return True


def publication_dependencies_unchanged():return guard_previous_source()


def strip_current_evidence(text):
    from implicit_tabular_verify import strip_current_evidence as previous_strip
    return previous_strip(text)


def verify():
    current=source();parent=parent_admission();logs=custody();prior=preservation();revision=current['actual_head']
    local=science(revision,'Windows');portable=science(revision,'Ubuntu');component=components()
    assert local['primary_days']==portable['primary_days']==280 and local['exact_cold_windows']==portable['exact_cold_windows']==24
    return dict(status='BOUNDED_ORIGINAL_IMPLICIT_RIA12_SOURCE_RAW_NATIVE_TRANSACTION_AND_INHERITED_ADMISSION_PASS',actual_current_source=current,inherited_actual_canonical=parent,actual_original_portable_CI_custody=logs,actual_prior_source_emissions=prior,actual_constitutive_components=component,Windows=local,Ubuntu=portable,new_contexts=16,new_primary_days=560,new_exact_cold_windows=48,coadmitted_contexts=1100,coadmitted_exact_cold_windows=3240,qualified_scope='All12 Mean1 primary6 drainage1 water/CDE original numerical heat with optional Snow, inactive HeatOn/VaporCond, unchanged original2002Jan1..Feb4 period',B1_snapshot_admission_claimed=False,old_BUILD_or_scientific_identities_rebound=False,canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2))
