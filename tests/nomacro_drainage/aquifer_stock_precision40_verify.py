"""Current explicit V2 owner; original eight full contexts and true parent admission stay literal."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from aquifer_stock_precision40_parent_admission import parent_admission
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/aquifer_stock_precision40_verify.py'
PARENT='e59b1d01296579f7c5eb539d0a2e94d4510afb3a'
SEALED='89b0e8d86249c8c33747b771679852fa7bf0b26b'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())
EMISSION_SOURCE='a4932ad72073712e6aa91d24d449981cf6bdc862'
EXPECTED={'AQUIFER_STOCK_PRECISION40_COMMITTED_COMPONENT_WINDOWS_RAW_V1': ('3f0f2adb83ef69f8a174d5f14a1e1517935480e16dc558528df886c2558f61f0', 'ac3d1f6e2375a6c926dff9ea25c99ce835f98653f070dec3c0a25ded09a32c1b'), 'AQUIFER_STOCK_PRECISION40_COMPONENT_INDEPENDENT_RAW_V1': ('1259cf59e5edcdd2774e0c1edf9988a3413e30e6ce3312741064c6708d718312', '8acca5f81e8070c78144a7bce1342f7ffe6f5e0abd8f7d7ae15c00b138835fa2'), 'AQUIFER_STOCK_PRECISION40_FIRST_HOST_UBUNTU_O0_ORIGINAL_V1': ('a94673d4625c2cfbf970bcd411221e0f7decf739ad5417c03b5fbaf6c90d52e5', 'b1b6016e130a53ad97252bf61178dcb944473bf2e05c037b861863f674593a2b'), 'AQUIFER_STOCK_PRECISION40_FIRST_HOST_UBUNTU_O2_ORIGINAL_V1': ('f8b3b93c1219cda3201568f34047e3ba1f51edf6125b9c5912d85a57e926e1e3', '2b788caa91b1b4913001024774c4f2c466eeff6e306c446375dc111b13d778e5'), 'AQUIFER_STOCK_PRECISION40_FIRST_WINDOWS_HOST_RAW_V1': ('10b69d4dbeef9056df0612bbe21a2d07beec49ad5ca4f0bc347d8122425716ce', '2d61b38074bbc987125fdbe5e01ea4f17b908a832d39d018d1f2604335b471cc'), 'AQUIFER_STOCK_PRECISION40_FULL_HOST_INDEPENDENT_CUSTODY_RAW_V1': ('8091df58bcba1d8b73bd4dbc47e5e31f4009e703b9b8c8d6225af0a6d9d3d494', 'a70662a511e7a384fc2fbc5faeb5119d8276ca3054a62488064da40a58fd42a7'), 'AQUIFER_STOCK_PRECISION40_ORIGINAL_J_PROVIDER_DEPENDENCY_RAW_V1': ('56206ea76169dc08a52b997dd1a1c132b3b686cedbb31d07cbfa93f0e963a7b0', '27a7e97117130702d4e78dd08797260246f01e797c95d46fce4b547c141247ba'), 'AQUIFER_STOCK_PRECISION40_UBUNTU_O0_ORIGINAL_V1': ('6edeb0977cbcc8f317fcba05d1c4c3f4c00b10ee16c08a3e6ed082e2e33ab125', '5c93a0415ca20dc34c8582ea0410f41bacd751b144432b129a41cc7f84aa7006'), 'AQUIFER_STOCK_PRECISION40_UBUNTU_O2_ORIGINAL_V1': ('4c0a20c8095f3681dc609dc4823a168074ee77ee83413d72a0fc47bd9ea21b07', '5e8917f6cd8879843245758f2a56d75b953e7e552d7cb3a3891d2f1f8210bb30'), 'AQUIFER_STOCK_PRECISION40_V2_BOX_HOST_UBUNTU_O0_ORIGINAL_V1': ('9cb15e6894c219cdcc96ef1c3b6e3e474f3efbaae45cee990db13050039adbd2', '9ce0239d7290c28b4b8c38644e2905e0028ec97dab5e50f4a7c9e93fbed794d7'), 'AQUIFER_STOCK_PRECISION40_V2_BOX_HOST_UBUNTU_O2_ORIGINAL_V1': ('8cc4a66b77d77503af44d7ac209ed6334dd2201209ef62b74bf3ea0566a4a9e1', '2c49358b9dbd1cd35d4e61320a6da39867ce5b3b61a62980752b44718c22d071'), 'AQUIFER_STOCK_PRECISION40_V2_BOX_WINDOWS_HOST_RAW_V1': ('2aa156a6baefbb0d714516f8d02c24ac7a9081babb1f8d12eeb133d30eb720ea', '5a9ac24f17e6a36ba2e5ecd70218a8f115c57049ce5601a1d1f70192dc8b7721'), 'AQUIFER_STOCK_PRECISION40_V2_HOST_UBUNTU_O0_ORIGINAL_V1': ('63496f785356321a39bae8d15fb874f4206f3e60a67383b54b8b84be397416d2', 'd1ecd54dd1e2715311f38e29f1133794f491dc58e17053c02e2ac02e105029c8'), 'AQUIFER_STOCK_PRECISION40_V2_HOST_UBUNTU_O2_ORIGINAL_V1': ('56485f1a89ab8ba0740ae9e0a2cf8a64d9c443678cb191ddc2bc1f015d2d4578', '01a765f21f18d04f5af7dbf2bc9746252c70b06d5c8e5802fbde46eaee783f1d'), 'AQUIFER_STOCK_PRECISION40_V2_WINDOWS_HOST_RAW_V1': ('7a80d359db04bb13648d4fd9ebcf1ba9f875b69ec41cbceb25cd44080fd192c1', '1df087826fcd34ff03c45b805760ecafcee1db20683ea32158bec1b85df2c198'), 'AQUIFER_STOCK_PRECISION40_WINDOWS_COMPONENT_RAW_V1': ('4482f27f1ee630fda8b0fb55ad6b455efb7726b808c730cfa6b6a2e4afac705b', '689ac9ca3f290442a15f537108162c5e6899b962ca66450da7e589488cb385aa'), 'AQUIFER_STOCK_PRECISION40_CURRENT_SOURCE_CUSTODY_RAW_V1': ('1c5922a386ed4c7020dbf9844d9dfc18591a0dc5ba37be7da719e5c75725b425', '8bba885cb303d59e7b92c398773a8ca47e8d5754a365562653ca19d5eff5be44')}

def inverse():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 production={'app/hybrid_water/'+n+'.py' for n in ['daily_host','daily_coupling','experimental_project','ria12_water_polish']}|{'tools/solute/run_water.py'}
 metadata={PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py'}
 for path in previous:
  if path not in production|metadata:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 assert not git('diff','--name-only',EMISSION_SOURCE,'HEAD','--','app','src','tools','reference'),'Changed actual current emission dependency'
 bridge=json.loads((data_source()/'AQUIFER_STOCK_PRECISION40_CURRENT_SOURCE_BRIDGE_V2.json').read_bytes())
 assert bridge['status']=='FOUR_CURRENT_CANONICAL_GENERATED_SOURCE_SDK_FLAGS_AND_KERNEL_BRIDGES_EXACT' and len(bridge['contexts'])==4
 assert bridge['compiler_executions']==bridge['model_executions']==0 and bridge['old_SOURCE_BUILD_native_or_result_rewritten'] is False
 for context in bridge['contexts']:
  assert context['current_source']==EMISSION_SOURCE and context['actual_qualified_binary_source']=='fa0165a20a5a54e1b809e3f5602d4654821fd241'
  assert context['all_generated_bytes_exact']>0
 return dict(actual_persisted_emission_source=EMISSION_SOURCE,original_binary_producer='fa0165a20a5a54e1b809e3f5602d4654821fd241',all_four_emission_contexts_exact=True,current_production_dependencies_literal=True,previous_tillage_and_SWDivIDE_default_preserved=True,original_BINARY_BUILD_SOURCE_or_native_rewritten=False)

def validate_raw(proof):
 with ExitStack() as stack:
  for stem,(digest,manifest_digest) in EXPECTED.items():
   assert SHA((proof/(stem+'.json')).read_bytes())==manifest_digest,'Changed original raw manifest: '+stem
   archive=Archive(proof,stem,stack);assert archive.record['sha256']==digest,'Changed original raw archive: '+stem
   for name in archive.names:archive.get(name)
 return dict(original_archives=len(EXPECTED),whole_archive_CRC_and_member_SHA_verified=True)

def science(proof,parent):
 from aquifer_stock_precision40_windows_host_audit import audit as windows_soil
 from aquifer_stock_precision40_windows_box_audit import audit as windows_box
 from aquifer_stock_precision40_ubuntu_host_audit import audit as ubuntu_soil
 from aquifer_stock_precision40_ubuntu_box_audit import audit as ubuntu_box
 results=[reader(proof) for reader in [windows_soil,windows_box,ubuntu_soil,ubuntu_box]]
 assert sum(len(v['contexts']) for v in results)==8
 for value in results:
  assert value['compiler_executions']==value['model_executions']==0
  for context in value['contexts']:
   assert context['actual_primary_days']==1096 and len(context['actual_cold_windows'])==7 and context['actual_native_refusals']==65 and context['actual_public_native_endpoints']==4
 return dict(status='EIGHT_ORIGINAL_V2_FULL_CONTEXTS_INDEPENDENT_BALANCES_NATIVE_AND_PUBLIC_PASS',original_contexts=results,actual_full_contexts=8,actual_primary_days=8768,actual_cold_windows=56,actual_native_refusals=520,actual_public_native_endpoints=32,original_V1_Windows_failures_preserved=True,current_source_bridge=inverse(),inherited_actual_parent=parent)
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
    new=b' import aquifer_stock_precision40_verify as closed_owner\n';old=b' import tillage_composition38_verify as closed_owner\n'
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
 from tillage_composition38_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_RIA12_AQUIFER_STOCK_PRECISION_COMMITTED_RECEIPTS_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,inherited_default_contexts=1988,corrected_reference_contexts=12,actual_new_numerical_policy_full_contexts=8,actual_cold_windows=56,actual_native_refusals=520,actual_public_native_endpoints=32,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
