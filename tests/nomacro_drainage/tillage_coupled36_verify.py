"""Current coupled tillage water/native component owner; genuine prior science keeps its identity."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from tillage_coupled36_parent_admission import parent_admission
from original_tillage_coupled36_portable_archive_audit import audit as coupled_science
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
SEALED='ee59228598fc53ef500b0722c5b4bcba8ef9b43f'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/tillage_coupled36_verify.py'
PARENT='849ed71815766193839f91cfb3fc3fcda0cf46d2'
WINDOWS='f22a4d540669d94694f1f251ec0ca606c43d2c1f'
UBUNTU='9eb2ab4bdb3710abe235a2e4a674fcfb83ff6b16'
REFERENCE='reference/swap-4.3.1/patches/NOMACRO-TILLAGE-WATER-01/'
ROUTE='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
AUDIT_SOURCE='72293bc0e42b11c743db2cff28b04c3acacea299'
AUDITS=['tests/nomacro_drainage/original_tillage_coupled36_portable_archive_audit.py',
 'tests/nomacro_drainage/original_tillage_coupled36_archive_audit.py',
 'tests/nomacro_drainage/original_tillage_water_archive_audit.py',
 'tests/nomacro_drainage/tillage_coupled36_parent_admission.py',
 PREFIX+'TILLAGE_COUPLED36_FOUR_WAY_INDEPENDENT_V3.json']
EXPECTED={
 'TILLAGE_COUPLED36_COMPONENT_DISCOVERY_WINDOWS_RAW_V1':('3f3cac9fb5faa38c2959e255fff124ce49df3bbd154a33d4c02032904d7532b2','73c83ed90180e2f333e26bf41e25fe05abf58a0b6c7339e7e52b5fc25c1a0443'),
 'TILLAGE_COUPLED36_STATE_WINDOWS_RAW_V1':('20dd64c9dd3fc0f5b7405a6c20bb0a0d3cc91a2af49742e2945268f4d9a5999d','2e345da067d9113793882a6c3f49f903ad074585c7b7f799f9e19c54f3b3bc8c'),
 'ORIGINAL_TILLAGE_COUPLED36_UBUNTU_O0_ORIGINAL_V1':('1125420a0e5113126d160a8eabbf6731d76c6ebdd0e2e30b604473b656f68b03','322d7c327b4bcf62def8c0dced095dbc43e5308059a4bf085f247ee92015d168'),
 'ORIGINAL_TILLAGE_COUPLED36_UBUNTU_O2_ORIGINAL_V1':('6e258ee797bd4a0d7bdced8b65778142f610d795bca83927eae55bdc8043b2c9','f70d5b8ad4a5b13985062b0395cd52f43869c26ff805d88c4de661e348c357c3'),
 'TILLAGE_COUPLED36_INDEPENDENT_CI_AND_STORAGE_RAW_V1':('1d1c91d786e3db5c7d889b6e1993cd5520f0fdce4f0d622c00f8d7e5701de6c3','d52434746800b61fff09f7c9a248c6ac3e14b0973130d508de2894c9f09d69b4')}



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
    apps=['app/hybrid_water/original_tillage_coupled_checkpoint.py','app/hybrid_water/original_tillage_water_reference.py']
    expected=sorted(['A\t'+p for p in apps]+['A\t'+REFERENCE+n for n in ['README.md','manifest.json','reference-tillage.f90']])
    assert git('diff','--name-status',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines()==expected
    for app in apps:assert git('show','HEAD:'+app)==git('show',WINDOWS+':'+app)==git('show',UBUNTU+':'+app),'Changed qualified coupled implementation: '+app
    for path in AUDITS:assert git('show','HEAD:'+path)==git('show',AUDIT_SOURCE+':'+path),'Changed qualified independent reader or result: '+path
    for name in ['original_tillage_coupled36_discovery.py','original_tillage_coupled36_state_probe.py','original_tillage_coupled36_source_capsule.py']:
        path='tests/nomacro_drainage/'+name
        assert git('show','HEAD:'+path)==git('show',UBUNTU+':'+path),'Changed actual portable controller: '+path
    path='.github/workflows/nomacro-tillage-coupled36-component.yml';assert git('show','HEAD:'+path)==git('show',UBUNTU+':'+path)
    observed={}
    for name in ['README.md','manifest.json','reference-tillage.f90']:
        path=REFERENCE+name;raw=git('show','HEAD:'+path)
        assert raw==git('show',WINDOWS+':'+path)==git('show',UBUNTU+':'+path);observed[path]=SHA(raw)
    assert observed[REFERENCE+'reference-tillage.f90']=='6b0a303eecf1581b7a8c5e9aa68e338949966f314a75bf7dcb796acecd1bda91'
    manifest=json.loads(git('show','HEAD:'+REFERENCE+'manifest.json'))
    assert manifest['original_source_sha256']=='731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'
    assert manifest['matching35_reference_sha256']=='4341b1c364ae7ba03e7362d118b136bcc1669c2f19c8ba2609e435983d251ab0'
    assert manifest['water_reference_sha256']==observed[REFERENCE+'reference-tillage.f90']
    assert manifest['active_SWTILL_admitted'] is manifest['physical_field_or_management_trajectory_qualified'] is manifest['kernel_global_B1_changed'] is False
    attrs=(REFERENCE+'reference-tillage.f90 -text\n').encode()
    for name in ['TILLAGE_MATCHING35_MERGE_RECEIPT_V1.json','TILLAGE_MATCHING35_ADMISSION_RAW_V1.json']:attrs+=(PREFIX+name+' -text\n').encode()
    assert git('show','HEAD:.gitattributes')==git('show',PARENT+':.gitattributes')+attrs
    for name in ['STATUS.json','GAP_MATRIX.json']:
        old=json.loads(git('show',PARENT+':'+PREFIX+name));now=json.loads(git('show','HEAD:'+PREFIX+name));key='tillage_matching35'
        assert set(now)==set(old)|{'tillage_coupled36'}
        for field in old:
            if field!=key:assert now[field]==old[field],'Changed unrelated old status metadata: '+field
        for field in old[key]:
            if field not in {'status','next','canonical_admission'}:assert now[key][field]==old[key][field]
        assert set(now[key])-set(old[key])=={'actual_merge','actual_admission_data','receipt'}
        assert now[key]['canonical_admission'] is True and now[key]['actual_merge']==PARENT and now[key]['actual_admission_data']=='3d4b0e9ea4dcc5e0256d5bc56fd203f31636c0f6'
        assert now['tillage_coupled36']['active_SWTILL_input_admitted'] is False and now['tillage_coupled36']['canonical_admission'] is False
    return dict(status='LITERAL_PREVIOUS_DEPENDENCY_BLOBS_PLUS_QUALIFIED_COUPLED_COMPONENT_SOURCE_PASS',actual_parent=PARENT,previous_dependency_blobs_literal=literal,only_changed_previous_paths=changed,actual_qualified_new_factory_sha256={p:SHA(git('show','HEAD:'+p)) for p in apps},literal_explicit_reference=observed,qualified_independent_reader_source=AUDIT_SOURCE,previous_kernel_runtime_inputs_raw_archives_and_science_code_unchanged=True,active_SWTILL_input_admission_changed=False,old_SOURCE_or_HEAD_projected=False)


def validate_raw(proof):
    for stem,(digest,manifest_digest) in EXPECTED.items():
        raw=(proof/(stem+'.json')).read_bytes();assert SHA(raw)==manifest_digest,'Changed accepted component manifest: '+stem
        q=json.loads(raw);assert q['sha256']==digest and len(q['parts'])==1
        item=q['parts'][0];assert item['file']==stem+'.zip' and item['sha256']==digest
        body=(proof/item['file']).read_bytes();assert len(body)==q['bytes']==item['bytes'] and SHA(body)==digest,'Changed accepted component raw bytes: '+stem


def stable(value):
    if isinstance(value,dict):return {k:stable(v) for k,v in value.items() if k not in {'read_only_audit_seconds','actual_verifier_source_sha256'}}
    if isinstance(value,list):return [stable(v) for v in value]
    return value


def science(proof,parent):
    validate_raw(proof)
    current=coupled_science()
    archived=json.loads((proof/'TILLAGE_COUPLED36_FOUR_WAY_INDEPENDENT_V3.json').read_bytes())
    assert stable(current)==stable(archived),'Changed independent coupled component result'
    assert current['actual_fresh_native_cold_contexts_all_platforms']==24 and current['actual_native_refusals_all_platforms']==264 and current['actual_restore_refusals_all_platforms']==192
    assert current['actual_reference_water_contexts_all_platforms']==12 and parent['actual_parent_public_science_source']==PARENT
    return dict(coupled_water_and_native_component=current,inherited_actual_parent_science=dict(actual_source=PARENT,basis='LITERAL_PREVIOUS_DEPENDENCY_GIT_BLOBS_AND_GENUINE_ACTUAL_PARENT_PUBLIC_ADMISSION',actual_original_report=parent['inherited_parent_science']),physical_tillage_or_host_composition_qualified=False,unchanged_qualified_model_periods_repeated=0)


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
    new=b' import tillage_coupled36_verify as closed_owner\n';old=b' import tillage_matching35_verify as closed_owner\n'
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
 from tillage_matching35_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


def verify():
 current=source();proof=data_source();validate_raw(proof);parent=parent_admission(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_CONSERVATIVE_TILLAGE_WATER_COUPLED_NATIVE_ROLLBACK_AND_ACTUAL_PARENT_ADMISSION_PASS',
  actual_current_source=current,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,
  inherited_default_contexts=1988,corrected_reference_contexts=12,actual_reference_water_contexts=12,
  actual_coupled_fresh_cold_contexts=24,actual_coupled_native_refusals=264,actual_coupled_restore_refusals=192,
  actual_reference_physical_model_days=0,active_tillage_or_host_physical_composition_qualified=False,
  old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,
  named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',
  canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
