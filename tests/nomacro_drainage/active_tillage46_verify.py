"""Current multi-type owner; genuine prior admission and original raw identities stay literal."""
import hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage46_parent_admission import parent_admission
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
R=Path(__file__).resolve().parents[2]
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/active_tillage46_verify.py'
PARENT='4847907ec058c851b08d77a8e500fb205a3a13d3'
EMISSION_SOURCE='a247550ae3aad8d3f09b4d6a8c438374708f8f26'
SCIENTIFIC_SOURCE='c00a21be200b5c539ea9faa044cd3163881cdfc9'
SEALED='53f8decc3f6e38a6390b804a7ca4ca5ee8e14a49'
EXPECTED={'TILLAGE46_ORIGINAL_INTEGER_DENSITY_REFUSAL_RAW_V1': ('f222e53f46163af61e7e9c9e5969b1b40403e8f22460be18c7ad900f3da85ee4', '610e303ff3bd65234540559e9e11314fca62a1485a784caa4f1302e89638ada1'), 'TILLAGE46_QUALIFICATION_CI_CUSTODY_RAW_V1': ('e94aa261dbdfd3b0ddded4c6ed1192c18f756b79adc18743ab48eb0ead85e787', '7fe67b84810e52945f4dafba1505dd2756e603cc452b21d7df23ec73800e699b'), 'TILLAGE46_UBUNTU_O0_CONTROLS_ORIGINAL_V1': ('99ecf3e73f501c797198ce868ec73baa6f965814a6bdaffbba7c23da86a9a801', 'c1ad94c4110a2683732d58a853ca7f9f46639893d5ec33b554eb2ff5dbc8e24c'), 'TILLAGE46_UBUNTU_O0_ORIGINAL_ARTIFACT_V1': ('07d0f5064a30597d3c239d26d98e811b4ba33d52c50464b64ac15c45d78a6d49', '5e40327294ba71d7da4c51cba74602208b0833f4ebf137de66943da3e7596c39'), 'TILLAGE46_UBUNTU_O2_CONTROLS_ORIGINAL_V1': ('e464082a36c2a2b1f566b4a4ca3e07301c2cab5007a6c8bf34054fd7673b9af5', 'ca8b360f7f36b0f74c1e4f01cc9f4597bf4dea63b06ba362082512ce58ccfd07'), 'TILLAGE46_UBUNTU_O2_ORIGINAL_ARTIFACT_V1': ('0c8f5595297015dc7426f4a99a97f93d588cb96a8178f34a2207f2d757a6b72a', '6d6f392292f2a022ffb9632bba933b8cc69cf9c5aa0393f7d5126ae64faa12b3'), 'TILLAGE46_WINDOWS_O0_HOST_COHORT_RAW_V1': ('dbbbb1f6a005542ef84a796e67c640230b4acbea6b8f7df26b04f9520d77c2f0', 'e025cf9b64cb009991870903de0cbee93fafb1dd33d408a09baea11a75e7f49a'), 'TILLAGE46_WINDOWS_O2_HOST_COHORT_RAW_V1': ('a98f3a1029e422c8c6741f24f8075270a4965bd6fceb120f8e42bc6f0a299d55', 'b1602ba092167935890206497168fe7b7122b4be424cc3e007e44f8a4a9aacff'), 'TILLAGE46_WINDOWS_TARGETED_CONTROLS_RAW_V1': ('6be39c9f474cd235ade1ac8aac220ab28b6eec585d6e92b851b4e0254784a97e', 'c757b42a63ad8921a1845851e8970252fc3a08fd766137ac7a488988cbd9e7ca')}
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
 return dict(actual_first_compiled_source=EMISSION_SOURCE,subsequent_production_source_unchanged=True,sole_production_delta='Uniform existing complete-horizon boundaries with contiguous full selected coefficient slices; unchanged original physical equations and native format',physical_reference_equations_or_nraidt_substitution_changed=False,old_SOURCE_BUILD_or_native_rebound=False)

def validate_raw(proof):
 assert len(EXPECTED)==9,'Complete current raw inventory has not been sealed'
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
  if path.startswith('tests/nomacro_drainage/active_tillage46'):
   assert current[path]==item,'Changed qualified uniform-horizon scientific method: '+path
 retained=tree('a7c3bb406c945397dd98f750dd0dcb56d92df651')
 for path in retained:
  if path.startswith(PREFIX+'TILLAGE46_'):assert current[path]==retained[path],'Changed original retained uniform-horizon raw evidence: '+path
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
 new=b' import active_tillage46_verify as closed_owner\n';old=b' import active_tillage45_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def science(proof,parent):
 from active_tillage46_host_archives import host_cohorts
 from active_tillage46_control_science import audit
 host=host_cohorts(proof);assert (host['contexts'],host['primary_days'],host['exact_cold_windows'])==(84,2940,348)
 controls=audit(proof);assert controls['platforms']==['Windows','Ubuntu'] and (controls['compiled_native_refusals'],controls['public_interface_endpoints'],controls['early_whole_public_refusals'])==(504,192,144) and controls['unchanged_prior_horizon_programs']==28
 with ExitStack() as stack:
  ci=Archive(proof,'TILLAGE46_QUALIFICATION_CI_CUSTODY_RAW_V1',stack);custody=json.loads(ci.get('TILLAGE46_QUALIFICATION_CI_CUSTODY_V1.json'));assert len(custody['jobs'])==4 and custody['decoded_text_not_claimed_as_direct_HTTP_response']
  for item in custody['jobs']:
   runraw=ci.get('TILLAGE46_QUALIFICATION_RUN_'+str(item['run'])+'_ORIGINAL_API_V1.json');jobraw=ci.get('TILLAGE46_QUALIFICATION_JOB_'+str(item['job'])+'_ORIGINAL_API_V1.json');r,j=json.loads(runraw),json.loads(jobraw)
   assert SHA(runraw)==item['actual_run_api_sha256'] and SHA(jobraw)==item['actual_job_api_sha256']
   assert r['conclusion']==j['conclusion']=='success' and j['run_id']==r['id']==item['run'] and j['id']==item['job'] and r['head_sha']==j['head_sha']==item['actual_source']
   log=ci.get(item['decoded_UTF8_payload']);assert SHA(log)==item['sha256'] and len(log)==item['bytes'] and log.decode('utf-8').startswith('\ufeff') and item['actual_source'].encode() in log
   assert item['original_HTTP_log_bytes_claimed'] is False and item['decoded_text_normalized'] is False
   payload=json.loads(ci.get('TILLAGE46_OFFICIAL_CONNECTOR_DECODED_JOB_LOGS_V1.json'));assert payload['original_HTTP_response_bytes_claimed'] is False and payload['decoded_payloads_normalized'] is False
   assert next(v['content'] for v in payload['captures'] if v['job']==item['job']).encode('utf-8')==log
   api_raw=ci.get('TILLAGE46_QUALIFICATION_RUN_'+str(item['run'])+'_ARTIFACTS_ORIGINAL_API_V1.json');assert SHA(api_raw)==item['actual_artifact_API_sha256']
   api=json.loads(api_raw);artifact=next(v for v in api['artifacts'] if v['id']==item['actual_artifact_id']);retained=Archive(proof,item['actual_artifact_stem'],stack)
   assert artifact['name']==item['actual_artifact_name'] and artifact['size_in_bytes']==retained.record['bytes'] and artifact['digest']=='sha256:'+retained.record['sha256'] and not artifact['expired']
   assert not git('diff','--name-only',item['actual_source'],'HEAD','--','app','src','tools','reference')
 with ExitStack() as stack:
  failed=Archive(proof,'TILLAGE46_ORIGINAL_INTEGER_DENSITY_REFUSAL_RAW_V1',stack);q=json.loads(failed.get('evidence/tillage46-first-host-O0-two-day-v1/RESULT.json'));build=failed.get('work/tillage46-first-host-O0-v1/bundle/BUILD.json')
  assert q['status']=='FAILED_ACTUAL_UNIFORM_HORIZON_TILLAGE_HOST_NOT_QUALIFIED' and q['actual_binary_producer_source']=='32d19a15be1bfe3b216a32c8f5dd751a962853ec' and q['actual_BUILD_sha256']==SHA(build)
  assert failed.record['physical_model_days']==0 and failed.record['original_failure_reclassified'] is False
  err=failed.get('evidence/tillage46-first-host-O0-two-day-v1/trajectory/original/swap.err');assert b'RHO_CONS' in err and b'this variable is INTEGER' in err
  daily='evidence/tillage46-first-host-O0-two-day-v1/trajectory/daily.jsonl';assert daily not in failed.names or not failed.get(daily)
  meta=json.loads(build)
  for role,digest in meta['executable_sha256'].items():assert SHA(failed.get('work/tillage46-first-host-O0-v1/bundle/day_'+role+'.exe'))==digest
 return dict(status='EIGHTY_FOUR_GENUINE_UNIFORM_HORIZON_HOST_CONTEXTS_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_host=host,actual_native_public_and_source_bridges=controls,qualification_CI=custody,original_zero_day_input_refusal_preserved_separately=True,inherited_actual_canonical=parent,synthetic_inputs_not_authentic_historical_field_case=True,no_full_qualified_periods_reexecuted=True)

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
 return dict(status='BOUNDED_UNIFORM_HORIZON_TILLAGE_NATIVE_PUBLIC_AND_TRUE_PARENT_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,inherited_default_contexts=1988,corrected_reference_contexts=12,previous_aquifer_numerical_contexts=8,actual_host_contexts=84,actual_primary_days=2940,actual_cold_windows=348,compiled_native_refusals=504,public_native_endpoints=192,early_public_refusals=144,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',global_family_and_gap_counts='UNKNOWN',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
