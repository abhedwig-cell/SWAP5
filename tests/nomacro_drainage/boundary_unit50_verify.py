"""Frozen boundary input-unit50 owner; true49 admission and actual current bytes."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from boundary_unit50_parent_admission import parent_admission
from boundary_unit50_source_inheritance import audit as source_inverse
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/boundary_unit50_verify.py'
PARENT='a9bd0da1098b3c5641934bd768ae6ebbca499db9'
SCIENTIFIC_SOURCE='b59a0713e798fd458eb75c51a925c29954bfe684'
RETAINED_DATA='f0cccd382e434a1a1726269ae27f47fceb6ff856'
SEALED='dc6977941d68739308315418bf39f279987ad2ea'
EXPECTED={'TILLAGE50_CURRENT_INLINE_GROUNDWATER_PASS_AND_SECOND_PAIRED_CLOCK_REFUSAL_RAW_V1': ('38404c00c043773e5e8db4839eb81733facd1b575be5c17bc492d883a1fd5c02', 'c869a4f7b949b5dadfd8b05a988937f2dfe1be1faab1e012b773376437e7b96e'), 'TILLAGE50_FIRST_REAL_PAIRED9_CLOCK_REFUSAL_AND_INITIAL_COMPATIBILITY_INPUT_RAW_V1': ('b3a4c92d9091908a4df2ef4d928e6833ffadbc077d8c53b76154657e0a75a016', 'a213719b1c4507d5899a988e7783cdf2d60d8dbb3e758c87339b320f7c8c3e8d'), 'TILLAGE50_FOUR_PLATFORM_ORIGINAL_CI_AND_INDEPENDENT_METHODS_RAW_V1': ('d1f99b16726b307f3386ae39c66af4f401523d6d0e2c9e5e6ac590ad11c1103c', '3ecabcc41c33cd272615f2397eb4b3b29e16082fb880178cf2f2f0e8be8754ae'), 'TILLAGE50_ORIGINAL_INLINE_AND_PAIRED_BOUNDARY_INITIALIZATION_DISCOVERY_RAW_V1': ('e8dde912429112754f597ad361a72b4313141077cab9af8d936fed42f1b91a45', '5b7029d6bd737c4de4b1493813468ccd5fc60cf7c7cd0f08ce4e36b7b6703401'), 'TILLAGE50_PORTABLE_TERMINAL_ORIGINAL_HTTP_AND_INDEPENDENT_PREFLIGHT_RAW_V1': ('59388fb9520ede6309ea6d8e35a623a3b71fe6c8b8218176c5171c11dc30c8ef', '1fffa69f189b2f234243064bae18ea1e6f3b19758aa1a704513321ad14685300'), 'TILLAGE50_WINDOWS_BASE_PAIRED_INPUT_UNITS_TWELVE_CONTEXTS_AND_OBSERVER_FAILURES_RAW_V1': ('ab1ddb84083dd2049e61759bf683eee5aa2a32dbda414ac23c58324f9e3a33b2', '937290606c68eebc7493818bbd2e68ae86c05f99b85354a5b55c2a252376792c'), 'TILLAGE50_WINDOWS_EIGHT_INLINE_CONTEXTS_NATIVE_PUBLIC_AND_TWELVE_BASE_PUBLIC_SEAMS_RAW_V1': ('c3aeaee6d726fc6021945a7dae8e365f67ab8e0d0a85a486946289e6050b74f9', '56002ef59b8fcb0564897cb82eeb4c07eb196eddefbba4b4673b531ce0c906ac'), 'TILLAGE50_UBUNTU_O0_ORIGINAL_ARTIFACT_V1': ('32706a05aa4027c7c975fc9208c8a24135a3c9925a0728900ab755002091672d', '6e7aee7c7222090a96ebccd0d65b77f4622bae2f214907fb60b753d4b925de07'), 'TILLAGE50_UBUNTU_O2_ORIGINAL_ARTIFACT_V1': ('f813f2ba5047009c4f9f23676050efaa43bfe602dd4ba21242e30ea89a8f705f', 'a118b7b92a01b8081f7d6d764ebac61c16c5f2004d356ce340722bd3a78cfb0d')}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())

def inherited_tree():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 allowed={'app/hybrid_water/active_tillage43.py','app/hybrid_water/prescribed_head_flux_boundary.py','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 note='docs/science/NOMACRO_TILLAGE_ORIGINAL_DEPTH49_CONTRACT_20261203.md'
 assert current[note]==tree(SCIENTIFIC_SOURCE)[note] and git('show','HEAD:'+note).startswith(git('show',PARENT+':'+note));allowed.add(note)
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
  if path!=SELF and path.startswith('tests/nomacro_drainage/boundary_unit50'):
   assert current[path]==item,'Changed qualified input-unit50 scientific method: '+path
 retained=tree(RETAINED_DATA)
 for stem in EXPECTED:
  path=PREFIX+stem+'.json';assert current[path]==retained[path],'Changed original retained input-unit50 raw manifest: '+path
  record=json.loads(git('show','HEAD:'+path))
  for part in record.get('parts',[dict(file=stem+'.zip')]):
   path=PREFIX+part['file'];assert current[path]==retained[path],'Changed original retained input-unit50 raw archive: '+path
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
 new=b' import boundary_unit50_verify as closed_owner\n';old=b' import active_tillage49_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from boundary_unit50_inline_archive_science import audit as inline
 from boundary_unit50_base_archive_science import audit as base
 from boundary_unit50_portable_archive_science import audit as ubuntu
 from boundary_unit50_discovery_science import audit as original
 from boundary_unit50_ci_custody import audit as ci
 w=inline(proof);b=base(proof);u=ubuntu(proof);o=original(proof);c=ci(proof)
 assert len(w['contexts'])+len(b['contexts'])+len(u['contexts'])==40
 counts={key:sum(item.get(key,0) for item in (w,b,u)) for key in ('actual_primary_days','exact_cold_windows','compiled_refusals','genuine_compiled','public_endpoints')}
 counts['early_refusals']=w['early_refusals']+b['early_binding_refusals']+u['early_refusals'];counts['exact_physical_pairs']=len(b['pairs'])+len(u['pairs'])
 assert counts==dict(actual_primary_days=120,exact_cold_windows=40,compiled_refusals=216,genuine_compiled=32,public_endpoints=160,early_refusals=72,exact_physical_pairs=12)
 return dict(status='FORTY_ACTUAL_INPUT_UNIT50_FOUR_PLATFORM_OPTIMIZATION_SEAMS_AND_TRUE49_ADMISSION_PASS',Windows_inline=w,Windows_base=b,Ubuntu=u,original_components=o,actual_CI=c,counts=counts,inherited_actual_canonical=parent,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True,active_tillage_paired9_positive_dynamic_qualification=False)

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
 return dict(status='BOUNDED_BOUNDARY_INPUT_UNIT50_CURRENT_READERS_AND_TRUE49_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_current_reader_control_contexts=40,actual_primary_days=120,actual_cold_windows=40,compiled_native_refusals=216,compiled_genuine_controls=32,public_native_endpoints=160,early_public_refusals=72,exact_physical_pairs=12,original_initializations=6,original_density_observations=210,paired9_zero_day_numerical_refusals=2,active_tillage_paired9_positive_dynamic_qualification=False,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
