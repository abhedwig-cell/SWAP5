"""Current general-calendar owner; preserve original producers and actual corrected readers separately."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage47_parent_admission import parent_admission
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/active_tillage47_verify.py'
PARENT='90e18e06c81900bc385bf6d4f5201005d5749cfa'
EMISSION_SOURCE='cb2c8f3c12d254566865b558014ad4abc9122a00'
SCIENTIFIC_SOURCE='1ed43f7ac0618458627a8223f82dde6440053fec'
SEALED='28f0eb865ec98bfb869069b55eec69dd03f4a98c'
EXPECTED={'TILLAGE47_CALENDAR_GUARD_DISCOVERY_AND_FIRST_CORRECTED_READER_RAW_V1': ('e8258c33e2a7d8ef06ce3c40944e9a9e218e1bee8a1e4279ad035d54a2b00cbf', '2fb7f73ebab438977072b7a74bff1a56387ad6540f2fac65d9c87cccdf37b450'), 'TILLAGE47_CURRENT_READER_UBUNTU_O2_ORIGINAL_FAILURE_V1': ('1bba3f37e1415bc79891bb94257f4375305f664cdc276319563dd1ddd49d37be', '61b418a3f6997ea3fbba59c5cb2c47269fc56b9ef880dbd229885b3e4d7213b8'), 'TILLAGE47_QUALIFICATION_CI_CUSTODY_RAW_V1': ('12e6a27026c95dab826fc6ae9e986c7b72042839b50bf9bf880e4dbd02b51901', '5080d8fb35349b6f360eeab99aaed8fae8e18ed44c707ad4e39fb539045661fc'), 'TILLAGE47_UBUNTU_O0_CURRENT_READER_CONTROLS_ORIGINAL_V1': ('b1afd2ffc617143bcfe9b5e98910fcd2e8e6c01ec964b1eb6a7e76e2cbf64104', 'cf86fd1800e1ec8b54a62872cd588e76e1707031d2fb8db7dcc93f1519a8aef6'), 'TILLAGE47_UBUNTU_O0_ORIGINAL_ARTIFACT_V1': ('223d63a1b9dc59cd8fd17a0bcbfb8a7e2b060e4dd3359b286dd704b896a084d4', '66d72b010c8c8f5100b17816520b294e0b809c6a8cf816ea1f8994537ee22cf2'), 'TILLAGE47_UBUNTU_O2_CURRENT_READER_CONTROLS_ORIGINAL_V1': ('b677ef5e647b82d8548ba63573c95dc606591bf157d28c9f0fe99c77dd1a23f8', '8e6c874870f50061bf089038e033ec68713ff2e62566d02ab911401f027ced93'), 'TILLAGE47_UBUNTU_O2_ORIGINAL_ARTIFACT_V1': ('4b2244dda6c4ad616e6dba113697ff34eca373bc2de0126e11f707b6db40cee9', 'c875a7441ac7746852419f05bb182f1ebf20fa735dfb74f1999df7a210d40707'), 'TILLAGE47_WINDOWS_CURRENT_READER_CONTROLS_RAW_V2': ('13d3bbcf09cca6e0582b5de9dc7f41b64c8b5bc3f2f58412d1fafa68864dc7cc', '49d64ad56d8bb0e657f297e0eb1720ebd8be30d2218bc8340e226e12ce7a9d26'), 'TILLAGE47_WINDOWS_O0_HOST_COHORT_RAW_V1': ('ef302d9b9bd075262337ea20ead077809943b11d5e6ee811acda2b058efd2bcd', '08cde35c24bc27540290f4ed8cbc3908ea1858a0e7e704638341e36e342706a2'), 'TILLAGE47_WINDOWS_O2_HOST_COHORT_RAW_V1': ('8b16fb8e703107312afd506de82ea08e7090a2d0accbd8e9d85839d5c5d73c66', 'e9d39468ad083b9ac114ba739af05ed086687e6791d4d9d180608c1d02907775')}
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
 return dict(actual_first_compiled_source=EMISSION_SOURCE,subsequent_production_source_unchanged=True,sole_production_delta='Mixed complete-horizon event prefixes with full global coefficient workspace and two complete-calendar restore guards; original physical equations and native format unchanged',physical_reference_equations_or_nraidt_substitution_changed=False,old_SOURCE_BUILD_or_native_rebound=False)

def validate_raw(proof):
 assert len(EXPECTED)==10,'Complete current raw inventory has not been sealed'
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
 physical=inverse()
 for path,item in tree(SCIENTIFIC_SOURCE).items():
  if path.startswith('tests/nomacro_drainage/active_tillage47'):
   assert current[path]==item,'Changed qualified uniform-horizon scientific method: '+path
 retained=tree('4b766e43e8164988397745205494bf07850c6162')
 for stem in EXPECTED:
  path=PREFIX+stem+'.json';assert current[path]==retained[path],'Changed original retained calendar raw manifest: '+path
  record=json.loads(git('show','HEAD:'+path))
  for part in record.get('parts',[dict(file=stem+'.zip')]):
   path=PREFIX+part['file'];assert current[path]==retained[path],'Changed original retained calendar raw archive: '+path
 parent_admission(data_source())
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
 new=b' import active_tillage47_verify as closed_owner\n';old=b' import active_tillage45_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from active_tillage47_host_archives import host_cohorts
 from active_tillage47_control_science import audit,discovery
 from active_tillage47_ci_custody import audit as ci_audit
 host=host_cohorts(proof);assert (host['contexts'],host['primary_days'],host['exact_cold_windows'])==(84,2940,684)
 controls=audit(proof);assert (controls['compiled_native_refusals'],controls['public_interface_endpoints'],controls['early_whole_public_refusals'],controls['unchanged_prior_horizon_guard_inverses'])==(708,240,180,70)
 original=discovery(proof);ci=ci_audit(proof);assert (ci['successful_jobs'],ci['preserved_original_failed_jobs'])==(4,1)
 return dict(status='EIGHTY_FOUR_ORIGINAL_CALENDAR_HOSTS_FOUR_CURRENT_READER_CONTEXTS_AND_GENUINE_PARENT_ADMISSION_PASS',actual_host=host,actual_native_public_and_source_bridges=controls,qualification_CI=ci,original_discovery_and_corrected_reader=original,inherited_actual_canonical=parent,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True)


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
 return dict(status='BOUNDED_GENERAL_CALENDAR_TILLAGE_CURRENT_READER_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,actual_host_contexts=84,actual_primary_days=2940,actual_cold_windows=684,compiled_native_refusals=708,public_native_endpoints=240,early_public_refusals=180,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
