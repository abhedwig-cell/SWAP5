"""Current original tillage workspace owner; no active physical tillage admission."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from tillage_workspace34_parent_admission import parent_admission
from original_tillage_workspace_portable_archive_audit import audit as workspace_science
from optional_selector33_verify import science as inherited_science
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
SEALED='0000000000000000000000000000000000000000'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/tillage_workspace34_verify.py'
PARENT='ec3242c2f5b2036c6ccd20a122b6b268ccda7838'
WINDOWS='9665f990bef14faa65f04c72d9d83e78212a2f52'
UBUNTU='ffd389ffa2efb4f08d76e6475e21597c027aeb58'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
EXPECTED={'ORIGINAL_TILLAGE_WORKSPACE34_WINDOWS_RAW_V1':'b61fddf7854619e21d1f4665ecb618eed78003853ddc937cdda16f587c932c8a',
 'ORIGINAL_TILLAGE_WORKSPACE34_UBUNTU_O0_ORIGINAL_V1':'8c7103de22579b7a58df588bec7397c4ebe26a68b58ebe46be7cadf5347ac167',
 'ORIGINAL_TILLAGE_WORKSPACE34_UBUNTU_O2_ORIGINAL_V1':'420b8802f7820129887149ba263b3db2951c35092d526e205b0f57b4798ce2f3',
 'ORIGINAL_TILLAGE_WORKSPACE34_INDEPENDENT_CI_AND_STORAGE_RAW_V1':'da3c9016610b2be19cefbfc49ae430d68b1a777becea0eb1ea0eaaaec2bae616'}


def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def inverse():
    paths=['app/hybrid_water/original_tillage_initial_checkpoint.py','app/hybrid_water/original_tillage_workspace_checkpoint.py']
    assert git('diff','--name-status',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines()==['A\t'+path for path in paths]
    observed={}
    for path in paths:
        raw=git('show','HEAD:'+path);assert raw==git('show',WINDOWS+':'+path)==git('show',UBUNTU+':'+path)
        observed[path]=dict(actual_sha256=SHA(raw),actual_Windows_producer=WINDOWS,actual_Ubuntu_producer=UBUNTU)
    initial=paths[0];assert git('show','HEAD:'+initial)==git('show','637e75151e31f6b8c06efcf037be78dcf8848868:'+initial)
    attrs=b'\n# Preserve exact accepted optional-selector admission metadata bytes.\n'
    for name in ['OPTIONAL_SELECTOR33_MERGE_RECEIPT_V1.json','OPTIONAL_SELECTOR33_ADMISSION_RAW_V1.json']:attrs+=(PREFIX+name+' -text\n').encode()
    assert git('show','HEAD:.gitattributes')==git('show',PARENT+':.gitattributes')+attrs
    assert not git('diff','--name-only',PARENT,'HEAD','--','src','tools','reference')
    assert not git('diff','--name-only',PARENT,'HEAD','--','app/hybrid_water/daily_host.py','app/hybrid_water/experimental_project.py','app/hybrid_water/original_tillage_checkpoint.py')
    return dict(status='ONLY_TWO_EXPLICIT_COMPONENT_HELPERS_ADDED_EXISTING_APP_KERNEL_INPUTS_AND_DEFAULTS_LITERAL',new_helpers=observed,accepted_parent_metadata_raw_bytes_explicitly_preserved=True,active_SWTILL_input_admission_changed=False,original_physics_and_four_native_codecs_literal='INDEPENDENTLY_CHECKED_IN_ACTUAL_COMPILED_ARTIFACTS',source_or_HEAD_projected=False)


def science(proof):
    with ExitStack() as stack:
        for stem,digest in EXPECTED.items():
            store=Archive(proof,stem,stack);assert store.record['sha256']==digest,'Changed accepted workspace component archive: '+stem
            for name in store.names:store.get(name)
    current=workspace_science(proof.revision)
    assert current['actual_fresh_cold_contexts_all_platforms']==24 and current['actual_corruption_refusals_all_platforms']==192
    # Pure original-byte science reader only; never execute the old frozen source guard.
    previous=inherited_science(proof)
    return dict(original_workspace_component=current,inherited_accepted_science=previous,physical_tillage_or_host_composition_qualified=False,unchanged_qualified_model_periods_repeated=0)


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
    new=b' import tillage_workspace34_verify as closed_owner\n';old=b' import optional_selector33_verify as closed_owner\n'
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
 source();proof=data_source();parent_admission(proof);science(proof);return True


def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True


def strip_current_evidence(text):
 from optional_selector33_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


def verify():
 current=source();proof=data_source();parent=parent_admission(proof);checked=science(proof)
 return dict(status='BOUNDED_ORIGINAL_TILLAGE_WORKSPACE_BOTH_PHASES_MODELS_SOURCE_NATIVE_AND_INHERITED_ADMISSION_PASS',
  actual_current_source=current,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,
  inherited_default_contexts=1988,corrected_reference_contexts=12,actual_workspace_fresh_cold_contexts=24,actual_workspace_corruption_refusals=192,
  actual_workspace_physical_model_days=0,active_tillage_or_host_physical_composition_qualified=False,
  old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,
  functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',
  canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
