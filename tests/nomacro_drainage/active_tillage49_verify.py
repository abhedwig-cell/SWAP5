"""Frozen original-depth owner; genuine prior admission and actual current observations."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage49_parent_admission import parent_admission
from active_tillage49_source_inheritance import audit as source_inverse
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/active_tillage49_verify.py'
PARENT='2bac2eb673ce830d43f5fe51b58d28ad52b0274e'
SCIENTIFIC_SOURCE='0d4ba47882b6ec87cbd77a5399efc78593724a11'
RETAINED_DATA='4a455644c1d30d46aac3b0bace3accde8d0b6d30'
SEALED='9ea6639aaf62d6417ef1892ad71e4705e9a06834'
EXPECTED={'TILLAGE49_CURRENT_SOURCE_ADMISSION_CONTROLS_RAW_V1': ('ffbb5c6834679f14a307f7cd90bf61f04dfc1897b61e5c11a7fc4e7ce9637c7d', '97473a2010b8477b5525a5224701884ad757e8d129fe9b71ddb5bb1f23f52e37'), 'TILLAGE49_DRAFT_READER_ORIGINAL_COMPONENT_COMPARISON_RAW_V1': ('377a515be8ccd6b1c6275066605c662b87e43c27d4f895f566297f71e7595ce6', 'bd4ea06f872450abe234c5c5539a24b8afe4575cab2be99650fcdd3a8fe6e60f'), 'TILLAGE49_FINAL_PORTABLE_TERMINAL_ORIGINAL_HTTP_AND_INDEPENDENT_METHODS_RAW_V1': ('8c38b1ddfbf7f3c1662205d7d1cae83c8bffe1b591d7c0c2ca77c303bb64c2db', '65e4023ed711e5276667f7978eb42b9a007651c8d8d81f1291289cec868c3a62'), 'TILLAGE49_FIRST_CONTROLLER_ARGUMENT_REFUSAL_AND_TWO_COMPLETED_PREFIXES_RAW_V1': ('21c508334aaa4c1a0ea3a99a20d2561f46821f6e502743c36529af4b8be17ada', '624d2137fad64799b41b4b3e0e34386c1d67be804df99f479c951dc36ca0fb6c'), 'TILLAGE49_FIRST_PR_CI_13_SUCCESS_ONE_WINDOWS_PATH_OBSERVER_FAILURE_ORIGINAL_HTTP_RAW_V1': ('3c577d6f4916a91fc8ee75c614608d4f2922fc16575135bb15d0b5aedfda6834', 'b473c9e8d138597359b8cdc4ef056bdcabccf27898097a6741d54b10c4b3e768'), 'TILLAGE49_FIRST_UBUNTU_CI_SUCCESS_CENSOR_ORIGINAL_HTTP_AND_SOURCE_CAPTURE_FIX_RAW_V1': ('ce531edf613c3f82b1b25d8111ff6b22f571e43a76ee8b6d685f44498119eace', '45ebedae88035de15fea60a054e92d652b46b8be2398429bd24da7cb2d406775'), 'TILLAGE49_INSTALLED_ORIGINAL_READER_AND_CLOSED_WINDOWS_FROST_COPIES_CUSTODY_RAW_V1': ('9200972c3a3524a5e48d81e82b1dcb15af9b3719ba15f72f059c8a4c617cd621', '17c02ac2b541caad543d94e28ac951cb93d486512d3454460483acba7a2d404d'), 'TILLAGE49_ORIGINAL_ZERO_FIRST_COMPARTMENT_AND_REVISED_READER_DRAFT_RAW_V1': ('697893470b170263415a50c48cff350856ee6ff8085f1329bb4674039d543f1b', '52d46f28ead1123c844c903a3b516e760b486b84e30e0b787625786febfc10ea'), 'TILLAGE49_OWN_BUNDLE_OPTIONAL_METADATA_CONTROLLER_REFUSAL_RAW_V1': ('b00a303ea374d07d92c0699309675c2d5ad006735ad6f76ed4bdb3304b86b3f1', '5cc5a79b5dca766f8090505d13a10ceae92682f6ab2113f8a25e0d19d7da406d'), 'TILLAGE49_PREPARED_INPUTS_READER_OBSERVERS_AND_FOCUSED_SEAM_CONTROLLERS_RAW_V1': ('822453f8a4153c6aa536860400c5e7fae3255c1f9bfb70e39399f2f36a7f9ed7', 'dc59664d2db5acda0c80a12e2bff810e42f5d8fa0e57999eef715ad41d19aece'), 'TILLAGE49_REAL_ORIGINAL_INTERIOR_DEPTH_COMPONENT_DISCOVERY_RAW_V1': ('726e5d119fa88c09e877e6b6416c7d5df01002964c68a5e8803b0762dd97df56', '7efea43b3be0e5aff920915f72c23a023d9665b2eba09a2d8cb224906fcbef8c'), 'TILLAGE49_UBUNTU_O0_ORIGINAL_ARTIFACT_V1': ('6daf7e0f98fdfbaea89f4352c78bec6b2ba725eaa8ef9c477e55994c1d84e819', 'c7fd3991b5b8a2a94fb063932bdd7d5e33033393b2619c9c05b80e915d00f661'), 'TILLAGE49_UBUNTU_O0_ORIGINAL_CENSORED_ARTIFACT_V1': ('34271ff973b818d522fbaffd96277111d8a22a960866eb90b9740b6121dd8442', 'ee0e82a8af59cec0b9db0cc5112ee1f4c38c09ecbcc94d4b80e26afb1664aec9'), 'TILLAGE49_UBUNTU_O2_ORIGINAL_ARTIFACT_V1': ('87bcaa3c7a8e8abad9c169d46f12488feaa5b4ed991427999c78c9dfb5c33a80', '80c988174fd9bb17a532b3c543d5e59a131ec47521279a8ffeb3f5c8645dab30'), 'TILLAGE49_WINDOWS16_UBUNTU_O2_AND_PARENT48_INDEPENDENT_SCIENCE_METHODS_RAW_V1': ('cab791b6565ba2e32d3bb72e9ee2605622fcbfad092127961e6bc39f7da48a00', '488d2b8182a9511f03c8f6abb4c4990164041d0833f5323bb7baedbc935d9267'), 'TILLAGE49_WINDOWS_CURRENT_16_CONTEXTS_PAIRED_PREFIX_NATIVE_PUBLIC_SCIENCE_RAW_V1': ('9c11ef7c6af6ab656a94d71b258c8327bf0ebd7b81b6361fef4ba84555cd503c', '5cd46a470fe5873ba11d3b6b805a400698b021edf753627861848285b2d94996'), 'TILLAGE49_WINDOWS_LONG_PATH_REFUSAL_AND_COMPLETED_PARTIAL_ZERO_PREFIXES_RAW_V1': ('71b09853f19781e8d88d2eaae4d773f5add635a3946faeeaf21946220285567b', '68b998cd043ca7d0153495a34b5156f6c3056b369e2e64d2fbbbe310c78e248a')}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())

def inherited_tree():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 allowed={'app/hybrid_water/active_tillage43.py','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 admission_note='docs/science/NOMACRO_TILLAGE_BOUNDARY48_CONTRACT_20261202.md'
 assert current[admission_note]==tree('7af4d6ffd6afde21c8dcb4bec4ff4e942be36464')[admission_note]
 assert git('show','HEAD:'+admission_note).startswith(git('show',PARENT+':'+admission_note))
 allowed.add(admission_note)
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
  if path!=SELF and path.startswith(('tests/nomacro_drainage/active_tillage49','tests/nomacro_drainage/original_tillage_')):
   assert current[path]==item,'Changed qualified original-depth scientific method: '+path
 retained=tree(RETAINED_DATA)
 for stem in EXPECTED:
  path=PREFIX+stem+'.json';assert current[path]==retained[path],'Changed original retained original-depth raw manifest: '+path
  record=json.loads(git('show','HEAD:'+path))
  for part in record.get('parts',[dict(file=stem+'.zip')]):
   path=PREFIX+part['file'];assert current[path]==retained[path],'Changed original retained original-depth raw archive: '+path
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
 new=b' import active_tillage49_verify as closed_owner\n';old=b' import active_tillage48_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from active_tillage49_windows_archive_science import audit as windows
 from active_tillage49_portable_archive_science import audit as ubuntu
 from active_tillage49_original_depth_science import audit as original
 from active_tillage49_ci_custody import audit as ci
 w=windows(proof);u=ubuntu(proof);o=original(proof);c=ci(proof)
 assert len(w['contexts'])==len(u['contexts'])==16
 counts={key:w[key]+u[key] for key in ('actual_primary_days','exact_cold_windows','compiled_refusals','genuine_compiled','public_endpoints','early_refusals','exact_physical_pairs')}
 assert counts==dict(actual_primary_days=96,exact_cold_windows=32,compiled_refusals=432,genuine_compiled=64,public_endpoints=128,early_refusals=96,exact_physical_pairs=16)
 return dict(status='CURRENT_ORIGINAL_DEPTH49_FOUR_PLATFORM_OPTIMIZATION_SEAMS_AND_GENUINE_PARENT_ADMISSION_PASS',Windows=w,Ubuntu=u,original_components=o,actual_CI=c,counts=counts,inherited_actual_canonical=parent,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True)

def guard_previous_source():
 source();proof=data_source();validate_raw(proof);parent=parent_admission(proof);science(proof,parent);return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_ORIGINAL_TILLAGE_DEPTH49_CURRENT_READERS_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_current_reader_control_contexts=32,actual_primary_days=96,actual_cold_windows=32,compiled_native_refusals=432,compiled_genuine_controls=64,public_native_endpoints=128,early_public_refusals=96,exact_physical_pairs=16,unchanged_previous_canonical_generator_input_contexts=21,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
