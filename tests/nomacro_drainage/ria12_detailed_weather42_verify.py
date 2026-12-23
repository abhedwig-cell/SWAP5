"""Current explicit V2 owner; original eight full contexts and true parent admission stay literal."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from ria12_detailed_weather42_parent_admission import parent_admission
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/ria12_detailed_weather42_verify.py'
PARENT='be576dd85e48e7d61366231c1bc5743c7238d0d7'
SEALED='7f371141a4167626cdea37a0b030b382cea8c8ad'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())
EMISSION_SOURCE='e0205eac5e4b46ab9f3d5c288be61a0ad8533b23'
EXPECTED={'RIA12_DETAILED_WEATHER42_COMPONENT_SOURCE_AND_ORIGINAL_CI_CUSTODY_RAW_V1': ('26f720fb786ea1801ea065e56eda957b94274f860c15647488093b5d2b1f92d9', 'f830a48910a4761ab8820aa1771c575fe41947192ddf4522175d0b6ffa982a8e'), 'RIA12_DETAILED_WEATHER42_FIRST_WINDOWS_CONTEXT_FAILURES_AND_M40_BRIDGE_RAW_V1': ('ac5b1d96b384aec9eee573f4167339e3fbf0f30a400a83b8b77842f12f0a0356', 'ca65480046c148a586e0612ef33c88a9fea59e1c207985cd263ca551878fff7b'), 'RIA12_DETAILED_WEATHER42_ROOT_UBUNTU_O0_ORIGINAL_V1': ('478a0e6568458b7c51c162cc7ff1e181aadadf96ac3ca19588bb79481933471e', 'f3a283ba44361470809918f850bbf935b72cd6989fa7d51571daa5a54bb4b5ea'), 'RIA12_DETAILED_WEATHER42_ROOT_UBUNTU_O2_ORIGINAL_V1': ('f13c62bb61e91a766f5dc144795e8bdf94200df934784fe3daba023b87f501a8', '88ba09d10c47b6397b08b8ec0b2d5197bb9d056c10da00be8b4bb85100caa914'), 'RIA12_DETAILED_WEATHER42_UBUNTU_O0_ORIGINAL_V1': ('a83b77108be795776a70aed83837e9c93482ef8e68764a351ecfb1c9149c38ca', '38b8106b90f910dcc60665101373378f86ffb44486e64dbbe6902bf485125437'), 'RIA12_DETAILED_WEATHER42_UBUNTU_O2_ORIGINAL_V1': ('f0056c4cb8113d3b76c3ec4636346e873fc78e80e2df78883a8eedae4acf6896', '9b9f458a921817c18aab8f2003441f4d0d7ea0c676fa53e93ab379af542339b3'), 'RIA12_DETAILED_WEATHER42_WINDOWS_O0_COHORT_RAW_V1': ('0a952e3e2ad198aae255ffd736b3a86efbacbfa5803ba3318da26b4197f34b51', '6e66ce6cabbdf4327c1e48a8c99da9223421fd5a687b12fc37835a7b20d057c9'), 'RIA12_DETAILED_WEATHER42_WINDOWS_O2_COHORT_RAW_V1': ('6785b771f18c334f60d7876971ca3e9c0146bffc41e5213bec5ceb3e28096056', '3039658a0467781e1e093d14477c5ad817a628e8806084593388f80c50b523b0')}


def inverse():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 production={'app/hybrid_water/'+n+'.py' for n in ['daily_host','daily_coupling','experimental_project','ria12_active_state','original_output']}
 metadata={PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py'}
 for path in previous:
  if path not in production|metadata:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 assert not git('diff','--name-only',EMISSION_SOURCE,'HEAD','--','app','src','tools','reference'),'Changed qualified production dependencies'
 proof=data_source();bridge=json.loads((proof/'RIA12_DETAILED_WEATHER42_CURRENT_SOURCE_BRIDGE_V2.json').read_bytes())
 assert bridge['status']=='TWELVE_CURRENT_QUALIFIED_POLICY_GENERATED_SOURCE_SDK_FLAGS_AND_KERNEL_BRIDGES_EXACT_TO_ACTUAL_ORIGINAL_PROGRAMS'
 assert len(bridge['contexts'])==12 and bridge['compiler_executions']==bridge['model_executions']==0
 for item in bridge['contexts']:assert item['current_source']==EMISSION_SOURCE and item['all_generated_raw_bytes_exact']>0
 parent_bridge=json.loads((proof/'RIA12_DETAILED_WEATHER42_M40_SOURCE_BRIDGE_V2.json').read_bytes())
 assert len(parent_bridge['contexts'])==4 and parent_bridge['compiler_executions']==parent_bridge['model_executions']==0
 return dict(actual_persisted_emission_source=EMISSION_SOURCE,all_twelve_current_emissions_exact=True,all_four_parent_emissions_exact=True,original_BUILD_SOURCE_native_or_result_rewritten=False)

def science(proof,parent):
 from ria12_detailed_weather42_archive_science import audit
 results=[audit(proof,opt,None,platform) for platform in ['Windows','Ubuntu'] for opt in ['O0','O2']]
 for value in results:
  assert (value['primary_days'],value['exact_cold_windows'],value['compiled_native_refusals'],value['complete_public_native_endpoints'])==(210,18,249,24)
  assert value['model_executions']==value['compiler_executions']==0
 root=json.loads((proof/'RIA12_DETAILED_WEATHER42_ROOT_FOUR_WAY_INDEPENDENT_V1.json').read_bytes())
 assert root['status']=='FOUR_ACTUAL_PLATFORM_OPTIMIZATION_NONZERO_HISTORICAL_ROOT_CARRY_COMPONENTS_INDEPENDENT_PASS' and len(root['contexts'])==4
 assert root['source_body_literal_to_original_carry_except_module_and_domain'] and root['accepted_physical_model_days']==0
 host=json.loads((proof/'RIA12_DETAILED_WEATHER42_FULLHOST_NONZERO_RESTORE_ORDER_V1.json').read_bytes())
 assert len(host['contexts'])==2
 for value in host['contexts']:
  assert value['controlled_mutant_is_not_genuine_scientific_evidence'] and value['public_receipt_binding_refused_mutant'] and value['original_accepted_stream_unchanged']
  assert value['floating_or_physical_control_writes']==value['accepted_model_days']==0
  assert [v['phase'] for v in value['observed']]==['after-actual-root-apply','after-original-crop-output-restore']
  for v in value['observed']:assert (v['wet'],v['dry'])==(1.0,0.9999999965341865)
 policy=json.loads((proof/'RIA12_DETAILED_WEATHER42_PUBLIC_POLICY_BOUNDARY_V1.json').read_bytes())
 assert policy['actual_source']==EMISSION_SOURCE and len(policy['checks'])==6 and all(v['original_seed_public_refused'] for v in policy['checks'])
 return dict(status='TWENTY_FOUR_ORIGINAL_WEATHER_RIA_CONTEXTS_INDEPENDENT_PASS',contexts=results,actual_primary_days=840,actual_cold_windows=72,actual_native_refusals=996,actual_public_native_endpoints=96,nonzero_original_root_component=root,controlled_fullhost_ordering=host,current_source_bridge=inverse(),inherited_actual_parent=parent)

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
    retained=tree('5bdd9e5e76f03f34126f0393d40577aaca3106c0')
    for path in retained:
        if path.startswith(PREFIX+'RIA12_DETAILED_WEATHER42'):
            assert current[path]==retained[path],'Changed original retained weather42 evidence: '+path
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
    new=b' import ria12_detailed_weather42_verify as closed_owner\n';old=b' import aquifer_stock_precision40_verify as closed_owner\n'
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
 from aquifer_stock_precision40_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_RIA12_DETAILED_WEATHER_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,inherited_default_contexts=1988,corrected_reference_contexts=12,actual_new_detailed_weather_contexts=24,actual_primary_days=840,actual_cold_windows=72,actual_native_refusals=996,actual_public_native_endpoints=96,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
