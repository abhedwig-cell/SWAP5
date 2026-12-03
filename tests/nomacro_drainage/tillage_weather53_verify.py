"""Frozen hourly tillage53 owner; genuine52 custody and actual dual-host bytes."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from tillage_weather53_parent_admission import parent_admission
from tillage_weather53_source_inheritance import audit as source_inverse
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/tillage_weather53_verify.py'
PARENT='322cc1716fb2b17c1814bede659124979accc9eb'
SCIENTIFIC_SOURCE='ddb310ff207a95925f9cd7807011d8cb87dcf972'
RETAINED_DATA='8463e72fabcb9718d94f10f63680e9659c595bec'
SEALED='0000000000000000000000000000000000000000'
EXPECTED={'TILLAGE53_ACTIVE_ROOT_INPUT_STRICT_BALANCE_FAILURES_AND_TIGHT_CENSORS_RAW_V5': ('c710e78483d79958d2165dc10429f10f421f37bc8fd1c62de3ad9636a625b078', 'a7c03c849ac8a9262e45d18c5c7f3646d72428aa3e12a6b5dc7963215549f382'), 'TILLAGE53_FOUR_PLATFORM_INDEPENDENT_READERS_AND_OBSERVER_FAILURES_RAW_V9': ('7d06b5e394e1a2f1556908928504c0f302b0169da00adb2c0bf6c01162483c4f', 'd129973e73ab582634877b47623aa53561c254066a7d8966b8d3721bf9796547'), 'TILLAGE53_ORIGINAL_HOURLY_READER_FIVE_ADDITIONAL_ZERO_DAY_ACCEPTANCES_RAW_V2': ('1ef402322d1d44209a84fd034d7e1bbdef31389e16e7eed1124c9de3f26abe17', '5ab871ed370875aa34a4e5741a9ad87b808d2f2d7f6926d4ee24c11209aca53b'), 'TILLAGE53_ORIGINAL_HOURLY_READER_INPUTS_FAILURES_AND_ZERO_DAY_ACCEPTANCE_RAW_V1': ('fee6c27910fe849bac7e12750bff2a21d5d0da4b8d754f81a1b4da9762fd19fb', 'cbd0cfc5dda7ec0bb442ad0f64459fc8e6a15e37776048e5a28b6130a74ec1f3'), 'TILLAGE53_PORTABLE_TERMINAL_ORIGINAL_HTTP_AND_PARENT_CUSTODY_RAW_V8': ('22e6904b306419b2ea547a48087904851df7c1eb028e7256bdb379e3af0e3750', 'c6fa71caa7b0b41e64577a86fd89af7c470e9ee53b433ee7bc88078ef7adae37'), 'TILLAGE53_READER_PORTABILITY_ORIGINAL_ARTIFACT_V1': ('28358ee520940c1386d7a61fa65b50a3c3fbdd0ede8e51ac6678e40007c22b78', 'f01679e215f8d908d89c79c0974844a28ef0baa823f19a2db1b634319d934bd3'), 'TILLAGE53_UBUNTU_O0_ORIGINAL_ARTIFACT_V1': ('2b9872aaf22e0cfd52470ec67b39886ab8246f3cd8c17a6f6839c10c2e9eb48c', '123348f28741bc21e3b3709438baa320e276e27f546e51da9dd000e36b947f0b'), 'TILLAGE53_UBUNTU_O2_ORIGINAL_ARTIFACT_V1': ('89410770721732f656abe996d95c75acd25bd887305cb66850446478838a8e7a', 'c6f1143ccefb05a8e8d0341088b1d9328707606be5ce86f46dfee48462d07a90'), 'TILLAGE53_WINDOWS_ANALYTICAL_NUMERICAL_ACTIVE_ROOT_SELECTED_COHORTS_RAW_V7': ('d099505e86d7a1ec279fbc5f746a06debd87a1c1dcfa0dd2d8ad13878c80659f', '164ed9ec562f2582f0913af350f9b463411cf9b3c029574b5e9abe3b1e93c647'), 'TILLAGE53_WINDOWS_CONSTANT_ACTIVE_ROOT_POND_POLICY_NATIVE_PUBLIC_AND_OBSERVER_FAILURES_RAW_V6': ('1bde97de30f050e58a11d4a36ebec185e4082e313a428f1a4455bec6150d05c0', 'e0ccb9af4af01de26245dde6abc52e30a210707cf7293b8c2557a597fdad14c0'), 'TILLAGE53_WINDOWS_CONSTANT_WINTER_PREFIXES_AND_LINK_INPUT_FAILURES_RAW_V3': ('8a8f37da8b556fa3084be8855404cbde8869ba85493bff5147ffda828bf6c387', '6b835890b1c7513c06fd215f0267b913f0400773e7756b47a58994c07a07bb04'), 'TILLAGE53_WINDOWS_MAY_CONSTANT_PREFIX_AND_ZERO_ROOT_CARRY_LIMIT_RAW_V4': ('7085efc69e3b9cb85c9320f0a74771489a023d5906d0caa76ea0b6952261ee62', '2883a6ff573124420d4a47036255145741d512f4e19927cec04712dd166e28fa')}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())

def inherited_tree():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 allowed={'app/hybrid_water/'+name for name in ['active_tillage43.py','daily_coupling.py','daily_host.py','experimental_project.py','original_output.py','ria12_detailed_weather.py']}
 allowed|={'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in previous:
  if path not in allowed:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 return True

def validate_raw(proof):
 assert EXPECTED and RETAINED_DATA!='PENDING_ACTUAL_READER_CUSTODY_DATA','Current raw inventory not sealed'
 for stem,(digest,manifest_digest) in EXPECTED.items():
  with ExitStack() as stack:
   assert SHA((proof/(stem+'.json')).read_bytes())==manifest_digest,'Changed original raw manifest: '+stem
   archive=Archive(proof,stem,stack);assert archive.record['sha256']==digest,'Changed original raw archive: '+stem
   for name in archive.names:archive.get(name)
 return dict(original_archives=len(EXPECTED),whole_archive_CRC_and_member_SHA_verified=True)

def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Final actual current source not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
 inherited_tree();physical=source_inverse()
 for path,item in tree(SCIENTIFIC_SOURCE).items():
  if path!=SELF and path.startswith('tests/nomacro_drainage/tillage_weather53'):
   assert current[path]==item,'Changed qualified hourly53 scientific method: '+path
 retained=tree(RETAINED_DATA)
 for stem in EXPECTED:
  path=PREFIX+stem+'.json';assert current[path]==retained[path],'Changed original retained hourly53 raw manifest: '+path
  record=json.loads(git('show','HEAD:'+path))
  for part in record.get('parts',[dict(file=stem+'.zip')]):
   path=PREFIX+part['file'];assert current[path]==retained[path],'Changed original retained hourly53 raw archive: '+path
 tracked=tracked_working_files();pending=[];observed=0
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
 new=b' import tillage_weather53_verify as closed_owner\n';old=b' import user_scope52_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from tillage_weather53_windows_science import audit as windows
 from tillage_weather53_portable_science import audit as ubuntu
 from tillage_weather53_original_science import audit as original
 from tillage_weather53_ci_custody import audit as ci
 from tillage_weather53_reader_custody import audit as readers
 from user_scope52_inputs import audit as exclusion
 w=windows(proof);u=ubuntu(proof);o=original(proof);c=ci(proof);r=readers(proof);x=exclusion(proof)
 counts={key:sum(value[key] for value in [w,u]) for key in ['actual_primary_days','exact_cold_windows','compiled_refusals','genuine_compiled','public_endpoints','early_refusals']}
 assert len(w['contexts'])+len(u['contexts'])==12 and counts==dict(actual_primary_days=420,exact_cold_windows=96,compiled_refusals=552,genuine_compiled=48,public_endpoints=48,early_refusals=264)
 return dict(status='TWELVE_HOURLY53_FOUR_PLATFORM_ARCHIVED_LAWS_ROOT_NATIVE_PUBLIC_AND_TRUE52_ADMISSION_PASS',Windows=w,Ubuntu=u,original_components=o,actual_CI=c,independent_reader_custody=r,explicit_user_exclusion=x,counts=counts,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True,excluded_tillage9_model_periods=0,numerical_heat_scope='INHERITED_ORIGINAL_NUMERICAL_HEAT_PROCESS_AND_EXACT_COMPLETE_NATIVE_COLD_IDENTITY_NO_NEW_PDE_EQUIVALENCE_CLAIM')

def guard_previous_source():
 source();proof=data_source();validate_raw(proof);parent=parent_admission(git('rev-parse','HEAD').decode().strip());science(proof,parent);return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(git('rev-parse','HEAD').decode().strip());checked=science(proof,parent)
 return dict(status='BOUNDED_HOURLY_TILLAGE53_CURRENT_SOURCE_FOUR_PLATFORM_ARCHIVES_AND_TRUE52_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_current_reader_control_contexts=12,actual_primary_days=420,actual_cold_windows=96,compiled_native_refusals=552,compiled_genuine_controls=48,public_native_endpoints=48,early_public_refusals=264,original_initializations=6,original_density_observations=210,original_input_refusals=16,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
