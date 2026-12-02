"""Current multi-type owner; genuine prior admission and original raw identities stay literal."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage45_parent_admission import parent_admission
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/active_tillage45_verify.py'
PARENT='c56816e33e831470cf1ece797b49ca45b60bd067'
EMISSION_SOURCE='766a78003108234ca8e13bddb8c0ef6d99d74ab3'
SCIENTIFIC_SOURCE='dba28dc6ab07ed40d7feec6c18d8eaa6f0aa87a6'
SEALED='0000000000000000000000000000000000000000'
EXPECTED={'TILLAGE45_QUALIFICATION_CI_CUSTODY_RAW_V1': ('afd84746dc674933aa9382040a8be663d995c1ef4f673ff42c9e12f61d9af51d', '20ed55433b73bf177debb29e8f96c4413dfcf6843bdfb658997fbf5893942c07'), 'TILLAGE45_UBUNTU_O0_CONTROLS_ORIGINAL_V1': ('1ed51d754d38c1f96e5a39349e9f675eeb6331663bbc722513132a1888fabb2a', '8129100c538e8a18e5432836798aa1d7af5a7ea6b61cc109e5c01e20915320e0'), 'TILLAGE45_UBUNTU_O0_ORIGINAL_ARTIFACT_V1': ('9d4c42cd932c02c7bee9b5622d6dd74f3570c0ec45184e6bff03ada9acaff4d9', 'e769c15b211280d4bae0ab412e293f2b448de527eaf0be53231911c15708051c'), 'TILLAGE45_UBUNTU_O2_CONTROLS_ORIGINAL_V1': ('0ffa21f5a356a1769c602f332cf7e2b83c0367223116354ddf2871079dbe87ab', '740c8a183e0ae799c5c51e7b622f30f877427b3f5f57c1eeb590b19e33de0e65'), 'TILLAGE45_UBUNTU_O2_ORIGINAL_ARTIFACT_V1': ('03cddf0365de98b7d511caa14eb99ea652b94d8896863086b0eda974ec2a921a', 'b2b8f047373401f7d4d59fb91844b9353798eb084791589b9cf134e54444227f'), 'TILLAGE45_WINDOWS_O0_HOST_COHORT_RAW_V1': ('050019a2757dc475d5b6feecb9568834af482b17a7e03fd0e6fe832949e659ad', 'b74a265a633b698c7d4569172c2965cfa3396c5a5e5a312e38aac78a55839677'), 'TILLAGE45_WINDOWS_O2_HOST_COHORT_RAW_V1': ('40442778cf3b91b56b7c65b3e9b01c5009ab6ca4ccc16595622a748059d1d774', '02b45af74744d968e0ee008ce22acd3d0d11cb7ba23571346c3f56163ae374a0'), 'TILLAGE45_WINDOWS_TARGETED_CONTROLS_RAW_V1': ('0c6fb7659eaa20f3a36b1a19e1a0a26b4c5e6955c2037e51a61828a8cfd69ac8', '87ce5895ebd4d13fdd2e87e6ff32f1b71c6a111aaf4a570706ebbf9b33c93caa')}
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
 return dict(actual_first_compiled_source=EMISSION_SOURCE,subsequent_production_source_unchanged=True,sole_production_delta='Uniform complete first-two-horizon input admission with contiguous repeated coefficient slices; unchanged original physical equations and native format',physical_reference_equations_or_nraidt_substitution_changed=False,old_SOURCE_BUILD_or_native_rebound=False)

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
 physical=inverse()
 for path,item in tree(SCIENTIFIC_SOURCE).items():
  if path.startswith('tests/nomacro_drainage/active_tillage45'):
   assert current[path]==item,'Changed qualified two-horizon scientific method: '+path
 retained=tree('67cd76c381a15e95a3f04ad2d2d023c85059bbbd')
 for path in retained:
  if path.startswith(PREFIX+'TILLAGE45_'):assert current[path]==retained[path],'Changed original retained two-horizon raw evidence: '+path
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
 new=b' import active_tillage45_verify as closed_owner\n';old=b' import active_tillage44_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from active_tillage45_host_archives import host_cohorts
 from active_tillage45_control_science import audit
 host=host_cohorts(proof);assert (host['contexts'],host['primary_days'],host['exact_cold_windows'])==(28,980,116)
 controls=audit(proof);assert controls['platforms']==['Windows','Ubuntu'] and (controls['compiled_native_refusals'],controls['public_interface_endpoints'],controls['early_whole_public_refusals'])==(156,64,48) and controls['unchanged_one_horizon_programs']==14
 with ExitStack() as stack:
  ci=Archive(proof,'TILLAGE45_QUALIFICATION_CI_CUSTODY_RAW_V1',stack);custody=json.loads(ci.get('TILLAGE45_QUALIFICATION_CI_CUSTODY_V1.json'));assert len(custody['jobs'])==4 and custody['decoded_text_not_claimed_as_direct_HTTP_response']
  for item in custody['jobs']:
   runraw=ci.get('TILLAGE45_QUALIFICATION_RUN_'+str(item['run'])+'_ORIGINAL_API_V1.json');jobraw=ci.get('TILLAGE45_QUALIFICATION_JOB_'+str(item['job'])+'_ORIGINAL_API_V1.json');r,j=json.loads(runraw),json.loads(jobraw)
   assert SHA(runraw)==item['actual_run_api_sha256'] and SHA(jobraw)==item['actual_job_api_sha256']
   assert r['conclusion']==j['conclusion']=='success' and j['run_id']==r['id']==item['run'] and j['id']==item['job'] and r['head_sha']==j['head_sha']==item['actual_source']
   log=ci.get(item['decoded_UTF8_payload']);assert SHA(log)==item['sha256'] and len(log)==item['bytes'] and log.decode('utf-8').startswith('\ufeff') and item['actual_source'].encode() in log
   assert item['original_HTTP_log_bytes_claimed'] is False and item['decoded_text_normalized'] is False
   assert not git('diff','--name-only',item['actual_source'],'HEAD','--','app','src','tools','reference')
 return dict(status='TWENTY_EIGHT_GENUINE_TWO_HORIZON_HOST_CONTEXTS_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_host=host,actual_native_public_and_source_bridges=controls,qualification_CI=custody,inherited_actual_canonical=parent,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True)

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
 return dict(status='BOUNDED_UNIFORM_TWO_HORIZON_TILLAGE_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,actual_host_contexts=28,actual_primary_days=980,actual_cold_windows=116,compiled_native_refusals=156,public_native_endpoints=64,early_public_refusals=48,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
