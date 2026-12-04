"""Current58 source and immutable selected dual-host calendar qualification owner."""
import hashlib,json,re,subprocess,sys
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from coefficient58_parent_admission import parent_admission
from coefficient58_source_inheritance import audit as source_inverse,PROGRAM_FILES
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/coefficient58_verify.py'
PARENT='e3ec4954002fdb4e2e33f6315ccd156981a76cdf'
QUALIFIED_DATA='7ff38807416edb6798100cafc94054820b186804'
QUALIFIED_METHOD_SOURCE='40df08b7040720af1e6ecf46d312413ea0ecbf54'
RECEIPT_SHA256='04605eff42c558d748158a003814652edfad541fcfc74f91a9f7f937bce1739c'
SEALED='df6356f59974cd0a03ad088878049910e0eb4126'
REPORT_STATUSES={'COEFFICIENT58_INDEPENDENT_FOUR_HOST_TRACKED_GIT_SCIENCE_V1.json':'ALL24_ORIGINAL_CALENDAR58_HOST_CONTEXTS_CURRENT_TRACKED_METHODS_INDEPENDENT_RAW_GIT_NATIVE_CONSTITUTIVE_COLD_AND_PUBLIC_SCIENCE_PASS_NOT_ADMITTED','COEFFICIENT58_INDEPENDENT_EXTRAS_AND_SOURCE37_GIT_SCIENCE_V2.json':'CURRENT58_ORIGINAL_MONTHLY_GROWTH_COHERENT_REFUSALS_37_SOURCE_CONTRACTS_AND_TRUE57_ADMISSION_INDEPENDENT_GIT_SCIENCE_PASS_NOT_GLOBAL_QUALIFICATION'}
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())

def inherited_tree():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 reader='tests/nomacro_drainage/frost_boundary_git_archive.py'
 assert git('cat-file','blob','HEAD:'+reader)==git('cat-file','blob',QUALIFIED_METHOD_SOURCE+':'+reader),'Changed reviewed immutable Git reader'
 allowed=set(PROGRAM_FILES)|{reader,'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in previous:
  if path not in allowed:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 return True

def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source58 anchor not sealed'
 assert re.fullmatch('[0-9a-f]{40}',QUALIFIED_DATA) and re.fullmatch('[0-9a-f]{40}',QUALIFIED_METHOD_SOURCE),'Actual qualification58 not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
 inherited_tree()
 with ExitStack() as stack:
  archive=Archive(data_source(),'COEFFICIENT58_CURRENT_SELECTED_SCIENCE_AND_METHOD_CUSTODY_RAW_V8',stack)
  prior23=json.loads(archive.get('original-local-records/COEFFICIENT58_ACTUAL_PRIOR23_WHOLE_SOURCE_PRESERVATION_V1.json'));prior14=json.loads(archive.get('original-local-records/COEFFICIENT58_ACTUAL_CURRENT57_FOURTEEN_SOURCE_PROVIDER_PRESERVATION_V1.json'));review=json.loads(archive.get('original-local-records/COEFFICIENT58_REVIEWED_TYPED_SOURCE_AND_PRIOR23_INHERITANCE_V1.json'));physical=source_inverse(prior23,prior14,review)
 for path,item in tree(QUALIFIED_METHOD_SOURCE).items():
  if path!=SELF and path.startswith('tests/nomacro_drainage/coefficient58'):
   assert current[path]==item,'Changed actually qualified58 checkpoint method: '+path
 tracked=tracked_working_files();pending=[];observed=0
 present,metadata=working_metadata(R,tracked)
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
 route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py'
 actual,prior=git('show','HEAD:'+route),git('show',PARENT+':'+route)
 new=b' import coefficient58_verify as closed_owner\n';old=b' import coefficient57_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
 assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def validate_raw(proof):
 raw=(proof/'COEFFICIENT58_QUALIFIED_RAW_INVENTORY_V1.json').read_bytes()
 assert raw==git('show',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT58_QUALIFIED_RAW_INVENTORY_V1.json')
 inventory=json.loads(raw);assert len(inventory['archives'])==8 and inventory['receipt_sha256']==RECEIPT_SHA256
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);checked=0
 for stem,pin in inventory['archives'].items():
  manifest=(proof/(stem+'.json')).read_bytes();record=json.loads(manifest)
  parts=record.get('parts') or [dict(file=record['archive'],bytes=record['bytes'],sha256=record['sha256'])]
  assert SHA(manifest)==pin['manifest_sha256'] and record['sha256']==pin['archive_sha256'] and parts==pin['parts']
  for path in [PREFIX+stem+'.json']+[PREFIX+v['file'] for v in parts]:
   assert current[path]==qualified[path],'Changed actually qualified raw58 Git object: '+path;checked+=1
 return dict(actual_qualified_data=QUALIFIED_DATA,actual_archives=8,actual_manifest_and_part_Git_objects_checked=checked,original_SHA256_and_roles_retained=True)


def science(proof,parent):
 from decimal import Decimal
 raw=(proof/'COEFFICIENT58_QUALIFICATION_RECEIPT_V1.json').read_bytes();receipt=json.loads(raw);assert SHA(raw)==RECEIPT_SHA256 and raw==git('cat-file','blob',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT58_QUALIFICATION_RECEIPT_V1.json')
 assert receipt['status']=='BOUNDED_CALENDAR58_CURRENT_SOURCE_SELECTED_DUAL_HOST_SCIENCE_PASS_CANONICAL_ADMISSION_PENDING' and receipt['actual_checkpoint_method_source']==QUALIFIED_METHOD_SOURCE and receipt['parent_actual_canonical']==parent['actual_parent']==PARENT and not receipt['canonical_admission']
 keys=['current_primary_contexts','current_primary_context_days','current_context_cold_windows','additional_Windows_AGE_growth_continuation_primary_days','additional_Windows_AGE_growth_cold_windows','additional_enabled_monthly_CDE_primary_days','additional_enabled_monthly_CDE_cold_windows','total_current_claim_primary_days','total_current_claim_cold_windows','current_compiled_input_refusals','current_compiled_state_refusals','additional_coherent_public_native_refusals','current_compiled_genuine_controls','current_valid_alternative_dynamic_states','current_early_public_structural_refusals','current_public_endpoints','actual_native_law_node_observations']
 assert tuple(receipt[k] for k in keys)==(24,192,48,37,2,4,1,233,51,408,36,2,96,24,384,200,24634)
 assert len(receipt['current_selected_contexts'])==24 and sum(v['days'] for v in receipt['current_selected_contexts'])==192 and len(receipt['qualified_raw_records'])==8
 for key in ('maximum_daily_water_cm','maximum_every_prefix_water_cm','maximum_daily_CDE_mg_cm2','maximum_every_prefix_CDE_mg_cm2'):assert Decimal(receipt[key])<=Decimal('1e-10')
 assert receipt['water_and_CDE_owning_absolute_limit']==1e-10 and not receipt['physics_or_numeric_acceptance_limits_relaxed'] and not receipt['original_SOURCE_BUILD_checkpoint_or_failure_roles_rewritten']
 assert receipt['inherited_source_only_predecessor_contexts']==37 and receipt['excluded_tillage9_model_periods']==0 and receipt['first_observed_subdaily_biomass_change_day']==41 and receipt['native_temperature_change_observed']
 assert receipt['original_17_native_initializers_reexecuted']==receipt['original_40_Windows_O2_primary_days_reexecuted']==0 and receipt['original_unrecorded_timeout_native_attempt_not_reclassified'] and receipt['original_growth_through35_failure_role_preserved'] and receipt['original_SWCSV0_disabled_output_not_enabled_output_proof']
 reports={}
 with ExitStack() as stack:
  a=Archive(proof,'COEFFICIENT58_CURRENT_SELECTED_SCIENCE_AND_METHOD_CUSTODY_RAW_V8',stack)
  for name in a.names:a.get(name)
  assert a.get('original-local-records/COEFFICIENT58_QUALIFICATION_RECEIPT_V1.json')==raw
  for name,digest in receipt['independent_reports_sha256'].items():
   body=a.get('original-local-records/'+name);assert SHA(body)==digest;value=json.loads(body);assert value['compiler_executions']==value['model_executions']==0 and not value['blocked_calls'] and value['status']==REPORT_STATUSES[name];reports[name]=value
  for name,item in receipt['actual_executed_method_custody'].items():
   source=item['actual_executed_source'];path='tests/nomacro_drainage/'+name;body=a.get('actual-committed-methods/'+source+'/'+path);assert SHA(body)==item['indexed_sha256'] and body==git('cat-file','blob',source+':'+path)==git('cat-file','blob','HEAD:'+path)
  base=reports['COEFFICIENT58_INDEPENDENT_FOUR_HOST_TRACKED_GIT_SCIENCE_V1.json'];extra=reports['COEFFICIENT58_INDEPENDENT_EXTRAS_AND_SOURCE37_GIT_SCIENCE_V2.json'];assert len(base['contexts'])==4 and sum(len(v['result']['contexts']) for v in base['contexts'])==24
  assert {(v['actual_host'],v['optimization']) for v in base['contexts']}=={('Windows','O0'),('Windows','O2'),('Linux','O0'),('Linux','O2')}
  assert extra['monthly']['new_primary_days']==4 and extra['growth']['additional_primary_days']==37 and extra['growth']['total_primary_days']==45 and len(extra['growth']['cold'])==2 and len(extra['coherent_public_refusals'])==2 and extra['source37']['source_only_predecessor_contexts']==37
  assert extra['actual_canonical57_admission']['actual_parent']==PARENT and not extra['actual_canonical57_admission']['old_frozen_owner_executed_on_current_HEAD']
  original_observer=json.loads(a.get('original-local-records/COEFFICIENT58_INDEPENDENT_EXTRAS_AND_SOURCE37_GIT_SCIENCE_V1.json'));assert original_observer['status']=='FAILED_CURRENT58_EXTRA_OR_SOURCE_ARCHIVE_OBSERVER_NOT_A_MODEL_REFUSAL' and SHA(a.get('original-local-records/COEFFICIENT58_INDEPENDENT_EXTRAS_AND_SOURCE37_GIT_SCIENCE_V1.json'))==extra['actual_original_observer_failure_sha256']
 return dict(qualification_receipt=receipt,scientific_inheritance='ACTUALLY_READ_GIT_BYTES_EXACT_EXECUTED_METHODS_TYPED_SOURCE_AND37_PROVIDER_CONTRACTS',independent_reports_checked=len(reports),prior_actual_canonical=PARENT,old_frozen_owner_executed=False,compiler_executions=0,model_executions=0)
def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(git('rev-parse','HEAD').decode().strip());checked=science(proof,parent)
 return dict(status='BOUNDED_CALENDAR58_CURRENT_SOURCE_SELECTED_DUAL_HOST_ARCHIVED_SCIENCE_AND_TRUE57_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_primary_days=233,actual_cold_windows=51,compiled_native_control_refusals=444,additional_coherent_public_native_refusals=2,compiled_genuine_controls=96,valid_other_native_dynamic_states=24,public_native_endpoints=200,early_public_refusals=384,source_only_prior_contexts_preserved=37,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))

