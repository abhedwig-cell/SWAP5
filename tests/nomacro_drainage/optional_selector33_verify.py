"""Current SWDIVIDE owner: actual source, original compiled custody and parent admission."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from optional_selector33_parent_admission import parent_admission
from root_mass_reference28_archive_science import observe
from original_optional_selector33_portable_archive_audit import audit as optional_science
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
SEALED='f33fc2684725cdc4985da529e6e3ce961c2aebe7'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/optional_selector33_verify.py'
PARENT='63a6b5741dbd9ddb551025f4aceedfa32794f131'
EMITTED='f8313cb5ace9c4a4b0bd81b871582df57f79a407'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

EXPECTED={'OPTIONAL_SELECTOR33_CURRENT_ISOLATED_SOURCE_RAW_V1': '59fefe246497f963db568335a537aeaa06c87006b95961ea48553e9f712e8bb2', 'ORIGINAL_OPTIONAL_SELECTOR33_FIRST_OUTPUT_MODE_SELECTION_FAILURE_RAW_V1': '8062f22f9df1f78c12d09bb264fefb0508a2cf6f02a5dec1126f8e2549c3118e', 'ORIGINAL_OPTIONAL_SELECTOR33_FIRST_WINDOWS_COLD_OBSERVER_FAILURE_RAW_V1': '5cfa7ee7a00bd56e815c883497a361626a0c71a2a0fc877d72440497f432dd3b', 'ORIGINAL_OPTIONAL_SELECTOR33_FOUR_VALID_SWDIVIDE_SOURCE_PAIRS_RAW_V1': '310d5813f0f3cfec1ae005e6f66fcb92aa457674133dfa17587b255c3d487fcb', 'ORIGINAL_OPTIONAL_SELECTOR33_PARTIAL_NAMED_SOURCE_AND_HOURLY_OUTPUT_MODE_FAILURE_RAW_V2': '86223e9efd152fa6be63525b4b5d085a40f2567d8a2a06cbfe79088c614f2f86', 'ORIGINAL_OPTIONAL_SELECTOR33_READBASE_MANDATORY_SWPONDMX_NEGATIVE_RAW_V1': '7c4b47816ac223b67d2fbe75a507d7325cdac8dfd6aa59921d6e3a934c54ce73', 'ORIGINAL_OPTIONAL_SELECTOR33_TTUTIL_AND_SIX_SOURCE_PAIRS_WINDOWS_RAW_V1': '914aeb3a79357c2b0e7bac10bad866758afeaf84ff092ff5844397d57a6dbe7d', 'ORIGINAL_OPTIONAL_SELECTOR33_VALID_OMITTED_SWDIVIDE_WINDOWS_RAW_V1': '58f6a24c3b9aee5666956e246b493c885b192ddc0546c51406378e154e991152', 'ORIGINAL_OPTIONAL_SELECTOR33_WINDOWS_INDEPENDENT_READER_FEEDBACK_RAW_V1': 'b7eb722443038f7d624d660182509804ab94d83a882dc34dc0ca0b7739ed5abc', 'ORIGINAL_SELECTOR33_UBUNTU_CI_INDEPENDENT_AND_STORAGE_RAW_V1': '3b2f085f8d74e23ae2b9f243cb2e6993b764ea6ccd916d2be8c47223a77c5af6', 'ORIGINAL_SELECTOR33_UBUNTU_O0_ORIGINAL_V1': 'dd189e76205172f6b52b9a91712b7f394e4a260957cbdce3eebfe77d91b81f2e', 'ORIGINAL_SELECTOR33_UBUNTU_O2_ORIGINAL_V1': '969294f00b03a13f1474639e9d765c27fa4c4c431547ba57cf13110613631ff0'}

def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def inverse():
    paths=['app/hybrid_water/experimental_project.py','app/hybrid_water/daily_host.py']
    assert set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==set(paths)
    observed={}
    for path in paths:
        old=git('show',PARENT+':'+path)
        if path.endswith('experimental_project.py'):
            needle=b'    return result\n'
            assert old.count(needle)==1
            new=old.replace(needle,b"    # Original ReadSwap and ReadMeteo both default absent SWDIVIDE to zero.\n    # SWPONDMX remains mandatory in the earlier ReadBase reader.\n    result.setdefault('SWDIVIDE', 0)\n"+needle)
        else:
            new=old
            for command in [b"                subprocess.run([*common,'-c',str(reaction)],cwd=output,check=True)\n",b'        subprocess.run([*common, "-c", str(budget_source)], cwd=output, check=True)\n']:
                assert new.count(command)==1
                indent=command[:len(command)-len(command.lstrip())]
                new=new.replace(command,indent+b'if not source_only:\n'+b'    '+command)
        assert git('show','HEAD:'+path)==new==git('show',EMITTED+':'+path),'Changed literal isolated source: '+path
        observed[path]=dict(parent_sha256=SHA(old),actual_sha256=SHA(new))
    declaration=json.loads(git('show','HEAD:'+PREFIX+'OPTIONAL_SELECTOR33_CANONICAL_SOURCE_EDITS_V1.json'))
    assert declaration['parent_canonical']==PARENT and set(declaration['production_files'])==set(paths)
    for path,item in declaration['production_files'].items():
        assert item['whole_parent_text']==git('show',PARENT+':'+path).decode()
        assert item['whole_current_text']==git('show','HEAD:'+path).decode()
    return dict(status='LITERAL_ORIGINAL_SWDIVIDE_DEFAULT_AND_TWO_SOURCE_ONLY_COMPILER_GUARDS_PASS',files=observed,real_build_commands_unchanged=True,SWPONDMX_still_mandatory=True,source_or_HEAD_projected=False)


def science(proof):
    with ExitStack() as stack:
        for stem,digest in EXPECTED.items():
            store=Archive(proof,stem,stack)
            assert store.record['sha256']==digest,'Changed accepted original raw archive: '+stem
            for name in store.names:store.get(name)
        emitted=Archive(proof,'OPTIONAL_SELECTOR33_CURRENT_ISOLATED_SOURCE_RAW_V1',stack)
        result=json.loads(emitted.get('observations/RESULT.json'))
        assert result['actual_source']==EMITTED and result['compiler_executions']==result['model_executions']==0
        assert result['status']=='ACTUAL_ISOLATED_CANONICAL_SOURCE_FOUR_DEFAULT_PAIRS_O0_O2_COMPILED_IMAGE_BRIDGE_AND_BOTH_PREMATURE_COMPILER_GUARDS_PASS'
        assert result['actual_controller_sha256']==SHA(git('show','HEAD:tests/nomacro_drainage/optional_selector33_current_source.py'))
        assert result['actual_O0_O2_source_images_exact_to_genuine_qualified_compiled_images'] is True
        assert len(result['source_pairs']['contexts'])==4 and result['old_SOURCE_BUILD_or_HEAD_projected'] is False
    current=optional_science(proof.revision)
    inherited=observe(proof,git('show','HEAD:research/nomacro-audit-response-spatial01/evidence/A_G_RAW_V1.zip'))
    assert current['actual_primary_days_all_platforms']==16 and current['actual_own_cold_windows_all_platforms']==8
    assert inherited['actual_primary_Ubuntu_days']==2400 and inherited['actual_Ubuntu_cold_days']==12
    return dict(current_original_SWDIVIDE=current,inherited_root28=inherited,actual_source_emissions=result,unchanged_qualified_model_periods_repeated=0)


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
    new=b' import optional_selector33_verify as closed_owner\n';old=b' import root_mass_reference28_verify as closed_owner\n'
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
 from root_mass_reference28_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


def verify():
 current=source();proof=data_source();parent=parent_admission(proof);checked=science(proof)
 return dict(status='BOUNDED_ORIGINAL_SWDIVIDE_DEFAULT_CURRENT_SOURCE_WINDOWS_UBUNTU_NATIVE_AND_INHERITED_ADMISSION_PASS',
   actual_current_source=current,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,
   inherited_default_contexts=1988,corrected_reference_contexts=12,actual_optional_primary_days=16,actual_optional_own_cold_windows=8,
   old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,
   functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',
   canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
