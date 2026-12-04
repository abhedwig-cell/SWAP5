"""Current59 source owner; immutable actual four-host science and true58 admission."""
import hashlib,json,re,subprocess,sys
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from coefficient59_parent_admission import parent_admission
from coefficient59_source_inheritance import audit as source_inverse,PROGRAM_FILES
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/';SELF='tests/nomacro_drainage/coefficient59_verify.py'
PARENT='1d2a926f014a3bcc7abc9c1b3eceb5ddc16cbea4'
QUALIFIED_DATA='0500afd9c9ce9795ef608cc7fb0cba83d1c01d3c'
QUALIFIED_METHOD_SOURCE='d06a03581aa80bd4b877cc170628c87511ebcc04'
BASE_METHOD_SOURCE='912370d5b0e6972c56ece69668cb603e7569c7cb'
RECEIPT_SHA256='fd88463a208a720077cd8569e9355d2edc7b9be67daf590c0187fa4c87569004'
SEALED='5372e5e95c1fd410b9ec357fbf0ff22bbe8bc104'
SCIENCE_ARCHIVE='COEFFICIENT59_CURRENT_QUALIFIED_SCIENCE_AND_METHOD_CUSTODY_RAW_V6'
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
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source59 anchor not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys();inherited_tree()
 with ExitStack() as stack:
  custody=Archive(data_source(),CUSTODY_ARCHIVE,stack);initial=Archive(data_source(),INITIAL_ARCHIVE,stack)
  review=json.loads(custody.get('original-records-and-controllers/COEFFICIENT59_CURRENT_PHYSICAL_AND_LAW_METHOD_INVERSE_V2.json'))
  prior=json.loads(initial.get('original-records/COEFFICIENT59_CURRENT_SIX_PRIOR58_SOURCES_O2_V1.json'));interfaces=json.loads(initial.get('original-records/COEFFICIENT59_SOURCE_ONLY_INTERFACES_O0_V2.json'));physical=source_inverse(review,prior,interfaces)
 for path,item in tree(QUALIFIED_METHOD_SOURCE).items():
  if path!=SELF and path.startswith('tests/nomacro_drainage/coefficient59'):assert current[path]==item,'Changed actually qualified59 method: '+path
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
 new=b' import coefficient59_verify as closed_owner\n';old=b' import coefficient58_verify as closed_owner\n';assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)


def validate_raw(proof):
 raw=(proof/'COEFFICIENT59_QUALIFIED_RAW_INVENTORY_V1.json').read_bytes();assert raw==git('cat-file','blob',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT59_QUALIFIED_RAW_INVENTORY_V1.json');inventory=json.loads(raw);assert len(inventory['archives'])==6 and inventory['receipt_sha256']==RECEIPT_SHA256
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);checked=0
 for stem,pin in inventory['archives'].items():
  manifest=(proof/(stem+'.json')).read_bytes();record=json.loads(manifest);assert SHA(manifest)==pin['manifest_sha256'] and record['sha256']==pin['archive_sha256'] and record['parts']==pin['parts']
  for path in [PREFIX+stem+'.json']+[PREFIX+v['file'] for v in record['parts']]:assert current[path]==qualified[path],'Changed actually qualified raw59 Git object: '+path;checked+=1
 return dict(actual_qualified_data=QUALIFIED_DATA,actual_archives=6,actual_manifest_and_part_Git_objects_checked=checked,original_SHA256_and_roles_retained=True)


def inherited_parent(proof):
 raw=(proof/'COEFFICIENT58_MERGE_RECEIPT_V1.json').read_bytes();assert SHA(raw)=='55c2eed60600fbab798701d645154f05d2e2800591d327400ab61500e4ec8a98' and raw==git('cat-file','blob','6092c776459974fedf93c51fb6582bdd2db36ec8:'+PREFIX+'COEFFICIENT58_MERGE_RECEIPT_V1.json'),'Changed actual inherited58 admission receipt'
 return parent_admission(git('rev-parse','HEAD').decode().strip())


def science(proof,parent):
 from decimal import Decimal
 raw=(proof/'COEFFICIENT59_QUALIFICATION_RECEIPT_V1.json').read_bytes();receipt=json.loads(raw);assert SHA(raw)==RECEIPT_SHA256 and raw==git('cat-file','blob',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT59_QUALIFICATION_RECEIPT_V1.json')
 assert receipt['status']=='SELECTED_CLOCK_MONTH59_FOUR_HOST_NATIVE_LAWS_MONTH_EVENT_EXACT_COLD_PUBLIC_AND_INHERITED_PARENT_QUALIFIED_CANONICAL_ADMISSION_PENDING' and receipt['actual_checkpoint_method_source']==QUALIFIED_METHOD_SOURCE and receipt['actual_base_four_host_reader']==BASE_METHOD_SOURCE and receipt['parent_actual_canonical']==parent['actual_parent']==PARENT and not receipt['canonical_admission']
 keys=['current_selected_contexts','current_primary_contexts','current_primary_context_days','current_context_cold_windows','total_current_claim_primary_days','total_current_claim_cold_windows','current_compiled_input_refusals','current_compiled_state_refusals','additional_coherent_public_native_refusals','current_compiled_genuine_controls','current_valid_alternative_dynamic_states','current_early_public_structural_refusals','current_public_endpoints']
 assert tuple(receipt[k] for k in keys)==(32,32,4,1,128,32,544,48,2,128,32,512,256) and len(receipt['qualified_raw_records'])==6
 for key in ['maximum_daily_water_cm','maximum_every_prefix_water_cm','maximum_daily_CDE_mg_cm2','maximum_every_prefix_CDE_mg_cm2']:assert Decimal(receipt[key])<=Decimal('1e-10')
 assert Decimal(receipt['water_and_CDE_owning_absolute_limit'])==Decimal('1e-10') and receipt['inherited_source_only_prior58_contexts']==6 and receipt['excluded_tillage9_model_periods']==0
 assert not receipt['physics_or_numeric_acceptance_limits_relaxed'] and not receipt['original_SOURCE_BUILD_checkpoint_or_failure_roles_rewritten'] and receipt['original_two_source_only_refusals_before_any_compiler_or_model_preserved'] and receipt['initial_biomass_not_classified_as_active_growth'] and not receipt['new59_long_active_growth_trajectory_observed_or_claimed']
 reports={}
 with ExitStack() as stack:
  a=Archive(proof,SCIENCE_ARCHIVE,stack);custody=Archive(proof,CUSTODY_ARCHIVE,stack)
  assert a.record['sha256']=='89618a1ef41ef3814601079f04f4696ddace99c03fbe91bcd8f592df3ea0d76a' and a.get('original-local-records/COEFFICIENT59_QUALIFICATION_RECEIPT_V1.json')==raw
  for name in a.names:a.get(name)
  for name,digest in receipt['independent_reports_sha256'].items():
   extra=name=='COEFFICIENT59_CURRENT_EXTRA_INDEPENDENT_GIT_SCIENCE_V1.json';store=a if extra else custody;prefix='original-local-records/' if extra else 'original-records-and-controllers/';body=store.get(prefix+name);assert SHA(body)==digest;value=json.loads(body)
   assert value['compiler_executions']==value['model_executions']==0 and not value['blocked_calls'] and value['status']==('CURRENT59_TRACKED_EXTRA_COHERENT_CI_PRIOR_SOURCES_AND_PARENT_ADMISSION_GIT_SCIENCE_PASS_NOT_ADMITTED' if extra else 'CURRENT59_TRACKED_HOST_INDEPENDENT_RAW_GIT_NATIVE_CONSTITUTIVE_MONTH_EVENT_COLD_AND_PUBLIC_SCIENCE_PASS_NOT_ADMITTED')
   assert value['actual_reader_source']==(QUALIFIED_METHOD_SOURCE if extra else BASE_METHOD_SOURCE);reports[name]=value
   if not extra:
    for path,pin in value['actual_methods'].items():
     indexed=custody.get('actual-committed-methods/'+BASE_METHOD_SOURCE+'/'+path);working=custody.get('actual-working-methods/'+BASE_METHOD_SOURCE+'/'+path);assert SHA(indexed)==pin['indexed_sha256'] and SHA(working)==pin['actual_working_sha256'] and indexed==git('cat-file','blob',BASE_METHOD_SOURCE+':'+path)==git('cat-file','blob','HEAD:'+path)
  for name in ['coefficient59_extra_archive_science.py','coefficient59_coherent_archive_science.py','coefficient59_parent_admission.py']:
   path='tests/nomacro_drainage/'+name;body=a.get('actual-committed-methods/'+QUALIFIED_METHOD_SOURCE+'/'+path);assert body==git('cat-file','blob',QUALIFIED_METHOD_SOURCE+':'+path)==git('cat-file','blob','HEAD:'+path)
  base=[v for n,v in reports.items() if n!='COEFFICIENT59_CURRENT_EXTRA_INDEPENDENT_GIT_SCIENCE_V1.json'];extra=reports['COEFFICIENT59_CURRENT_EXTRA_INDEPENDENT_GIT_SCIENCE_V1.json']['science']
  assert len(base)==4 and {(v['actual_host'],v['optimization']) for v in base}=={('Windows','O0'),('Windows','O2'),('Ubuntu','O0'),('Ubuntu','O2')} and sum(len(v['science']['contexts']) for v in base)==32
  assert len(extra['actual_coherent_public_native_refusals'])==2 and extra['actual_prior58_complete_source_provider_contexts']==6 and extra['actual_immutable58_parent']['actual_parent']==PARENT and not extra['actual_immutable58_parent']['old_frozen_owner_executed_on_current_HEAD']
 return dict(qualification_receipt=receipt,scientific_inheritance='ACTUALLY_READ_GIT_BYTES_EXACT_EXECUTED_METHODS_TYPED_SOURCE_AND_SIX_PRIOR58_PROVIDER_CONTRACTS',independent_reports_checked=len(reports),prior_actual_canonical=PARENT,old_frozen_owner_executed=False,compiler_executions=0,model_executions=0)


def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=inherited_parent(proof);checked=science(proof,parent)
 return dict(status='BOUNDED_CLOCK_MONTH59_CURRENT_SOURCE_SELECTED_DUAL_HOST_ARCHIVED_SCIENCE_AND_TRUE58_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_primary_days=128,actual_cold_windows=32,compiled_native_control_refusals=592,additional_coherent_public_native_refusals=2,compiled_genuine_controls=128,valid_other_native_dynamic_states=32,public_native_endpoints=256,early_public_refusals=512,source_only_prior_contexts_preserved=6,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True


def publication_dependencies_unchanged():
 guard_previous_source();assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90');return True


def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
