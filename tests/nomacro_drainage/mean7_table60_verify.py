"""Current60 source owner; immutable actual mean7 four-host science and true59 admission."""
import hashlib,json,re,subprocess,sys
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_table60_parent_admission import parent_admission
from mean7_table60_source_inheritance import PROGRAM_FILES
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/';SELF='tests/nomacro_drainage/mean7_table60_verify.py'
PARENT='e80305ddd399f7c8ecc95be3001bc9384505f1bc'
QUALIFIED_DATA='8d658d54cd53fea180fc0630eacafbe1939935d6'
QUALIFIED_METHOD_SOURCE='4f3d6173a0e6aed16077b13c46c324cb5e108925'
BASE_METHOD_SOURCE='4f3d6173a0e6aed16077b13c46c324cb5e108925'
RECEIPT_SHA256='f92f35cbd27b9431d511335c502b4283f3083613610a573182349d80d459a7aa'
SEALED='72795db062f65275d040a88c3d56f64c7cbfe5b0'
SCIENCE_ARCHIVE='SWKMEAN60_QUALIFIED_INDEPENDENT_SCIENCE_METHODS_PARENT_AND_OBSERVER_FAILURE_CUSTODY_RAW_V6'
CUSTODY_ARCHIVE='COEFFICIENT59_CURRENT_FOUR_HOST_SCIENCE_ORIGINAL_CI_AND_COHERENT_RAW_V5'
INITIAL_ARCHIVE='COEFFICIENT59_INITIAL_ORIGINAL_INPUTS_SOURCE_REFUSALS_AND_INHERITANCE_RAW_V1'
SHA=lambda b:hashlib.sha256(b).hexdigest();git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def inherited_tree():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 allowed=set(PROGRAM_FILES)|{'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in previous:
  if path not in allowed:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 return True


def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source60 anchor not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys();inherited_tree()
 with ExitStack() as stack:
  a=Archive(data_source(),SCIENCE_ARCHIVE,stack);physical=inheritance(a)
 for path,item in tree(QUALIFIED_METHOD_SOURCE).items():
  if path!=SELF and path.startswith('tests/nomacro_drainage/mean7_table60'):assert current[path]==item,'Changed actually qualified59 method: '+path
 tracked=tracked_working_files();pending=[];observed=0;present,metadata=working_metadata(R,tracked)
 for path,(mode,kind,digest) in current.items():
  assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
  if path!=SELF:assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
  if not present[path]:continue
  raw=(R/path).read_bytes()
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,SHA(raw)))
  observed+=1
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$";after,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('cat-file','blob','HEAD:'+SELF));before,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('cat-file','blob',SEALED+':'+SELF));assert n==m==1 and after==before,'Changed current source-owner body'
 attrs,attribute_commands=source_attributes(R,[p for p,_,_ in pending]);unusual=[]
 for path,digest,original in pending:
  raw=(R/path).read_bytes();assert SHA(raw)==original
  if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
 eols,commands=actual_eol_inventory([p for p,_,_ in unusual])
 for path,digest,original in unusual:
  raw=(R/path).read_bytes();assert SHA(raw)==original;original_git_payload(raw,path,digest,eols)
 route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py';actual,prior=git('cat-file','blob','HEAD:'+route),git('cat-file','blob',PARENT+':'+route)
 new=b' import mean7_table60_verify as closed_owner\n';old=b' import coefficient59_verify as closed_owner\n';assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)


def inheritance(a):
 review=json.loads(a.get('original-records/SWKMEAN60_SOURCE_INVERSE_AND_PRIOR59_BINDING_V1.json'));emitted=json.loads(a.get('original-records/SWKMEAN60_PRIOR59_SOURCE_ONLY_CONTRACTS_V1.json'))
 assert review['status']=='CURRENT60_ADDITIVE_PRODUCTION_INVERSE_AND_EIGHT_TRUE59_GENERATED_PROVIDER_INPUT_POLICY_CONTRACTS_PASS' and review['actual_parent']==PARENT and len(review['source_only_prior_contexts'])==8
 assert set(review['production_files'])==PROGRAM_FILES
 for path,item in review['production_files'].items():
  raw=git('cat-file','blob','HEAD:'+path);assert SHA(raw)==item['sha256'] and raw==git('cat-file','blob',review['actual_reviewed_production_source']+':'+path)
  if item.get('new_module'):continue
  inverse=raw.decode()
  for block in item['exact_additions']:assert inverse.count(block)==1;inverse=inverse.replace(block,'',1)
  assert inverse.encode()==git('cat-file','blob',PARENT+':'+path)
 assert emitted['compiler_executions']==emitted['model_executions']==0 and not emitted['blocked_calls'] and len(emitted['contexts'])==8
 old=json.loads(git('cat-file','blob','03df250413643210457358e1d8358a1f6c4d32eb:'+PREFIX+'COEFFICIENT59_WINDOWS_O0_ORIGINAL_NATIVE_PUBLIC_AND_COLD_RAW_V1.json'))
 for i,row in enumerate(emitted['contexts']):
  e=row['emission'];assert e['actual_head']==emitted['actual_source'] and e['compiler_executions']==e['model_executions']==0
  prior=review['source_only_prior_contexts'][i];assert prior['name']==row['name'] and prior['complete_generated_sources_equal'] and prior['provider_object_and_module_bytes_equal'] and prior['input_and_numerical_policy_equal']
  base='original-Windows-O0-builds/c'+str(i)+'/bundle/'
  assert old['members'][base+'BUILD.json']['sha256']==prior['actual_prior_BUILD_sha256']
  for name,pin in e['generated'].items():
   raw=a.get('actual-prior59-source-only-emission/c'+str(i)+'/'+name);assert SHA(raw)==pin==old['members'][base+name]['sha256']
 assert not git('diff','--name-only',emitted['actual_source'],'HEAD','--','src','app','tools','reference')
 return review


def validate_raw(proof):
 raw=(proof/'SWKMEAN60_QUALIFICATION_RECEIPT_V1.json').read_bytes();assert SHA(raw)==RECEIPT_SHA256 and raw==git('cat-file','blob',QUALIFIED_DATA+':'+PREFIX+'SWKMEAN60_QUALIFICATION_RECEIPT_V1.json')
 q=json.loads(raw);current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);checked=0
 assert len(q['qualified_raw_records'])==6
 for stem,pin in q['qualified_raw_records'].items():
  body=(proof/(stem+'.json')).read_bytes();v=json.loads(body);assert SHA(body)==pin['manifest_sha256'] and v['sha256']==pin['sha256'] and v['parts']==pin['parts']
  for path in [PREFIX+stem+'.json']+[PREFIX+p['file'] for p in v['parts']]:assert current[path]==qualified[path],'Changed actually qualified mean7 raw Git object: '+path;checked+=1
 return dict(actual_qualified_data=QUALIFIED_DATA,actual_archives=6,actual_manifest_and_part_Git_objects_checked=checked,original_SHA256_and_roles_retained=True)


def science(proof,parent):
 from decimal import Decimal
 raw=(proof/'SWKMEAN60_QUALIFICATION_RECEIPT_V1.json').read_bytes();q=json.loads(raw);assert SHA(raw)==RECEIPT_SHA256 and q['actual_checkpoint_method_source']==QUALIFIED_METHOD_SOURCE
 assert q['status']=='SELECTED_ORIGINAL_MEAN7_FIRST_BARE_WATER_TWO_CONTEXTS_FOUR_HOSTS_QUALIFIED_CANONICAL_ADMISSION_PENDING' and q['actual_parent_canonical']==parent['actual_parent']==PARENT
 keys=['current_contexts','current_primary_days','exact_full_native_and_original_user_output_cold_windows','compiled_native_refusals','genuine_compiled_controls','public_early_refusals','public_endpoints','public_one_day_physical_trials_separate','numeric_A_queries','numeric_A_exact_parameter_node_bits','unchanged_parent_source_only_contexts']
 assert tuple(q[k] for k in keys)==(8,32,8,216,16,216,64,32,80400,79320,8)
 assert max(Decimal(q[k]) for k in ['maximum_daily_water_cm','maximum_every_prefix_water_cm'])<=Decimal('1e-10') and q['water_owning_absolute_limit']=='1e-10'
 assert q['native_footer_bytes']==332 and not q['full_immutable_matrix_in_persistent_frame'] and q['original_implicit_mean7_forbidden'] and q['excluded_tillage9_model_periods']==0
 assert not q['physics_or_numeric_acceptance_limits_relaxed'] and not q['old_SOURCE_BUILD_checkpoint_or_failure_roles_rewritten'] and q['original_two_pre_READY_input_failures_retained'] and q['original_readonly_probe_Exit100_observer_failure_retained'] and q['independent_reader_metadata_failures_retained']
 reports={}
 with ExitStack() as stack:
  a=Archive(proof,SCIENCE_ARCHIVE,stack);assert a.record['sha256']=='3e811f133c8b35a76c08a9b394e11a0299f6a692f6371db916ebf5610ce63347' and a.get('original-records/SWKMEAN60_QUALIFICATION_RECEIPT_V1.json')==raw
  for name in a.names:a.get(name)
  for name,pin in q['independent_reports_sha256'].items():
   body=a.get('original-records/'+name);assert SHA(body)==pin;v=json.loads(body);assert v['compiler_executions']==v['model_executions']==0 and not v.get('canonical_admission',False);reports[name]=v
  host=reports['SWKMEAN60_FINAL_ALL_HOST_INDEPENDENT_GIT_SCIENCE_V2.json'];assert host['status']=='EIGHT_ORIGINAL_MEAN7_CONTEXTS_DUAL_HOST_DUAL_OPT_INPUT_NATIVE_WATER_COLD_PUBLIC_INDEPENDENT_GIT_SCIENCE_PASS' and host['actual_reader']==QUALIFIED_METHOD_SOURCE
  assert {(v['host'],v['optimization']) for v in host['contexts']}=={('Windows','O0'),('Windows','O2'),('Ubuntu','O0'),('Ubuntu','O2')} and sum(len(v['contexts']) for v in host['contexts'])==8
  assert SHA(a.get('original-records/'+host['original_failed_report']))==host['original_failed_report_sha256'] and host['archive_scientific_contexts_reexecuted_in_metadata_recovery']==0
  for path,pin in host['actual_methods'].items():assert SHA(git('cat-file','blob','HEAD:'+path))==pin
  for path,item in tree(QUALIFIED_METHOD_SOURCE).items():
   if 'mean7_table60' in path and path.startswith(('app/','tests/')):assert tree('HEAD')[path]==item,'Changed actually qualified mean7 method: '+path
 return dict(qualification_receipt=q,independent_reports_checked=len(reports),prior_actual_canonical=PARENT,old_frozen_owner_executed=False,compiler_executions=0,model_executions=0)


def inherited_parent(proof):
 admission='03df250413643210457358e1d8358a1f6c4d32eb'
 raw=(proof/'COEFFICIENT59_MERGE_RECEIPT_V1.json').read_bytes()
 assert SHA(raw)=='ee9a7b59a7e0f0f6acaa42ac6b7a6bec04dad7dc1c0959b8097a9118c5401240' and raw==git('cat-file','blob',admission+':'+PREFIX+'COEFFICIENT59_MERGE_RECEIPT_V1.json'),'Changed actual inherited59 admission receipt'
 current=tree(proof.revision)
 for path,item in tree(admission).items():
  if path.startswith(PREFIX) and path not in [PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json']:assert current[path]==item,'Changed inherited59 final admission custody: '+path
 return parent_admission(git('rev-parse','HEAD').decode().strip())


def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=inherited_parent(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_ORIGINAL_MEAN7_CURRENT_SOURCE_DUAL_HOST_INPUT_NATIVE_WATER_COLD_PUBLIC_AND_TRUE59_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_primary_days=32,actual_cold_windows=8,compiled_native_control_refusals=216,compiled_genuine_controls=16,public_native_endpoints=64,early_public_refusals=216,numeric_A_queries=80400,numeric_A_exact_parameter_bits=79320,source_only_prior_contexts_preserved=8,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True


def publication_dependencies_unchanged():
 guard_previous_source();assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90');return True


def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
