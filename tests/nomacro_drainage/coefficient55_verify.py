"""Current55 source and immutable dual-host coefficient qualification owner."""
import hashlib,json,re,subprocess,sys
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from coefficient55_parent_admission import parent_admission
from coefficient55_source_inheritance import audit as source_inverse,EXPECTED as PROGRAM_FILES
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/coefficient55_verify.py'
PARENT='1fe792db48772b4598e13a98a4fd9d12f5446a96'
QUALIFIED_DATA='57f3e661ac4f074dcf5973d07ae341ef6e1f2278'
QUALIFIED_METHOD_SOURCE='b26274437076a4924db62d0a787b071456a38b0d'
RECEIPT_SHA256='5a93315dae40e33c1b8b0b60184abbe9a797a87fb0a3b97036aa48bf59862bb0'
SEALED='12208f3c36c37f219ae1db50c24535ff6ff3635b'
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
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source55 anchor not sealed'
 assert re.fullmatch('[0-9a-f]{40}',QUALIFIED_DATA) and re.fullmatch('[0-9a-f]{40}',QUALIFIED_METHOD_SOURCE),'Actual qualification55 not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
 inherited_tree();physical=source_inverse()
 for path,item in tree(QUALIFIED_METHOD_SOURCE).items():
  if path!=SELF and path.startswith('tests/nomacro_drainage/coefficient55'):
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
 new=b' import coefficient55_verify as closed_owner\n';old=b' import tillage_weather54_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes())
 assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def validate_raw(proof):
 raw=(proof/'COEFFICIENT55_QUALIFIED_RAW_INVENTORY_V1.json').read_bytes()
 assert raw==git('show',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT55_QUALIFIED_RAW_INVENTORY_V1.json')
 inventory=json.loads(raw);assert len(inventory['archives'])==11 and inventory['receipt_sha256']==RECEIPT_SHA256
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);checked=0
 for stem,pin in inventory['archives'].items():
  manifest=(proof/(stem+'.json')).read_bytes();record=json.loads(manifest)
  assert SHA(manifest)==pin['manifest_sha256'] and record['sha256']==pin['archive_sha256'] and record['parts']==pin['parts']
  for path in [PREFIX+stem+'.json']+[PREFIX+v['file'] for v in record['parts']]:
   assert current[path]==qualified[path],'Changed actually qualified raw55 Git object: '+path;checked+=1
 # Original APIs, HTTP logs and capture methods also stay byte-identical.
 for path,item in qualified.items():
  name=Path(path).name
  if path.startswith(PREFIX) and (name.startswith('COEFFICIENT55') or name.startswith('coefficient55-')):
   assert current[path]==item,'Changed qualified original55 custody: '+path
 return dict(original_archives=11,unchanged_actually_read_raw_Git_objects=checked,actual_qualification_data=QUALIFIED_DATA,whole_archive_CRC_member_SHA_and_science='INHERITED_ONLY_FOR_IDENTICAL_ACTUALLY_READ_GIT_OBJECTS_AND_IDENTICAL_QUALIFIED_METHODS',archive_math_reexecuted=False,old_SOURCE_BUILD_or_reader_identities_rebound=False)

def science(proof,parent):
 raw=(proof/'COEFFICIENT55_QUALIFICATION_RECEIPT_V1.json').read_bytes()
 assert SHA(raw)==RECEIPT_SHA256 and raw==git('show',QUALIFIED_DATA+':'+PREFIX+'COEFFICIENT55_QUALIFICATION_RECEIPT_V1.json')
 q=json.loads(raw);assert q['status']=='ACTUAL_DUAL_HOST_ORIGINAL_COEFFICIENT55_ARCHIVED_SCIENCE_AND_ORIGINAL_CI_CUSTODY_QUALIFIED_NOT_CANONICALLY_ADMITTED'
 assert (q['full_contexts'],q['primary_days'],q['cold_windows'])==(28,980,84)
 assert (q['compiled_native_malformed_or_input_refusals'],q['genuine_compiled_controls'],q['valid_alternative_native_dynamic_state_initializations'],q['public_structural_early_refusals'],q['public_endpoints'])==(289,34,17,272,136)
 assert (q['original_unmodified_initializations'],q['corrected_exact_derivative_observations'],q['standalone_compiled_input_refusals'])==(4,120,64)
 assert (q['independent_native_water_volume_nodes'],q['independent_actual_native_theta_nodes'],q['independent_analytical_temperature_nodes'])==(31640,13560,4520)
 assert q['excluded_tillage9_model_periods']==q['unchanged_qualified_full_periods_reexecuted']==0
 assert q['original_SOURCE_BUILD_or_native_rebound'] is False and q['whole_historical_scientific_equivalence']=='NOT_QUALIFIED'
 for path,digest in q['qualified_method_sha256'].items():assert SHA(git('show','HEAD:'+path))==digest,'Changed qualified coefficient55 method: '+path
 with ExitStack() as stack:
  stores={}
  for item in q['reports']:
   stem=item['archive']
   if stem not in stores:stores[stem]=Archive(proof,stem,stack)
   report=stores[stem].get(item['member']);assert SHA(report)==item['sha256'] and json.loads(report)['status']==item['actual_status']
  for bridge in q['method_repository_location_bridges']:
   archived=stores[bridge['archive']].get(bridge['member']);assert SHA(archived)==bridge['actual_archived_method_sha256']
   for before,after in bridge['exact_replacements']:
    assert archived.count(before.encode())==1;archived=archived.replace(before.encode(),after.encode(),1)
   assert archived==git('show','HEAD:'+bridge['current_method']),'Changed qualified Windows observer math beyond exact executable-name parameter'
 # Actual successful original workflow/job APIs and unmodified HTTP logs.
 run=json.loads((proof/'COEFFICIENT55_PORTABLE_TERMINAL_RUN_ORIGINAL_API_V1.json').read_bytes());jobs=json.loads((proof/'COEFFICIENT55_PORTABLE_TERMINAL_JOBS_ORIGINAL_API_V1.json').read_bytes())['jobs']
 producer='adaef41405e3346837a8746f67fba91028fec4ce';assert run['id']==47262953951 and run['head_sha']==producer and run['status']=='completed' and run['conclusion']=='success'
 assert len(jobs)==2 and {v['id'] for v in jobs}=={144806655383,144806655665}
 for job in jobs:
  assert job['head_sha']==producer and job['status']=='completed' and job['conclusion']=='success'
  base='COEFFICIENT55_PORTABLE_JOB_'+str(job['id'])+'_ORIGINAL_HTTP_V1';meta=json.loads((proof/(base+'.json')).read_bytes());log=(proof/(base+'.log')).read_bytes()
  assert SHA(log)==meta['sha256'] and len(log)==meta['bytes'] and producer.encode() in log and meta['original_HTTP_log_bytes_claimed'] and meta['decoded_text_normalized'] is False
 return dict(qualification_receipt=q,scientific_inheritance='ACTUALLY_READ_IMMUTABLE_BYTES_AND_EXACT_METHOD_BODY_CUSTODY',whole_driver_exit100_separate_from_standalone_component_exit0=True,prior_actual_canonical=parent['actual_parent'],old_frozen_owner_executed=False,model_executions=0,compiler_executions=0)

def verify():
 current=source();proof=data_source();raw=validate_raw(proof);parent=parent_admission(git('rev-parse','HEAD').decode().strip());checked=science(proof,parent)
 return dict(status='BOUNDED_COEFFICIENT55_CURRENT_SOURCE_DUAL_HOST_ARCHIVED_SCIENCE_AND_TRUE54_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_canonical=parent,independent_science_and_original_custody=checked,actual_primary_days=980,actual_cold_windows=84,compiled_native_refusals=289,compiled_genuine_controls=34,valid_other_native_dynamic_states=17,public_native_endpoints=136,early_public_refusals=272,original_initializations=4,exact_derivative_observations=120,standalone_input_refusals=64,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

def guard_previous_source():verify();return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))

