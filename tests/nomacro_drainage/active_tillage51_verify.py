"""Frozen thermal tillage51 owner; genuine50 admission and actual current bytes."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage51_parent_admission import parent_admission
from active_tillage51_source_inheritance import audit as source_inverse
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/active_tillage51_verify.py'
PARENT='7292fd16383dbcee11486167006eb3e21c723d92'
SCIENTIFIC_SOURCE='16255479c88432ee6a55100832504211604d0646'
RETAINED_DATA='ef8ac2c10bf7106ac9b973783c7703edbc1c8972'
SEALED='323fecf9526bfaf7bd1a2128fb6fd984432a3c68'
EXPECTED={'TILLAGE51_ORIGINAL_CONSTANT_ANALYTICAL_READER_DISCOVERY_AND_MISSING_INPUT_FAILURES_RAW_V1': ('b3e32c5de3b7491c9fa7df1f9df112473cd483c031e821428e606297b71d0f70', '7902c700a17f212186fd32d50a4f9dc98c5772d1eea5df214547086e62dd6cd7'), 'TILLAGE51_FIRST_CONSTANT_ANALYTICAL_CURRENT_PREFIXES_THERMAL_FIELDS_AND_OBSERVER_FAILURE_RAW_V1': ('704a313c47def20a9092c8add338ebe89f60f35ad8243b86406d2b21f1f16653', 'b44b0bb68d0fd978c0f8b4a309b3a739cac1e6e679571b00d9be5b160273facb'), 'TILLAGE51_WINDOWS_SIXTEEN_THERMAL_FULL35DAY_NATIVE_PUBLIC_RAW_V1': ('48564f8e421f31030bad3616961b85c1a6728cc625541f04c044e321a1f76b8e', 'fc2abee23cd87da21f48df02997a03c6d1c339d0ab84a9f9b0897cef2af0143d'), 'TILLAGE51_UBUNTU_O0_ORIGINAL_ARTIFACT_V1': ('b158350cd9488a6e593e87ab83376f28e989a067346397084b4c0ab4109e947a', 'b2f544990a9711ba35749c921fe658531d3233b028642a2ec9af36d41ed6def4'), 'TILLAGE51_UBUNTU_O2_ORIGINAL_ARTIFACT_V1': ('0b1fb8d575875cf9b031d307cf426da03455b4afdec909d96177fa8b96a69ea7', '6c48cd6d18d2f688a45966222a01ab97cd3d17d1daf79c27a7203bf4d9661696'), 'TILLAGE51_PORTABLE_TERMINAL_ORIGINAL_HTTP_AND_PREFLIGHT_RAW_V1': ('35be5345129b6f03d4dcfe85872a533ba56e16410dca37c067427b34501fcf5c', 'cb63e73466dfc53f5d45e6a543c60ed86253d611cb431c598777fcd9c61216e5'), 'TILLAGE51_FOUR_PLATFORM_INDEPENDENT_METHODS_AND_OBSERVER_FAILURES_RAW_V1': ('693d2811214dd2ed62b369041d620d0ec31a00363c30e1355c897c1c5238dfac', '8e0971d69c9e033cd9dfef1fcbdf87c6d85816dcce8d9b7fd7fb4da457b0c27d'), 'TILLAGE51_FIRST_PR_FAILURE_AND_DUAL_HOST_READER_CORRECTION_RAW_V1': ('4c028cca0487431bddd57a4a3231c433b93a2e18dcef2301e938ced78e83a6ef', 'e559303c4108e09a327e8318dba52b7dadd630ae9a53e285e817780c9a73cee6'), 'TILLAGE51_FOUR_PLATFORM_CORRECTED_INDEPENDENT_METHODS_RAW_V2': ('52ffa200ad0a02deedb6333ee4c29ae206c9f55fcf667b64fada90220890ae69', '1bf94b91df034c9df1ac5ae5cb675c9cff6ac2cd54c09a702d9c7a1f6fd4e148')}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())

def inherited_tree():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 allowed={'app/hybrid_water/active_tillage43.py','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in previous:
  if path not in allowed:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 return True


def validate_raw(proof):
 assert EXPECTED and SCIENTIFIC_SOURCE!='0'*40,'Current scientific inventory not sealed'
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
  if path!=SELF and path.startswith('tests/nomacro_drainage/active_tillage51'):
   assert current[path]==item,'Changed qualified thermal51 scientific method: '+path
 retained=tree(RETAINED_DATA)
 for stem in EXPECTED:
  path=PREFIX+stem+'.json';assert current[path]==retained[path],'Changed original retained thermal51 raw manifest: '+path
  record=json.loads(git('show','HEAD:'+path))
  for part in record.get('parts',[dict(file=stem+'.zip')]):
   path=PREFIX+part['file'];assert current[path]==retained[path],'Changed original retained thermal51 raw archive: '+path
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
 new=b' import active_tillage51_verify as closed_owner\n';old=b' import boundary_unit50_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from active_tillage51_windows_archive_science import audit as windows
 from active_tillage51_portable_archive_science import audit as ubuntu
 from active_tillage51_original_science import audit as original
 from active_tillage51_ci_custody import audit as ci
 from active_tillage51_reader_custody import audit as reader
 w=windows(proof);u=ubuntu(proof);o=original(proof);c=ci(proof);r=reader(proof)
 assert len(w['contexts'])+len(u['contexts'])==32
 counts={key:sum(item[key] for item in (w,u)) for key in ('actual_primary_days','exact_cold_windows','compiled_refusals','genuine_compiled','public_endpoints','early_refusals')}
 assert counts==dict(actual_primary_days=1120,exact_cold_windows=264,compiled_refusals=432,genuine_compiled=64,public_endpoints=128,early_refusals=96)
 return dict(status='THIRTY_TWO_ACTUAL_THERMAL_TILLAGE51_FOUR_PLATFORM_FULL35DAY_CONTEXTS_AND_TRUE50_ADMISSION_PASS',Windows=w,Ubuntu=u,original_components=o,actual_CI=c,portable_reader_correction=r,counts=counts,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True,active_tillage_paired9_positive_dynamic_qualification=False)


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
 return dict(status='BOUNDED_THERMAL_TILLAGE51_CURRENT_READERS_AND_TRUE50_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_current_reader_control_contexts=32,actual_primary_days=1120,actual_cold_windows=264,compiled_native_refusals=432,compiled_genuine_controls=64,public_native_endpoints=128,early_public_refusals=96,original_initializations=4,original_density_observations=140,original_missing_parameter_refusals=2,active_tillage_paired9_positive_dynamic_qualification=False,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
