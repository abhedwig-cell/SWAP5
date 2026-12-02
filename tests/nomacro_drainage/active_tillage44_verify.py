"""Current multi-type owner; genuine prior admission and original raw identities stay literal."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage44_parent_admission import parent_admission
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/active_tillage44_verify.py'
PARENT='acc76e66f62f85d0dce97d4d58d8734420762c78'
EMISSION_SOURCE='d37d61e6b8461390ae207971907cd1e1c7c1ac84'
SEALED='73f2a5f3f7c623bf6795d38b3a1ab08194eb6191'
EXPECTED={'TILLAGE44_QUALIFICATION_CI_CUSTODY_RAW_V1': ('682d0b9b597a2460ce5753975487767a44b3ca7efe446d3afae1458b44c3bff0', 'd32e244c9b84f4a3db3d908fffa30aebbecdbe29cf34aa71b06875f348586efd'), 'TILLAGE44_UBUNTU_O0_CONTROLS_ORIGINAL_V1': ('a72ca9a4c93b07199609407f31e5aa92450228a2e25bd516a1b819f7e7401e77', 'd2124631ff242512b27d1b4e7429837c97f96705bf3f9ceab136f4771d6ceaf2'), 'TILLAGE44_UBUNTU_O0_ORIGINAL_ARTIFACT_V1': ('5ca8666de01ef6476dd48e658b4e49b76e34f01327197c58ab326300e81f5c52', 'c0f2b9fa1cdf54fe83fc15ca9da459893c884f37feeb76ea5d90417bb0052a5f'), 'TILLAGE44_UBUNTU_O2_CONTROLS_ORIGINAL_V1': ('3844aa4ec06585d254d90090b34e9aa63690c3e97c9fbc831c128cdc07ba315c', '0358944a3d8517fb5336472378299ab74b9b37067fea828f974929bb867906ae'), 'TILLAGE44_UBUNTU_O2_ORIGINAL_ARTIFACT_V1': ('adeef4426bc8f2003afccb1b2bc0ff8e1a13772b0dc9570dd75d09551f50a998', '2eaf6670c1d15d1416ce03147eb6e427ebb498fb00188299487ca3f900aa947a'), 'TILLAGE44_WINDOWS_O0_HOST_COHORT_RAW_V1': ('e763d8ae6db53bdb65ff503744b4b2bd541cd4beb3f4049bcded2057d0488de8', '73ac8ef37dbdaf7214fc2b87b69a3ee91ccfcb403bad42a2c2df191743c1299b'), 'TILLAGE44_WINDOWS_O2_HOST_COHORT_RAW_V1': ('077269edbe884d2c7764951c59cd510036afa716019e39096eadec497bf6afac', 'e4155c32b7e1a25780d9f68cb96cfe40d9a6a0bbee0d812ef9563d3f5ff3598e'), 'TILLAGE44_WINDOWS_TARGETED_CONTROLS_RAW_V1': ('34ee0f7b8273ef2cb5203e3a77b745449c073e046245923d1e0e315059931082', '80bb3cbcab49f014fb52c225efeb886925f9cded59b5b6bfb09d6edef1c2080c')}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())

def inverse():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 allowed={'app/hybrid_water/active_tillage43.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py'}
 for path in previous:
  if path not in allowed:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 assert git('diff','--name-only',EMISSION_SOURCE,'HEAD','--','app','src','tools','reference')==b'','Changed tested production source'
 assert git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines()==['app/hybrid_water/active_tillage43.py']
 return dict(actual_first_compiled_source=EMISSION_SOURCE,subsequent_production_source_unchanged=True,sole_production_delta='Explicit complete-first-horizon multiple types and immutable selected-type/counter reader',physical_reference_equations_or_nraidt_substitution_changed=False,old_SOURCE_BUILD_or_native_rebound=False)

def validate_raw(proof):
 assert len(EXPECTED)==8,'Complete current raw inventory has not been sealed'
 with ExitStack() as stack:
  for stem,(digest,manifest_digest) in EXPECTED.items():
   assert SHA((proof/(stem+'.json')).read_bytes())==manifest_digest,'Changed original raw manifest: '+stem
   archive=Archive(proof,stem,stack);assert archive.record['sha256']==digest,'Changed original raw archive: '+stem
   for name in archive.names:archive.get(name)
 return dict(original_archives=len(EXPECTED),whole_archive_CRC_and_member_SHA_verified=True)

def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Final actual current source not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
 physical=inverse();tracked=tracked_working_files();pending=[];observed=0
 present,actual_metadata=working_metadata(R,tracked)
 for path,(mode,kind,digest) in current.items():
  assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
  if path!=SELF:assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
  if not present[path]:continue
  raw=(R/path).read_bytes()
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,SHA(raw)))
  observed+=1
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
 after,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('show','HEAD:'+SELF));before,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('show',SEALED+':'+SELF))
 assert n==m==1 and after==before,'Changed current source-owner body'
 attrs,attribute_commands=source_attributes(R,[p for p,_,_ in pending]);unusual=[]
 for path,digest,original in pending:
  raw=(R/path).read_bytes();assert SHA(raw)==original
  if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
 eols,commands=actual_eol_inventory([p for p,_,_ in unusual])
 for path,digest,original in unusual:
  raw=(R/path).read_bytes();assert SHA(raw)==original;original_git_payload(raw,path,digest,eols)
 route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py';actual=git('show','HEAD:'+route);prior=git('show',PARENT+':'+route)
 new=b' import active_tillage44_verify as closed_owner\n';old=b' import active_tillage43_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from active_tillage44_host_archives import host_cohorts
 from active_tillage44_control_science import audit
 host=host_cohorts(proof);assert (host['contexts'],host['primary_days'],host['exact_cold_windows'])==(28,980,116)
 controls=audit(proof);assert controls['platforms']==['Windows','Ubuntu'] and (controls['compiled_native_refusals'],controls['public_interface_endpoints'],controls['early_whole_public_refusals'])==(104,64,48)
 with ExitStack() as stack:
  ci=Archive(proof,'TILLAGE44_QUALIFICATION_CI_CUSTODY_RAW_V1',stack);custody=json.loads(ci.get('TILLAGE44_QUALIFICATION_CI_CUSTODY_V1.json'));assert len(custody['jobs'])==4 and custody['decoded_text_not_claimed_as_direct_HTTP_response']
  for item in custody['jobs']:
   runraw=ci.get('TILLAGE44_QUALIFICATION_RUN_'+str(item['run'])+'_ORIGINAL_API_V1.json');jobraw=ci.get('TILLAGE44_QUALIFICATION_JOB_'+str(item['job'])+'_ORIGINAL_API_V1.json');r,j=json.loads(runraw),json.loads(jobraw)
   assert SHA(runraw)==item['actual_run_api_sha256'] and SHA(jobraw)==item['actual_job_api_sha256']
   assert r['conclusion']==j['conclusion']=='success' and j['run_id']==r['id']==item['run'] and j['id']==item['job'] and r['head_sha']==j['head_sha']==item['actual_source']
   log=ci.get(item['decoded_UTF8_payload']);assert SHA(log)==item['sha256'] and len(log)==item['bytes'] and log.decode('utf-8').startswith('\ufeff') and item['actual_source'].encode() in log
   assert item['original_HTTP_log_bytes_claimed'] is False and item['decoded_text_normalized'] is False
   assert not git('diff','--name-only',item['actual_source'],'HEAD','--','app','src','tools','reference')
 return dict(status='TWENTY_EIGHT_GENUINE_MULTITYPE_HOST_CONTEXTS_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_host=host,actual_native_public_and_source_bridges=controls,qualification_CI=custody,inherited_actual_canonical=parent,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True)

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
 return dict(status='BOUNDED_MULTITYPE_TILLAGE_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,actual_host_contexts=28,actual_primary_days=980,actual_cold_windows=116,compiled_native_refusals=104,public_native_endpoints=64,early_public_refusals=48,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
