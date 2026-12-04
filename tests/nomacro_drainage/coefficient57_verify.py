"""Current57 source and immutable selected dual-host process qualification owner."""
import hashlib,json,re,subprocess,sys
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from coefficient57_parent_admission import parent_admission
from coefficient57_source_inheritance import audit as source_inverse,EXPECTED as PROGRAM_FILES
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/coefficient57_verify.py'
PARENT='33000391f7a654756ba63d07b06fd9730536bb08'
QUALIFIED_DATA='48bf6d200952440b48acaa0209ee6242fd00eb28'
QUALIFIED_METHOD_SOURCE='967fcc907bca30845336e1245e46430e4998ad15'
RECEIPT_SHA256='67476b85f097d5185b024094b41a477cb6ba6d047d5dab03bf908198d883d0b6'
SEALED='c91d11f3dc95394d3d000ffed3be89ec72a6aa32'
REPORT_STATUSES={'COEFFICIENT57_INDEPENDENT_ARCHIVE_SCIENCE_V1.json': 'ALL28_ORIGINAL_PROCESS57_HOST_CONTEXTS_INDEPENDENT_ARCHIVE_SCIENCE_PASS_NOT_ADMITTED', 'COEFFICIENT57_INDEPENDENT_COHERENT_AND_GIT_BINDING_V1.json': 'ALL28_INDEPENDENT_MATH_BOUND_TO_ACTUALLY_READ_GIT_ORIGINAL_LINUX_PARTS_HTTP_AND_TWO_COHERENT_REFUSALS_PASS', 'COEFFICIENT57_EXTENDED_INDEPENDENT_SCIENCE_V1.json': 'EIGHT_ORIGINAL_EXTENDED57_CONTEXTS_INDEPENDENT120_NATIVE_WATER_CDE_COLD_PUBLIC_AND_SOURCE_CUSTODY_PASS_NOT_ADMITTED', 'COEFFICIENT57_EXTENDED_GIT_AND_COHERENT_BINDING_V1.json': 'EXTENDED57_ORIGINAL_GIT_PORTABLE_BYTES_SOURCE_METHODS_AND_CURRENT_COHERENT_PUBLIC_REFUSAL_INDEPENDENTLY_PASS', 'COEFFICIENT57_AGE_GROWTH_INDEPENDENT_GIT_SCIENCE_V1.json': 'BOTH_ORIGINAL_AGE_GROWTH_CONTINUATIONS_NATIVE_MOMENT_EFFLUENT_WATER_AND_EXACT_COLD_FROM_GIT_PASS', 'COEFFICIENT57_ACTUAL_ACTIVE_REGIMES_INDEPENDENT_V1.json': 'ALL_EIGHT_CURRENT_EXTENDED_REGIMES_ACTUAL_GROWTH_UPTAKE_TEMPERATURE_AND_LITERAL_STRESS_OBSERVED_PASS', 'COEFFICIENT57_NEAREST_V4_TYPED_SOURCE_AND_INHERITANCE_V1.json': 'CURRENT_REVIEWED_PROCESS57_TYPED_SOURCE_AND_23_GENUINE_PRIOR_PROVIDER_PRESERVATIONS_PASS', 'COEFFICIENT57_NEAREST_ORIGINAL14_PROVIDER_PRESERVATION_V1.json': 'CURRENT_NEAREST_V3_FOURTEEN_ORIGINAL57_COMPLETE_GENERATED_AND_PROVIDER_INPUT_POLICY_IDENTITIES_PRESERVED_PASS', 'COEFFICIENT57_NEAREST_V3_PRIOR23_SOURCE_PRESERVATION_V1.json': 'CURRENT57_FOURTEEN_WATER55_AND_NINE_CDE56_WHOLE_SOURCE_PROVIDER_BYTES_PRESERVED_PASS'}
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
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source56 anchor not sealed'
 assert re.fullmatch('[0-9a-f]{40}',QUALIFIED_DATA) and re.fullmatch('[0-9a-f]{40}',QUALIFIED_METHOD_SOURCE),'Actual qualification56 not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
 inherited_tree()
 with ExitStack() as stack:
  archive=Archive(data_source(),'COEFFICIENT57_CURRENT_SELECTED_SCIENCE_AND_METHOD_CUSTODY_RAW_V13',stack)
  default=archive.get('original-local-records/COEFFICIENT57_NEAREST_V3_PRIOR23_SOURCE_PRESERVATION_V1.json')
  physical=source_inverse(json.loads(default))
 for path,item in tree(QUALIFIED_METHOD_SOURCE).items():
  if path!=SELF and path.startswith('tests/nomacro_drainage/coefficient57'):
   assert current[path]==item,'Changed actually qualified57 method: '+path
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
 new=b' import coefficient57_verify as closed_owner\n';old=b' import coefficient56_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
 assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def validate_raw(proof):
 raw=(proof/'COEFFICIENT57_QUALIFIED_RAW_INVENTORY_V1.json').read_bytes()
 assert raw==git('show',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT57_QUALIFIED_RAW_INVENTORY_V1.json')
 inventory=json.loads(raw);assert len(inventory['archives'])==20 and inventory['receipt_sha256']==RECEIPT_SHA256
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);checked=0
 for stem,pin in inventory['archives'].items():
  manifest=(proof/(stem+'.json')).read_bytes();record=json.loads(manifest)
  parts=record.get('parts') or [dict(file=record['archive'],bytes=record['bytes'],sha256=record['sha256'])]
  assert SHA(manifest)==pin['manifest_sha256'] and record['sha256']==pin['archive_sha256'] and parts==pin['parts']
  for path in [PREFIX+stem+'.json']+[PREFIX+v['file'] for v in parts]:
   assert current[path]==qualified[path],'Changed actually qualified raw57 Git object: '+path;checked+=1
 return dict(actual_qualified_data=QUALIFIED_DATA,actual_archives=20,actual_manifest_and_part_Git_objects_checked=checked,original_SHA256_and_roles_retained=True)


def science(proof,parent):
 from decimal import Decimal
 raw=(proof/'COEFFICIENT57_QUALIFICATION_RECEIPT_V1.json').read_bytes();receipt=json.loads(raw)
 assert SHA(raw)==RECEIPT_SHA256 and raw==git('cat-file','blob',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT57_QUALIFICATION_RECEIPT_V1.json')
 assert receipt['status']=='BOUNDED_CURRENT_PROCESS57_DUAL_HOST_SELECTED_QUALIFICATION_PASS_CANONICAL_ADMISSION_PENDING'
 assert receipt['actual_checkpoint_method_source']==QUALIFIED_METHOD_SOURCE and receipt['parent_actual_canonical']==parent['actual_parent']==PARENT and not receipt['canonical_admission']
 keys=['current_full_primary_contexts','current_full_primary_days','current_full_context_cold_windows','additional_Windows_AGE_growth_primary_days','additional_Windows_AGE_growth_cold_windows','total_current_claim_primary_days','total_current_claim_cold_windows','current_compiled_input_refusals','current_compiled_state_refusals','current_compiled_genuine_controls','current_valid_alternative_dynamic_states','current_early_public_structural_refusals','current_public_endpoints','actual_native_law_node_observations']
 assert tuple(receipt[k] for k in keys)==(28,1660,84,170,4,1830,88,476,40,112,28,448,240,59890)
 assert len(receipt['current_selected_contexts'])==28
 assert sum(v['days'] for v in receipt['current_selected_contexts'])==1660
 assert sum(v['group']=='unchanged-original-current-policy' for v in receipt['current_selected_contexts'])==20
 for key in ['maximum_daily_water_cm','maximum_every_prefix_water_cm','maximum_daily_CDE_mg_cm2','maximum_every_prefix_CDE_mg_cm2']:assert Decimal(receipt[key])<=Decimal('1e-10')
 assert receipt['water_and_CDE_owning_absolute_limit']==1e-10 and not receipt['physics_or_numeric_acceptance_limits_relaxed'] and not receipt['original_SOURCE_BUILD_checkpoint_or_failure_roles_rewritten']
 reports={}
 with ExitStack() as stack:
  a=Archive(proof,'COEFFICIENT57_CURRENT_SELECTED_SCIENCE_AND_METHOD_CUSTODY_RAW_V13',stack)
  for name in a.names:a.get(name)
  assert a.get('original-local-records/COEFFICIENT57_QUALIFICATION_RECEIPT_V1.json')==raw
  for name,digest in receipt['independent_reports_sha256'].items():
   body=a.get('original-local-records/'+name);assert SHA(body)==digest
   value=json.loads(body);assert value['compiler_executions']==value['model_executions']==0 and value['status']==REPORT_STATUSES[name]
   reports[name]=value
  for name in a.names:
   if name.startswith('actual-committed-methods/'):
    source,path=name[len('actual-committed-methods/'):].split('/',1)
    assert source==QUALIFIED_METHOD_SOURCE and a.get(name)==git('cat-file','blob',source+':'+path)==git('cat-file','blob','HEAD:'+path),'Changed qualified57 science method: '+path
  original=reports['COEFFICIENT57_INDEPENDENT_ARCHIVE_SCIENCE_V1.json'];extended=reports['COEFFICIENT57_EXTENDED_INDEPENDENT_SCIENCE_V1.json'];age=reports['COEFFICIENT57_AGE_GROWTH_INDEPENDENT_GIT_SCIENCE_V1.json']
  assert (original['primary_days'],original['exact_cold_windows'],len(original['contexts']))==(980,84,4) and sum(len(v['contexts']) for v in original['contexts'])==28
  assert (extended['primary_days'],extended['cold_windows'],len(extended['contexts']))==(960,24,4) and sum(len(v['contexts']) for v in extended['contexts'])==8 and not extended['blocked_calls']
  assert (age['new_primary_days'],age['exact_cold_windows'],len(age['contexts']))==(170,4,2) and not age['full_Linux_AGE_growth_or_heat_energy_equivalence_claimed']
  assert len(reports['COEFFICIENT57_ACTUAL_ACTIVE_REGIMES_INDEPENDENT_V1.json']['contexts'])==8
  assert reports['COEFFICIENT57_EXTENDED_GIT_AND_COHERENT_BINDING_V1.json']['all_original_portable_files_read_back_from_Git']
  assert reports['COEFFICIENT57_INDEPENDENT_COHERENT_AND_GIT_BINDING_V1.json']['all_original_Linux_parts_API_logs_byte_identical_to_actually_read_Git']
 return dict(qualification_receipt=receipt,scientific_inheritance='ACTUALLY_READ_GIT_BYTES_EXACT_QUALIFIED_METHODS_TYPED_SOURCE_AND_PROVIDER_INHERITANCE',independent_reports_checked=len(reports),prior_actual_canonical=PARENT,old_frozen_owner_executed=False,compiler_executions=0,model_executions=0)


def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(git('rev-parse','HEAD').decode().strip());checked=science(proof,parent)
 return dict(status='BOUNDED_PROCESS57_CURRENT_SOURCE_SELECTED_DUAL_HOST_ARCHIVED_SCIENCE_AND_TRUE56_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_primary_days=1830,actual_cold_windows=88,compiled_native_refusals=516,additional_coherent_public_native_refusals=2,compiled_genuine_controls=112,valid_other_native_dynamic_states=28,public_native_endpoints=240,early_public_refusals=448,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))

