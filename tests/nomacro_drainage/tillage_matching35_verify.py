"""Current explicit matching-read reference owner; prior science keeps actual identity."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from tillage_matching35_parent_admission import parent_admission
from original_tillage_matching_reference_portable_archive_audit import audit as matching_science
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
SEALED='010b43f8b78d776e481ffcde08bfcfc8f4f992fd'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/tillage_matching35_verify.py'
PARENT='b9200802b93ff8d9bbbdf5d078c28052a11e6dff'
WINDOWS='e0e573ffc339539c3c4e40af931831af7e0c30ae'
UBUNTU='a36bf9be394e1566dd1d77e7d68598ee78aa4563'
REFERENCE='reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/'
ROUTE='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
EXPECTED={'ORIGINAL_TILLAGE_MATCHING35_WINDOWS_RAW_V1':'a0a48a0d6566d7365dc8ee77f310f517dc122e82259c5dbae86407034e95177e',
 'ORIGINAL_TILLAGE_MATCHING35_UBUNTU_O0_ORIGINAL_V1':'7d1213cfc8fcd1eef644cc6bfadca5409582bc42d29cfedc54524639974842ac',
 'ORIGINAL_TILLAGE_MATCHING35_UBUNTU_O2_ORIGINAL_V1':'f9e81c9036cb6127aad556ccf4398003a49b3b2298144a7b057b6e8b45ef0df0',
 'ORIGINAL_TILLAGE_MATCHING35_INDEPENDENT_CI_AND_STORAGE_RAW_V1':'2e605c0de63f60f0e6b915a04dd321f602083a2c166032c726dcc6c6797caf31'}


def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def inverse():
    previous,current=tree(PARENT),tree('HEAD')
    allowed={'.gitattributes',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json',ROUTE};changed=[];literal=0
    assert previous.keys()<=current.keys()
    for path in previous:
        if path in allowed:
            if previous[path]!=current[path]:changed.append(path)
        else:assert current[path]==previous[path],'Changed previously admitted dependency blob: '+path;literal+=1
    assert set(changed)==allowed
    app='app/hybrid_water/original_tillage_matching_reference.py'
    expected=['A\t'+app]+['A\t'+REFERENCE+n for n in ['README.md','manifest.json','original-tillage.f90','reference-tillage.f90']]
    assert git('diff','--name-status',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines()==expected
    assert git('show','HEAD:'+app)==git('show',WINDOWS+':'+app)==git('show',UBUNTU+':'+app)
    observed={}
    for name,digest in [('original-tillage.f90','731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'),('reference-tillage.f90','4341b1c364ae7ba03e7362d118b136bcc1669c2f19c8ba2609e435983d251ab0')]:
        path=REFERENCE+name;raw=git('show','HEAD:'+path);assert SHA(raw)==digest and raw==git('show',WINDOWS+':'+path)==git('show',UBUNTU+':'+path);observed[path]=digest
    manifest=json.loads(git('show','HEAD:'+REFERENCE+'manifest.json'))
    assert manifest['original_source_sha256']==observed[REFERENCE+'original-tillage.f90'] and manifest['reference_source_sha256']==observed[REFERENCE+'reference-tillage.f90']
    assert manifest['native_identity']==dict(initial_magic='SW5TMI01',post_magic='SW5TMP01',reference_source_header=observed[REFERENCE+'reference-tillage.f90'],old_native_envelopes_rebound=False)
    assert manifest['kernel_global_B1_or_active_input_guard_changed'] is False and manifest['active_physical_tillage_admitted'] is False
    attrs=b'\n# Preserve literal original and explicit matching-read reference bytes.\n'
    for name in ['original-tillage.f90','reference-tillage.f90']:attrs+=(REFERENCE+name+' -text\n').encode()
    attrs+=b'\n# Preserve exact accepted workspace34 admission metadata bytes.\n'
    for name in ['TILLAGE_WORKSPACE34_MERGE_RECEIPT_V1.json','TILLAGE_WORKSPACE34_ADMISSION_RAW_V1.json']:attrs+=(PREFIX+name+' -text\n').encode()
    assert git('show','HEAD:.gitattributes')==git('show',PARENT+':.gitattributes')+attrs
    for name,key in [('STATUS.json','tillage_workspace34'),('GAP_MATRIX.json','original_tillage_workspace34')]:
        old=json.loads(git('show',PARENT+':'+PREFIX+name));now=json.loads(git('show','HEAD:'+PREFIX+name))
        assert old.keys()<=now.keys() and set(now)-set(old)=={'tillage_matching35'}
        for field in old:
            if field!=key:assert now[field]==old[field],'Changed unrelated old status metadata: '+field
        for field in old[key]:
            if field not in {'status','next','canonical_admission'}:assert now[key][field]==old[key][field]
        assert now[key]['canonical_admission'] is True and now[key]['actual_merge']==PARENT and now[key]['actual_admission_data']=='604d8acd5f50345c39bc06051aa8cbf0b8683d42'
    return dict(status='LITERAL_PREVIOUS_DEPENDENCY_BLOBS_PLUS_EXPLICIT_REFERENCE_COMPONENT_SOURCE_PASS',actual_parent=PARENT,previous_dependency_blobs_literal=literal,only_changed_previous_paths=changed,actual_qualified_new_factory_sha256=SHA(git('show','HEAD:'+app)),literal_original_and_explicit_reference=observed,previous_kernel_runtime_inputs_raw_archives_and_science_code_unchanged=True,active_SWTILL_input_admission_changed=False,old_SOURCE_or_HEAD_projected=False)


def science(proof,parent):
    with ExitStack() as stack:
        for stem,digest in EXPECTED.items():
            store=Archive(proof,stem,stack);assert store.record['sha256']==digest,'Changed accepted reference component archive: '+stem
            for name in store.names:store.get(name)
    current=matching_science(proof.revision)
    assert current['actual_fresh_native_cold_contexts_all_platforms']==48 and current['actual_native_corruption_refusals_all_platforms']==384 and current['actual_foreign_reference_refusals_all_platforms']==48
    assert parent['actual_parent_public_science_source']==PARENT
    return dict(original_reference_matching_component=current,inherited_actual_parent_science=dict(actual_source=PARENT,basis='LITERAL_PREVIOUS_DEPENDENCY_GIT_BLOBS_AND_GENUINE_ACTUAL_PARENT_PUBLIC_ADMISSION',actual_original_report=parent['inherited_parent_science']),physical_tillage_or_host_composition_qualified=False,unchanged_qualified_model_periods_repeated=0)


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
    new=b' import tillage_matching35_verify as closed_owner\n';old=b' import tillage_workspace34_verify as closed_owner\n'
    assert actual.count(new)==4 and actual.replace(new,old)==prior
    assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90'),'Changed prior publication dependency'
    physical=inverse();status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
    assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED'
    assert status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
    assert status['coadmission']['contexts']==1988 and status['coadmission']['short35_contexts']==1878
    assert status['coadmission']['exact_cold_windows']==5904 and status['coadmission']['native_calendar_samples']==7122
    assert status['ria_aquifer27']['RC3_changed'] is False
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,plain_text_identity='Entire canonical text spelling equals actual indexed Git blob; raw observed bytes and actual attributes retained separately',physical_source_inverse=physical,whole_previous_registration_body_inverse=True,source_or_HEAD_projected=False)



def guard_previous_source():
 source();proof=data_source();parent=parent_admission(proof);science(proof,parent);return True


def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True


def strip_current_evidence(text):
 from tillage_workspace34_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


def verify():
 current=source();proof=data_source();parent=parent_admission(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_EXPLICIT_ORIGINAL_TILLAGE_MATCHING_REFERENCE_IEEE_NATIVE_AND_ACTUAL_PARENT_ADMISSION_PASS',
  actual_current_source=current,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,
  inherited_default_contexts=1988,corrected_reference_contexts=12,actual_reference_fresh_cold_contexts=48,actual_reference_native_corruptions=384,actual_foreign_reference_refusals=48,
  actual_reference_physical_model_days=0,active_tillage_or_host_physical_composition_qualified=False,
  old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,
  functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',
  canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
