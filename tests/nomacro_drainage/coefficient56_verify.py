"""Current56 source and immutable dual-host coefficient qualification owner."""
import hashlib,json,re,subprocess,sys
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from coefficient56_parent_admission import parent_admission
from coefficient56_source_inheritance import audit as source_inverse,EXPECTED as PROGRAM_FILES
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/coefficient56_verify.py'
PARENT='5a81ad9260fffcb4a6636714314481a4a8f87633'
QUALIFIED_DATA='402115c6b0db73acf8c6f9f514cb12dbee397036'
QUALIFIED_METHOD_SOURCE='9233e19c2fd5c23132071fd8b06f74fcb9fe654f'
RECEIPT_SHA256='e3c4f7744a2096ebaf3ee37fdc15d96ce950846250424dc8cdd1cdc5cdb436a1'
SEALED='0e4d7626bbb60c3120220b838edc20d9601a32f6'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)
def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())

def inherited_tree():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 allowed=set(PROGRAM_FILES)|{'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in previous:
  if path not in allowed:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 return True

def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source56 anchor not sealed'
 assert re.fullmatch('[0-9a-f]{40}',QUALIFIED_DATA) and re.fullmatch('[0-9a-f]{40}',QUALIFIED_METHOD_SOURCE),'Actual qualification56 not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
 inherited_tree()
 default=git('show','HEAD:'+PREFIX+'COEFFICIENT56_WHOLE_ACTUAL_WATER55_SOURCE_EMISSIONS_V2.json');assert default==git('show',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT56_WHOLE_ACTUAL_WATER55_SOURCE_EMISSIONS_V2.json')
 physical=source_inverse(json.loads(default))
 for path,item in tree(QUALIFIED_METHOD_SOURCE).items():
  if path!=SELF and path.startswith('tests/nomacro_drainage/coefficient56'):
   assert current[path]==item,'Changed qualified composition54 method: '+path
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
 new=b' import coefficient56_verify as closed_owner\n';old=b' import coefficient55_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
 assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def validate_raw(proof):
 raw=(proof/'COEFFICIENT56_QUALIFIED_RAW_INVENTORY_V1.json').read_bytes()
 assert raw==git('show',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT56_QUALIFIED_RAW_INVENTORY_V1.json')
 inventory=json.loads(raw);assert len(inventory['archives'])==7 and inventory['receipt_sha256']==RECEIPT_SHA256
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);checked=0
 for stem,pin in inventory['archives'].items():
  manifest=(proof/(stem+'.json')).read_bytes();record=json.loads(manifest)
  assert SHA(manifest)==pin['manifest_sha256'] and record['sha256']==pin['archive_sha256'] and record['parts']==pin['parts']
  for path in [PREFIX+stem+'.json']+[PREFIX+v['file'] for v in record['parts']]:
   assert current[path]==qualified[path],'Changed actually qualified raw56 Git object: '+path;checked+=1
 return dict(actual_qualified_data=QUALIFIED_DATA,actual_archives=7,actual_manifest_and_part_Git_objects_checked=checked,original_SHA256_and_roles_retained=True)


def science(proof,parent):
 raw=(proof/'COEFFICIENT56_QUALIFICATION_RECEIPT_V1.json').read_bytes();receipt=json.loads(raw)
 assert SHA(raw)==RECEIPT_SHA256 and raw==git('show',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT56_QUALIFICATION_RECEIPT_V1.json')
 assert receipt['status']=='BOUNDED_CDE56_DUAL_HOST_SCIENTIFIC_QUALIFICATION_FROM_ACTUAL_GIT_BYTES_PASS_CANONICAL_ADMISSION_PENDING'
 assert receipt['actual_qualified_method_source']==QUALIFIED_METHOD_SOURCE and receipt['parent_actual_canonical']==PARENT and not receipt['canonical_admission']
 keys=['positive_full35_contexts','positive_primary_days','exact_native_user_output_cold_windows','compiled_input_or_malformed_refusals','compiled_constitutive_refusals','additional_coherent_public_constitutive_refusals','genuine_compiled_input_controls','genuine_constitutive_controls','valid_other_native_dynamic_states','public_structural_early_refusals','public_native_endpoints','original_initialization_component_contexts','positive_initializer_component_calls','exact_component_derivatives','standalone_compiled_input_refusals','original_small_process_compiled_failure_controls','actual_native_water_CML_CMSY_law_nodes','actual_original_analytical_temperature_law_nodes']
 assert tuple(receipt[k] for k in keys)==(24,840,72,408,24,1,48,48,24,384,192,8,16,240,128,4,29832,9944)
 assert receipt['physical_acceptance_limit_mg_cm2']==1e-10 and receipt['numerical_column_inverse_target_mg_cm2']==1e-12 and receipt['maximum_integrated_absolute_constitutive_error_mg_cm2']<=1e-10
 assert receipt['source_only_preserved_original_water55_donor_provider_contexts']==14 and receipt['source_only_preservation_compiler_or_model_executions']==0 and receipt['original_B0_stock_failure_and_pre_guard_native_readiness_gap_preserved_as_not_qualified']
 with ExitStack() as stack:
  a=Archive(proof,'COEFFICIENT56_ACTUAL_GIT_DUAL_HOST_SCIENCE_METHOD_CUSTODY_AND_RECEIPT_RAW_V5',stack)
  ci=Archive(proof,'COEFFICIENT56_UBUNTU_ORIGINAL_SOURCE_HTTP_AND_INDEPENDENT_CUSTODY_RAW_V3',stack)
  for archive in [a,ci]:
   for name in archive.names:archive.get(name)
  assert a.get('COEFFICIENT56_QUALIFICATION_RECEIPT_V1.json')==raw
  report_raw=a.get('COEFFICIENT56_ACTUAL_GIT_DUAL_HOST_SCIENCE_V1.json');report=json.loads(report_raw)
  assert SHA(report_raw)==receipt['actual_independent_report_sha256'] and report['actual_reader_source']==QUALIFIED_METHOD_SOURCE
  assert report['status']=='TWENTYFOUR_DUAL_HOST_CDE56_FULL35_FROM_ACTUAL_GIT_DECIMAL_NATIVE_CONSTITUTIVE_COLD_ORIGINAL_SOURCE_PROVIDER_HTTP_FAILURE_AND_PUBLIC_CUSTODY_PASS'
  assert len(report['Windows'])==len(report['Linux'])==2 and report['positive_full35_contexts']==24 and report['positive_primary_days']==840 and report['exact_native_user_output_cold_windows']==72
  assert report['original_B0_stock_failure_not_qualified']['maximum_integrated_absolute_constitutive_error_mg_cm2']>1e-10
  assert report['original_pre_guard_readiness_gap_not_qualified']['status']=='REAL_COMPILED_FINITE_CML_CMSY_INCONSISTENCY_REACHED_READY_GAP_NOT_QUALIFIED'
  assert report['genuine_parent55_admission']['actual_parent']==parent['actual_parent']==PARENT and report['genuine_parent55_admission']['actual_original_HTTP_logs']==39
  for name in a.names:
   if name.startswith('actual-qualified-methods/'):
    path=name[len('actual-qualified-methods/'):];assert a.get(name)==git('show',QUALIFIED_METHOD_SOURCE+':'+path)==git('show','HEAD:'+path),'Changed actually qualified56 method/source: '+path
  for context in report['Windows']+report['Linux']:
   assert len(context['positive_contexts'])==6 and context['positive_primary_days']==210 and context['exact_native_user_output_cold_windows']==18
   for value in context['positive_contexts']:
    assert len(value['exact_cold_windows'])==3 and value['independent_native_laws']['status'].endswith('_PASS')
    assert value['independent_native_laws']['maximum_integrated_absolute_constitutive_error_mg_cm2']<=1e-10
    assert value['independent_native_laws']['maximum_water_volume_error_cm']<=1e-10
  for data in [json.loads(a.get('COEFFICIENT56_FOUR_COMPONENTS_INDEPENDENT_V1.json')),report['original_Linux_components']]:
   assert len(data['contexts'])==4 and data['exact_derivative_observations']==120 and data['genuine_compiled_refusals']==64 and data['positive_component_calls']==8 and data['model_days']==0
  variants=json.loads(a.get('COEFFICIENT56_SMALL_COMPILED_VARIANT_SOURCE_CUSTODY_V1.json'));assert variants['status'].endswith('_PASS') and len(variants['contexts'])==8
  accounting=json.loads(a.get('COEFFICIENT56_PUBLIC_SUPPORT_COMPILER_ACCOUNTING_V1.json'))
  assert accounting['original_generic_zero_counter_not_inherited_as_all_compiler_absence'] and accounting['actual_new_observed_public_coherent_negative_support_C_compiles']==1
  # Original executed CI source, actual source snapshots and every artifact
  # member were independently read before this immutable inheritance boundary.
  # Here their accepted Git objects remain fixed, and the original API/HTTP
  # bytes and executed source identities are read again without model replay.
  source='14e6060da6b1207e67b3cbd7bfb21e750e72e601';run=json.loads(ci.get('COEFFICIENT56_PORTABLE_TERMINAL_RUN_ORIGINAL_API_V1.json'));jobs=json.loads(ci.get('COEFFICIENT56_PORTABLE_TERMINAL_JOBS_ORIGINAL_API_V1.json'))['jobs']
  assert run['id']==47287857987 and run['head_sha']==source and run['status']=='completed' and run['conclusion']=='success'
  assert {v['id'] for v in jobs}=={144888793270,144888793608}
  for job in jobs:
   assert job['head_sha']==source and job['conclusion']=='success' and job['status']=='completed'
   stem='COEFFICIENT56_PORTABLE_JOB_'+str(job['id'])+'_ORIGINAL_HTTP_V1';meta=json.loads(ci.get(stem+'.json'));log=ci.get(stem+'.log')
   assert SHA(log)==meta['sha256'] and len(log)==meta['bytes'] and source.encode() in log and meta['original_HTTP_log_bytes_claimed'] and meta['decoded_text_normalized'] is False
 return dict(qualification_receipt=receipt,scientific_inheritance='ACTUALLY_READ_GIT_BYTES_AND_EXACT_QUALIFIED_METHOD_CUSTODY_WITH_UNCHANGED_DEPENDENCIES',prior_actual_canonical=parent['actual_parent'],old_frozen_owner_executed=False,compiler_executions=0,model_executions=0,original_support_C_compiler_counter_error_explicitly_corrected_without_rewriting_originals=True)


def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(git('rev-parse','HEAD').decode().strip());checked=science(proof,parent)
 return dict(status='BOUNDED_CDE56_CURRENT_SOURCE_DUAL_HOST_ARCHIVED_SCIENCE_AND_TRUE55_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_primary_days=840,actual_cold_windows=72,compiled_native_refusals=432,additional_coherent_public_native_refusals=1,compiled_genuine_controls=96,valid_other_native_dynamic_states=24,public_native_endpoints=192,early_public_refusals=384,original_initializer_component_contexts=8,positive_initializer_component_calls=16,exact_derivative_observations=240,standalone_input_refusals=128,original_small_process_compiled_failure_controls=4,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))

