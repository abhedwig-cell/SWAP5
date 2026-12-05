"""Current crop-boundary66 source/custody owner; bounded science and true predecessor admission."""
import hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
from contextlib import ExitStack
from decimal import Decimal
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_crop_boundary66_source_inheritance import production
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/mean7_crop_boundary66_verify.py'
PARENT='7a993d8b47bf85c3d9f865a53fed079d68c660ea'
REVIEWED='28ddb04b92bd4ac5aa59fbeaf461d5e286b411b6'
SEALED='671e531b19f4132ac8f7ebfd203fa534d831ca36'
QUALIFIED_DATA='7e108df2f6e241126fefa564acb3928bc8c49b8e'
SCIENCE_ARCHIVE='SWKMEAN66_QUALIFIED_FOUR_HOST_INDEPENDENT_CROP_BOUNDARY_NATIVE_COLD_PUBLIC_SOURCE_AND_ORIGINAL_OBSERVER_ROLES_RAW_V11'
SCIENCE_SHA256='7a02f6593a19393e95884fbc2e172bbbb1c317d1d663440fe265dd820d526819'
RECEIPT_SHA256='5c90b5f4c47ad01c476b16d18c60691267fb85f6894aaa01abe89fcc5e0b9ed9'
H=lambda b:hashlib.sha256(b).hexdigest();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
FCI='.github/workflows/fci-canonical.yml'
FROSS_CACHE='.github/workflows/fci107-rossfast-transform-cache-admission.yml'
OLD_SELECTION_RECORD=PREFIX+'SWKMEAN65_CURRENT_OWNER_PR_TEST_SELECTION_V1.json'
SELECTION_RECORD=PREFIX+'SWKMEAN66_CURRENT_OWNER_PR_TEST_SELECTION_V1.json'
PROGRAM_FILES={'app/hybrid_water/daily_host.py','app/hybrid_water/mean7_crop63.py','app/hybrid_water/mean7_thermal_boundary65.py','app/hybrid_water/mean7_crop_boundary66.py'}
HOOK='          if [[ -f tests/nomacro_drainage/mean7_crop_boundary66_verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_drainage/mean7_crop_boundary66_verify.py > "$RUNNER_TEMP/modular-feedback/mean7-crop-boundary66-admission.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/mean7-crop-boundary66-admission.json\n'


def inherited_tree():
 before,now=tree(PARENT),tree('HEAD');assert before.keys()<=now.keys()
 allowed=PROGRAM_FILES|{'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',FCI,FROSS_CACHE,PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md','docs/status-a/FUTURE_SCOPE.md','.gitattributes'}
 for path in before:
  if path not in allowed:assert now[path]==before[path],'Changed inherited admitted dependency: '+path
 assert git('rev-parse','HEAD:src')==git('rev-parse',PARENT+':src')
 actual,prior=git('cat-file','blob','HEAD:'+FCI),git('cat-file','blob',PARENT+':'+FCI)
 assert actual.count(HOOK.encode())==actual.count(ARTIFACT.encode())==1 and actual.replace(HOOK.encode(),b'          ',1).replace(ARTIFACT.encode(),b'',1)==prior
 actual,prior=git('cat-file','blob','HEAD:'+FROSS_CACHE),git('cat-file','blob',PARENT+':'+FROSS_CACHE)
 assert actual.count(SELECTION_RECORD.encode())==1 and actual.replace(SELECTION_RECORD.encode(),OLD_SELECTION_RECORD.encode(),1)==prior
 attrs=git('cat-file','blob','9dd530f6cf26174fcb785ecdcaffedb56a925dce:.gitattributes');assert attrs.startswith(git('cat-file','blob',PARENT+':.gitattributes')) and git('cat-file','blob','HEAD:.gitattributes')==attrs
 return dict(actual_canonical=PARENT,whole_production_SRC_unchanged=True,existing_RossFast_and_FSI_owner_bodies_and_guards_unchanged=True,whole_original_source_attribute_prefix_preserved=True)

def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source66 anchor not sealed'
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys();preservation=inherited_tree();physical=production()
 tracked=tracked_working_files();pending=[];observed=0;present,metadata=working_metadata(R,tracked)
 for path,(mode,kind,digest) in current.items():
  assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
  if path not in (SELF,SELECTION_RECORD):assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
  if not present[path]:continue
  raw=(R/path).read_bytes()
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,H(raw)))
  observed+=1
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
 after,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('cat-file','blob','HEAD:'+SELF));before,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('cat-file','blob',SEALED+':'+SELF));assert n==m==1 and after==before,'Changed current source-owner body'
 attrs,attribute_commands=source_attributes(R,[p for p,_,_ in pending]);unusual=[]
 for path,digest,original in pending:
  raw=(R/path).read_bytes();assert H(raw)==original
  if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
 eols,commands=actual_eol_inventory([p for p,_,_ in unusual])
 for path,digest,original in unusual:
  raw=(R/path).read_bytes();assert H(raw)==original;original_git_payload(raw,path,digest,eols)
 selection_raw=git('cat-file','blob','HEAD:'+SELECTION_RECORD);selection_frozen=git('cat-file','blob',SEALED+':'+SELECTION_RECORD)
 selection_pattern=br'(?m)^    "candidate": "[0-9a-f]{40}",$'
 left,n=re.subn(selection_pattern,b'    "candidate": "ACTUAL_SELECTION_ANCHOR",',selection_raw);right,m=re.subn(selection_pattern,b'    "candidate": "ACTUAL_SELECTION_ANCHOR",',selection_frozen)
 assert n==m==1 and left==right,'Changed fresh selection decision beyond its exact actual source anchor'
 route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py';actual,prior=git('cat-file','blob','HEAD:'+route),git('cat-file','blob',PARENT+':'+route)
 new=b' import mean7_crop_boundary66_verify as closed_owner\n';old=b' import mean7_thermal_boundary65_verify as closed_owner\n';assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,unchanged_inherited_owner_registration=preservation,source_or_HEAD_projected=False)

def inherited_macro():
 path='integration/macro-core-priority04/CANONICAL_ADMISSION_RECEIPT.json';raw=git('cat-file','blob',PARENT+':'+path);assert git('cat-file','blob','HEAD:'+path)==raw
 q=json.loads(raw);assert q['canonical_admitted'] and q['actual_PR']==1855 and q['actual_M']=='ce599e02cd1c88d6cffe803ea03696fabb2fb623'
 assert git('rev-parse','HEAD:src').decode().strip()==q['qualified_production_source_tree']
 for ref in (q['actual_C'],q['actual_S'],q['actual_M']):assert git('rev-parse',ref+'^{tree}').decode().strip()==q['qualified_C_S_M_whole_tree']
 assert git('show','-s','--format=%P',q['actual_M']).decode().split()==q['ordered_merge_parents']
 return dict(actual_canonical=PARENT,actual_admitted_macro_merge=q['actual_M'],immutable_receipt_sha256=H(raw),production_source_tree_unchanged=True,original_macro_owner_not_executed_on_new_source=True,macro_current_whole_source_or_extended_scientific_claim=False)

def selection_source():
 selected=json.loads(git('cat-file','blob','HEAD:'+SELECTION_RECORD))['test_selection']['candidate'];assert selected!='0'*40
 assert git('diff','--name-only',selected,'HEAD').decode().splitlines()==[SELECTION_RECORD],'Selection source differs beyond its own exact persisted record'
 assert not git('diff','--name-only',selected,'HEAD','--','src','app','tools','tests','.github','reference')
 return dict(actual_selection_candidate=selected,actual_record=SELECTION_RECORD,only_persisted_selection_record_changed=True,scientific_admission_granted_by_selection=False)


def validate_raw(proof):
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA)
 with ExitStack() as st:
  a=Archive(proof,SCIENCE_ARCHIVE,st);assert a.record['sha256']==SCIENCE_SHA256
  records=json.loads(a.get('original-scientific-reports-and-observer-roles/SWKMEAN66_QUALIFIED_RAW_RECORDS_V1.json'));assert len(records)==21
 checked=size=0
 for stem,pin in records.items():
  path=PREFIX+stem+'.json';body=git('cat-file','blob',proof.revision+':'+path);m=json.loads(body);assert H(body)==pin['manifest_sha256'] and current[path]==qualified[path]
  assert (m['sha256'],m['bytes'],len(m['parts']))==(pin['sha256'],pin['bytes'],pin['parts']);digest=hashlib.sha256();length=0
  for part in m['parts']:
   path=PREFIX+part['file'];assert current[path]==qualified[path],'Changed qualified66 raw Git object: '+path;body=git('cat-file','blob',proof.revision+':'+path);assert len(body)==part['bytes'] and H(body)==part['sha256'];digest.update(body);length+=len(body);checked+=1
  assert length==pin['bytes'] and digest.hexdigest()==pin['sha256'];size+=length
 for path in [PREFIX+SCIENCE_ARCHIVE+'.json',PREFIX+SCIENCE_ARCHIVE+'.zip',PREFIX+'SWKMEAN66_SCIENTIFIC_QUALIFICATION_V1.json',PREFIX+'SWKMEAN66_QUALIFIED_RAW_RECORDS_V1.json']:assert current[path]==qualified[path],'Changed independent66 qualified scientific custody: '+path
 assert (checked,size)==(134,5975871968)
 return dict(actual_qualified_data=QUALIFIED_DATA,actual_original_raw_archives=21,actual_original_raw_parts=checked,actual_original_raw_bytes=size,original_SOURCE_BUILD_native_input_failure_and_permission_roles_retained=True)


def science(proof):
 raw=git('cat-file','blob',proof.revision+':'+PREFIX+'SWKMEAN66_SCIENTIFIC_QUALIFICATION_V1.json');assert H(raw)==RECEIPT_SHA256;q=json.loads(raw)
 assert q['status']=='BOUNDED_EXPLICIT_MEAN7_CROP_LOWER_BOUNDARY_WATER_CDE_AGE_INDEPENDENT_FOUR_HOST_SCIENCE_QUALIFIED_CANONICAL_ADMISSION_PENDING'
 assert q['actual_parent_canonical']==PARENT and q['actual_reviewed_production_source']==REVIEWED
 fields=('actual_contexts','actual_primary_days','exact_full_native_and_original_output_cold_windows','actual_restored_native_node_observations','actual_original_temperature_bit_observations','actual_constituent_native_pointwise_node_laws','actual_all_loaded_mean7_parameter_bit_witnesses','original_typed_groundwater_hydraulic_carry_bits_compared_contexts','actual_WOFOST_contexts_with_dimensional_root_point_law','actual_future_boundary_knot_contexts_independently_read')
 assert tuple(q[k] for k in fields)==(480,1920,480,48960,48960,36720,1440,88,160,192)
 for key in ('daily_water_max_cm','every_prefix_water_max_cm','daily_CDE_max_mg_cm2','every_prefix_CDE_max_mg_cm2'):assert Decimal(q[key])<=Decimal('1e-10')
 assert (q['Hupsel1096_daily_cm'],q['Hupsel1096_stronger_prefix_failure_cm'])==('9.99765498e-11','2.6692277665e-10')
 for key in ('canonical_admission','historical_field_calibration','original_source_BUILD_native_and_failure_identities_rewritten','new_physical_inventory','native_components_redesigned','physics_or_numeric_acceptance_limits_relaxed','full_heat_energy_PDE_equivalence_claimed','whole_WOFOST_or_oxygen_physiology_qualified','universal_inner_donor_substep_rollback_claimed','old_primary_periods_reexecuted','excluded_SWTILL1_SWBOTB9_model_or_negative_selections'):assert not q[key]
 with ExitStack() as st:
  a=Archive(proof,SCIENCE_ARCHIVE,st);assert a.record['sha256']==SCIENCE_SHA256;root='original-scientific-reports-and-observer-roles/';assert a.get(root+'SWKMEAN66_SCIENTIFIC_QUALIFICATION_V1.json')==raw
  for name in a.names:a.get(name)
  observer=a.get('actual-versioned-methods/mean7_crop_boundary66_archive_science_v3.py');assert H(observer)==q['actual_executed_archive_observer_whole_body_sha256'];producers={};names=None
  for name in ('mean7_crop_boundary66_archive_science_v3.py','mean7_crop_boundary66_public_raw_science_v1.py','mean7_crop_boundary66_future_boundary_knots_v1.py','mean7_crop_boundary66_parent_admission.py','mean7_crop_boundary66_source_inheritance.py','mean7_thermal_boundary65_temperature_law.py'):assert git('cat-file','blob','HEAD:tests/nomacro_drainage/'+name)==a.get('actual-versioned-methods/'+name)
  for host,pin in q['exact_independent_reports'].items():
   body=a.get(root+pin['file']);assert H(body)==pin['sha256'];v=json.loads(body);assert v['host']==host and v['status'].endswith('_PASS') and len(v['contexts'])==120 and v['compiler_executions']==v['model_executions']==v['old_primary_periods_reexecuted']==0;assert v['actual_archive_reader_sha256']==H(observer)
   cases={c['name'] for c in v['contexts']};assert len(cases)==120
   if names is None:names=cases
   else:assert names==cases
   for c in v['contexts']:
    n=c['retained_ledger_native_cold'];p=c['original_object_native_point_laws'];h=p['hydraulic_matrix_thermal_constituent'];crop=p['crop_root_thermal_uptake_event_cold'];assert n['exact_complete_native_cold'] and n['actual_model_producer']==p['actual_model_producer']==c['actual_model_producer'] and n['actual_BUILD_sha256']==p['actual_BUILD_sha256']==c['actual_BUILD_sha256'];actor=c['actual_model_producer'];producers[actor]=producers.get(actor,0)+1
    for key in ('daily_water_max_cm','every_prefix_water_max_cm','daily_CDE_max_mg_cm2','every_prefix_CDE_max_mg_cm2'):assert Decimal(n[key])<=Decimal('1e-10')
    assert h['independent_reader_sha256']==H(observer) and [o['day'] for o in h['observations']]==[1,2,4]
    assert all(o['all_immutable_matrix_bits_exact'] and o['water_stock_error_cm']<=1e-10 and o['constituent_law']['restored_temperature_bitexact_to_original_saved_TSOIL'] for o in h['observations'])
    assert crop['complete_native_cold_event_endpoint_exact'] and crop['observations'][-1]['upcoming_harvest_event_crossed'] and not crop['historical_field_calibration']
    if crop['crop_type']==2:assert crop['observations'][1]['dimensional_point_law_pass']
    assert c['actual_whole_compiled_source_A_and_provider_closure_equal']
   event=v['future_boundary_knots'];assert event['status']=='INDEPENDENT48_FUTURE_BOUNDARY_KNOT_SIGN_RESPONSE_AND_EXACT_COLD_CONTINUATION_PASS' and len(event['contexts'])==48 and event['model_days_this_read']==event['compiler_executions_this_read']==0
  assert producers==q['actual_primary_producer_context_counts'] and sum(producers.values())==480 and len(producers)==7
  pin=q['exact_independent_public_native_report'];body=a.get(root+pin['file']);assert H(body)==pin['sha256'];v=json.loads(body);assert v['status']=='INDEPENDENT_RETAINED66_TEN_PUBLIC_NATIVE_ENVELOPES_SOURCE_TYPED_CROP_AND_ORIGINAL_OBSERVER_ROLES_PASS' and len(v['contexts'])==10
  expected=dict(public_endpoints=80,public_one_day_trials=40,footer_compiled_refusals=174,footer_public_early_refusals=174,crop_nonfinite_refusals=10,hydraulic_refusals=25,numeric_temperature_refusals=6,analytic_derived_cache_controls=4,genuine_native_initializations=42);assert v['counts']==q['actual_public_and_native_control_counts']==expected
  pin=q['actual_parent65_admission_read_report'];body=a.get(root+pin['file']);assert H(body)==pin['sha256'];parent=json.loads(body);assert parent['status']=='GENUINE65_CANONICAL_C_S_M_GATES38_ORIGINAL_HTTP_LOGS_AND_UNCHANGED_PRIOR_RAW_PASS' and parent['actual_original_raw_parts']==76 and parent['actual_original_raw_bytes']==3335686524
 return dict(qualification_receipt=q,independent_reports_checked=4,original_receipt_sha256=RECEIPT_SHA256,compiler_executions=0,model_executions=0)


def verify():
 current=source();proof=GitArchiveSource(R,current['actual_head']);raw=validate_raw(proof)
 from mean7_crop_boundary66_parent_admission import parent_admission
 parent=parent_admission(R);macro=inherited_macro();checked=science(proof);selected=selection_source()
 return dict(status='BOUNDED_EXPLICIT_MEAN7_CROP_BOUNDARY66_CURRENT_SOURCE_FOUR_HOST_NATIVE_POINT_LAWS_COLD_PUBLIC_AND_TRUE65_CANONICAL_PARENT_PASS',current_source=current,raw_custody=raw,inherited_parent=parent,inherited_macro=macro,science=checked,test_selection=selected,actual_runtime_contexts=480,unique_primary_days=1920,exact_full_native_and_original_output_cold_windows=480,actual_native_temperature_observations=48960,constituent_native_pointwise_nodes=36720,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True


def publication_dependencies_unchanged():
 guard_previous_source();assert not git('diff','--name-only',PARENT,'HEAD','--','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90');return True


def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
