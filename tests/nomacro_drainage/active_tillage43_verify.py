"""Current explicit tillage owner; genuine host, native and parent admission identities stay literal."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage43_parent_admission import parent_admission
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/active_tillage43_verify.py'
PARENT='917126076a371ab8f4a0cf1ad89fa5c910dd0656'
SEALED='ab84ee2843df00644205dac764f86ed3149ec681'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())
EMISSION_SOURCE='f3f0798be976c786262cb4b2a65546380c2fcf0f'
EXPECTED={'TILLAGE43_CURRENT_READER_CONTROLS_AND_ORIGINAL_GAP_RAW_V1': ('3596e3fe6a992beecd072ef0d5815967d07a0b56ec8e34de38daefda258a8455', 'd42fe95d932eedb40c4bbd33cd9d95c7b21e9b621c18199719701ed45d034e28'), 'TILLAGE43_EARLY_PUBLIC_PREFLIGHT_AND_FINAL_OBSERVERS_RAW_V1': ('f73729f6dcb6b82de1ede391a384bb85a6192b8ba0fd6560155b295df642c417', 'd896cb6952f0cb4fd63ecf66965ba0146ac384b0c1d759f1af34e6bdddde6db1'), 'TILLAGE43_FIRST_HOST_WARM_PASS_COLD_INITIAL_STOCK_FAILURE_RAW_V1': ('7487acd893baec8c8e08884a753f9600c99001b9b2396e8b85b92f001bb4cc9b', '134c61b62072dd8fec84241d472a2615ddd0784b0688b79841d10aa9228c7718'), 'TILLAGE43_HOST_COHORT_CUSTODY_OBSERVERS_AND_FIRST_CI_RAW_V1': ('21ce7adca2062f8f74a2d877ff3c2542590917f0972aacaaae7235066aff9ab1', 'e4268b2c46794906b41ac6b115bec1c746801e727717e8bfe03dafba564ccd15'), 'TILLAGE43_PUBLIC_TRANSACTIONS_SOURCE_BRIDGES_AND_PREFLIGHT_DISCOVERY_RAW_V1': ('ef0695b3b496bfda6c933937b6348611b0d97952c872607cb160b94c78fab675', 'd21aef4a31d4bcfd5591fc6790cc46b98a6dd56635eda8f225eeff57216c6ab3'), 'TILLAGE43_REMAINING_MODEL_REDISTRIBUTION_COMPONENTS_RAW_V1': ('dbcd97a0cfc498936d6001f3742dfc8ea44bb64d79f22f144093e2c808d362a6', '2543db8c081d273aaf9999e9a6159b9009b5f50727dfca58e19d717bb264970e'), 'TILLAGE43_SYNTHETIC_MANAGEMENT_FIXTURES_RAW_V1': ('e745c135627f85095ca34bdc4ab6721b57e3df5ca325f0c2565dba8a0612ee54', '37aa1fbd63f9e3f0d14039d6dbe84a118d22e258a0fdf47dd45e7d60a42325f5'), 'TILLAGE43_UBUNTU_O0_CURRENT_CONTROLS_ORIGINAL_V1': ('0511c7e277ba1e7b252de761fd8975f850bd797633c63623232091e9957caf67', '2bc78a943e41dd2b183107d7e7cf04fae64ca26d88f1b8ea7e8766ffb23b74ff'), 'TILLAGE43_UBUNTU_O0_EARLY_PREFLIGHT_ORIGINAL_V1': ('5803758951cce16eaebe8399e8bbc81fb1aba194fcc0722c06020fcc50f6d8dd', '4f37e2993123c34b51eae5d307567a25af6b03dfcd6ad72e747038915670e639'), 'TILLAGE43_UBUNTU_O0_FIRST_ORIGINAL_V1': ('97728c5b854c3e059cf91932d6365890fb2f5315506b25388e025c0cdef4aed2', '7f2921b74362946692e4495b0368902ef104a245ea4dac6e9a5e0e654ac70769'), 'TILLAGE43_UBUNTU_O0_RECOVERY_ORIGINAL_V1': ('c8093a123f821fad133a0a71a38d66c33bc6c4fee1727e9c8f68b084e7256630', 'b771e0baa17f39588b42f49a2556b7642fa6ea517c41efc350ac95af2212e0ff'), 'TILLAGE43_UBUNTU_O2_CURRENT_CONTROLS_ORIGINAL_V1': ('dab7e3c37e35936be2b33a292ca4028f039078e0c150e00bfb1d94eb37add4eb', '079545cc0f821d12f3d886e4ec156e72277d711e81cf0eaec6d499e605916754'), 'TILLAGE43_UBUNTU_O2_EARLY_PREFLIGHT_ORIGINAL_V1': ('264fb00dfc4be047265a3f7db08f773c1de4d63d8d627608f6064831e80c7423', '23925120af16eb6de74aa3b7d51528714a525d71a1912dbe77e9957b2700c2ec'), 'TILLAGE43_UBUNTU_O2_FIRST_ORIGINAL_V1': ('f7ef28b0fc805208e0e9134cefb205c9641507b8ff52cd176afb02406d6f4a67', '1bf05554de8a412c675876b3c706fc92011f2c3fae3754ffc86a6ad046639689'), 'TILLAGE43_WINDOWS_O0_HOST_COHORT_RAW_V1': ('fea84c2c05ed1d019507805658a083d6cf36be18dbf96a506658658ac0e5599c', '42922433fcf8b94e9584f56b46355338a678c295f469181768c6276b17a58f25'), 'TILLAGE43_WINDOWS_O2_HOST_COHORT_RAW_V1': ('538359d83e4277c7a5b3258bb81798f5b63dbf8e1d5c94e3f9237bdaa384531d', 'a1ffa8197e2d454230a740afd987b021acf13fef4b0e9e7fe83f8a348ebca5ff'), 'TILLAGE43_WINDOWS_SYNTHETIC_EVENT_COMPONENTS_AND_SETUP_FAILURES_RAW_V1': ('8b53fa43d641b20ff356d615907f545f581bee4e845dfc58650d55d3d16383c3', '2edfad23d423e0112f9db9be9230d55fc9c4a59dc2af37466eef274ea52a4f79')}

def inverse():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 production={'app/hybrid_water/'+n+'.py' for n in ['daily_host','daily_coupling','experimental_project','original_output']}|{'tools/solute/run_water.py'}
 metadata={PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py'}
 for path in previous:
  if path not in production|metadata:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 changed=set(git('diff','--name-only',EMISSION_SOURCE,'HEAD','--','app','src','tools','reference').decode().splitlines())
 assert changed=={'app/hybrid_water/daily_coupling.py'},'Changed qualified production dependencies'
 before=git('show',EMISSION_SOURCE+':app/hybrid_water/daily_coupling.py');after=git('show','HEAD:app/hybrid_water/daily_coupling.py')
 preflight=b"            # Refuse a changed accepted tillage state before starting either\n            # native process, including the otherwise idle kernel process.\n            from active_tillage43 import enabled as tillage_enabled,validate_candidate as validate_tillage\n            if tillage_enabled(project):\n                validate_tillage((self.output/'verified-initial-origin/macro.bin').read_bytes(),\n                                 self._origin_receipt,project)\n"
 assert after.count(preflight)==1 and after.replace(preflight,b'')==before,'Changed current early preflight body'
 return dict(actual_compiled_reader_source=EMISSION_SOURCE,whole_generated_physical_dependencies_unchanged=True,sole_post_reader_production_delta='Early accepted tillage receipt validation before native process creation',exact_public_constructor_body_inverse=True,old_SOURCE_BUILD_or_native_rebound=False)

def science(proof,parent):
 from active_tillage43_host_archives import host_cohorts
 from active_tillage43_control_science import controls as portable
 from active_tillage43_windows_controls import controls as windows
 from active_tillage43_preflight_science import audit as preflight
 from active_tillage43_source_bridges import audit as bridges
 source_bridges=bridges(proof)
 host=host_cohorts(proof);assert (host['contexts'],host['primary_days'],host['exact_cold_windows'])==(44,1540,136)
 native=[portable(proof,opt) for opt in ('O0','O2')];local=windows(proof);early=[preflight(proof,opt) for opt in ('O0','O2')]
 assert sum(v['compiled_native_refusals'] for v in native)+local['compiled_native_refusals']==124
 assert sum(v['public_endpoints'] for v in native)+local['public_endpoints']==48
 assert sum(v['refusals'] for v in early)+local['whole_public_refusals']==36
 return dict(status='FORTY_FOUR_ACTUAL_SYNTHETIC_TILLAGE_HOST_CONTEXTS_COMPLETE_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_primary_days=1540,exact_cold_windows=136,actual_host=host,portable_current_readers=native,Windows_current_readers_and_public=local,current_early_public_preflight=early,inherited_actual_canonical=parent,current_literal_legacy_source_bridges=source_bridges,synthetic_inputs_not_authentic_historical_field_case=True,physical_reference_explicitly_selected=True,no_full_qualified_periods_reexecuted=True)

def validate_raw(proof):
 with ExitStack() as stack:
  for stem,(digest,manifest_digest) in EXPECTED.items():
   assert SHA((proof/(stem+'.json')).read_bytes())==manifest_digest,'Changed original raw manifest: '+stem
   archive=Archive(proof,stem,stack);assert archive.record['sha256']==digest,'Changed original raw archive: '+stem
   for name in archive.names:archive.get(name)
 return dict(original_archives=len(EXPECTED),whole_archive_CRC_and_member_SHA_verified=True)

def source():
    head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
    assert re.fullmatch('[0-9a-f]{40}',SEALED),'Final real current source tree has not been sealed'
    current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
    # Fail actual indexed mutations before the full working-file byte inventory.
    # The complete materialized source and raw checks still run on valid trees.
    physical=inverse();parent_admission(data_source())
    retained=tree('feb5bfebcd0be9e35b618ecbb3a031f98817324d')
    for path in retained:
        if path.startswith(PREFIX+'TILLAGE43_'):
            assert current[path]==retained[path],'Changed original retained tillage43 evidence: '+path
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
    new=b' import active_tillage43_verify as closed_owner\n';old=b' import ria12_detailed_weather42_verify as closed_owner\n'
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
 source();proof=data_source();validate_raw(proof);parent=parent_admission(proof);science(proof,parent);return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from ria12_detailed_weather42_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_ACTIVE_TILLAGE_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,actual_host_contexts=44,actual_primary_days=1540,actual_cold_windows=136,compiled_native_refusals=124,public_native_endpoints=48,early_public_refusals=36,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
