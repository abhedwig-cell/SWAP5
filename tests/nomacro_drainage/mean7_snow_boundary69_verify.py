"""Current Snow/lower-boundary69 source/custody owner; bounded science and true canonical68 admission."""
import hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
from contextlib import ExitStack
from decimal import Decimal
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_snow_boundary69_source_inheritance import verify as production
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/mean7_snow_boundary69_verify.py'
PARENT='557eddb496e9b65b2a21b3debafa440a703fbfdc'
REVIEWED='cdccf82a95b4d31a74ce83278b2172eea58ea034'
SEALED='a65a2fec947cad975b785b80e9f058dbe9067342'
QUALIFIED_DATA='38d40975283b615df3e3addb8ebb90be0316e8b9'
SCIENCE_ARCHIVE='SWKMEAN69_QUALIFIED_FOUR_HOST_INDEPENDENT_SNOW_CROP_ROOT_EVENT_NATIVE_PUBLIC_NUMERIC_A_SOURCE_AND_PARENT_ROLES_RAW_V4'
SCIENCE_SHA256='74b04f74ffb5b19c05bbdf4fb462c022ea89204875ebf2ab85bda450a9fefa80'
RECEIPT_SHA256='37c9b30a0f6fb814f36d798524a654e74d7c7db748e563c5007d6d230bda4856'
H=lambda b:hashlib.sha256(b).hexdigest();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
FCI='.github/workflows/fci-canonical.yml'
FROSS_CACHE='.github/workflows/fci107-rossfast-transform-cache-admission.yml'
OLD_SELECTION_RECORD=PREFIX+'SWKMEAN68_CURRENT_OWNER_PR_TEST_SELECTION_V1.json'
SELECTION_RECORD=PREFIX+'SWKMEAN69_CURRENT_OWNER_PR_TEST_SELECTION_V1.json'
PROGRAM_FILES={'app/hybrid_water/mean7_table60.py', 'app/hybrid_water/mean7_crop63.py', 'app/hybrid_water/mean7_constituents61_chemical_state.py', 'app/hybrid_water/mean7_constituents61.py', 'app/hybrid_water/snow_undrained_source_guard.py', 'app/hybrid_water/mean7_thermal_boundary65.py', 'app/hybrid_water/mean7_snow67.py', 'app/hybrid_water/snow_undrained_state.py', 'app/hybrid_water/snow_undrained.py', 'app/hybrid_water/mean7_snow_boundary69.py'}
HOOK='          if [[ -f tests/nomacro_drainage/mean7_snow_boundary69_verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_drainage/mean7_snow_boundary69_verify.py > "$RUNNER_TEMP/modular-feedback/mean7-snow-boundary69-admission.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/mean7-snow-boundary69-admission.json\n'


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
 assert git('cat-file','blob','HEAD:.gitattributes')==git('cat-file','blob',PARENT+':.gitattributes')
 return dict(actual_canonical=PARENT,whole_production_SRC_unchanged=True,existing_RossFast_and_FSI_owner_bodies_and_guards_unchanged=True,whole_original_source_attributes_preserved=True)

def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source68 anchor not sealed'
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
 new=b' import mean7_snow_boundary69_verify as closed_owner\n';old=b' import mean7_snow_crop68_verify as closed_owner\n';assert actual.count(new)==4 and actual.replace(new,old)==prior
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

def inherited_flat_admission():
 admission='c39268fd418374f920bf0f495e561c75bbf1fdf7'
 for name in ('SWKMEAN68_MERGE_RECEIPT_V1.json','SWKMEAN68_SCIENTIFIC_QUALIFICATION_V1.json','SWKMEAN68_ADMISSION_RAW_V1.json'):
  assert git('cat-file','blob','HEAD:'+PREFIX+name)==git('cat-file','blob',admission+':'+PREFIX+name),'Changed actual inherited67 flat admission: '+name
 record=json.loads(git('cat-file','blob',admission+':'+PREFIX+'SWKMEAN68_ADMISSION_RAW_V1.json'))
 for part in record['parts']:assert git('rev-parse','HEAD:'+PREFIX+part['file'])==git('rev-parse',admission+':'+PREFIX+part['file'])
 return dict(actual_admission=admission,current_flat_receipt_and_original_admission_capsule_unchanged=True)


def validate_raw(proof):
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);raw=git('cat-file','blob',proof.revision+':'+PREFIX+'SWKMEAN69_SCIENTIFIC_QUALIFICATION_V1.json');assert H(raw)==RECEIPT_SHA256;q=json.loads(raw);checked=size=0
 records=dict(q['qualified_raw_records']);record=git('cat-file','blob',QUALIFIED_DATA+':'+PREFIX+SCIENCE_ARCHIVE+'.json');m=json.loads(record);records[SCIENCE_ARCHIVE]=dict(manifest_sha256=H(record),sha256=m['sha256'],bytes=m['bytes'],parts=m['parts'])
 for stem,pin in records.items():
  path=PREFIX+stem+'.json';body=git('cat-file','blob',proof.revision+':'+path);m=json.loads(body);assert current[path]==qualified[path] and H(body)==pin['manifest_sha256']
  digest=hashlib.sha256();length=0
  for part in m['parts']:
   path=PREFIX+part['file'];assert current[path]==qualified[path],'Changed qualified68 raw Git object: '+path;body=git('cat-file','blob',proof.revision+':'+path);assert len(body)==part['bytes'] and H(body)==part['sha256'];digest.update(body);length+=len(body);checked+=1
  assert length==pin['bytes']==m['bytes'] and digest.hexdigest()==pin['sha256']==m['sha256'];size+=length
 assert len(records)==6 and checked==14
 return dict(actual_qualified_data=QUALIFIED_DATA,actual_original_raw_archives=6,actual_original_raw_parts=checked,actual_original_raw_bytes=size,original_SOURCE_BUILD_native_input_failure_and_permission_roles_retained=True)


def science(proof):
 raw=git('cat-file','blob',proof.revision+':'+PREFIX+'SWKMEAN69_SCIENTIFIC_QUALIFICATION_V1.json');assert H(raw)==RECEIPT_SHA256;q=json.loads(raw)
 assert q['status']=='BOUNDED_EXPLICIT_MEAN7_SNOW_CROP_LOWER_BOUNDARY_WATER_CONSERVATIVE_CDE_FOUR_HOST_EVENT_CACHE_ROOT_NATIVE_PUBLIC_SCIENCE_QUALIFIED_CANONICAL_ADMISSION_PENDING'
 assert q['actual_parent_canonical']==PARENT and q['actual_reviewed_production_source']==REVIEWED
 assert tuple(q[k] for k in ('actual_contexts','actual_primary_days','exact_full_native_and_original_output_cold_windows','actual_restored_native_observations','actual_original_temperature_node_observations','actual_CDE_constituent_native_pointwise_nodes','actual_all_loaded_mean7_parameter_bit_witnesses'))==(48,192,48,192,6528,3264,192)
 for key in ('daily_water_max_cm','every_prefix_water_max_cm','daily_CDE_max_mg_cm2','every_prefix_CDE_max_mg_cm2'):assert Decimal(q[key])<=Decimal('1e-10')
 assert (q['Hupsel1096_daily_cm'],q['Hupsel1096_stronger_prefix_failure_cm'])==('9.99765498e-11','2.6692277665e-10')
 for key in ('canonical_admission','historical_field_calibration','original_source_BUILD_native_and_failure_identities_rewritten','new_equation','new_physical_inventory','native_components_redesigned','physics_or_numeric_acceptance_limits_relaxed','full_heat_energy_PDE_equivalence_claimed','whole_WOFOST_or_oxygen_physiology_qualified','universal_inner_donor_substep_rollback_claimed','old_primary_periods_reexecuted','excluded_SWTILL1_SWBOTB9_model_or_negative_selections'):assert not q[key]
 with ExitStack() as st:
  a=Archive(proof,SCIENCE_ARCHIVE,st);assert a.record['sha256']==SCIENCE_SHA256 and a.get('SWKMEAN69_SCIENTIFIC_QUALIFICATION_V1.json')==raw
  for name in a.names:a.get(name)
  for name in ('mean7_snow_boundary69_archive_science.py','mean7_snow_boundary69_public_archive_science.py','mean7_snow_boundary69_four_host_science.py','mean7_snow_boundary69_four_host_public_science.py','mean7_snow_boundary69_numeric_A_custody.py','mean7_snow_boundary69_parent_admission.py','mean7_snow_boundary69_source_inheritance.py','mean7_snow_boundary69_native_science.py','mean7_snow67_temperature_law.py'):
   assert git('cat-file','blob','HEAD:tests/nomacro_drainage/'+name)==a.get('actual-methods/Git-blob/'+name)
  for path in git('ls-tree','-r','--name-only',q['actual_retention_source'],'--','tests/nomacro_drainage').decode().splitlines():
   if Path(path).name.startswith('mean7_snow_boundary69_'):assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',q['actual_retention_source']+':'+path),'Changed qualified scientific method dependency: '+path
  workflow='.github/workflows/nomacro-mean7-snow-boundary69.yml';assert git('cat-file','blob','HEAD:'+workflow)==git('cat-file','blob',q['actual_retention_source']+':'+workflow)
  values={}
  for name,pin in q['independent_report_pins'].items():
   body=a.get('actual-independent-reports/'+name);assert H(body)==pin['sha256'] and len(body)==pin['bytes'];values[name]=json.loads(body)
  scientific=values['SWKMEAN69_FOUR_HOST_INDEPENDENT_NATIVE_SCIENCE_V1.json'];assert scientific['status']=='FORTY_EIGHT_FOUR_HOST69_JOINT_SNOW_CROP_NATIVE_ROOT_CACHE_HYDRAULIC_TEMPERATURE_CDE_AND_COLD_CONTEXTS_PASS' and len(scientific['contexts'])==48
  assert scientific['actual_reader_sha256']==H(a.get('actual-methods/working-bytes/mean7_snow_boundary69_four_host_science.py'))
  producers={}
  for c in scientific['contexts']:
   assert c['new_primary_days']==4 and c['own_cold_windows']==1 and [v['day'] for v in c['observations']]==[1,2,3,4]
   producers[c['actual_model_producer']]=producers.get(c['actual_model_producer'],0)+1
   for v in c['observations']:assert v['thermal_cache_bits_exact'] and v['all_immutable_matrix_bits_exact'] and v['original_pressure_and_water_stock_exact'] and v['original_root_domain_mirrors_and_rates_finite'] and v['node_law']['restored_temperature_bitexact_to_original_saved_TSOIL']
   crop=c['crop_root_thermal_uptake_event_cold'];assert crop['complete_native_cold_event_endpoint_exact'] and crop['whole_oxygen_physics']=='NOT_QUALIFIED' and crop['heat_energy_PDE_equivalence']=='NOT_QUALIFIED'
  assert producers==q['actual_model_producer_context_counts']
  public=values['SWKMEAN69_FOUR_HOST_INDEPENDENT_PUBLIC_CONTROLS_V1.json'];assert public['status']=='FOUR_HOST69_ORIGINAL_COMPILED_PUBLIC_FOOTER_SNOW_CACHE_ROOT_CROP_REFUSALS_AND_WINDOWS_TRANSACTIONS_PASS'
  assert public['actual_reader_sha256']==H(a.get('actual-methods/working-bytes/mean7_snow_boundary69_four_host_public_science.py'))
  assert all(public[k]==v for k,v in q['actual_public_and_native_control_counts'].items())
  numeric=values['SWKMEAN69_INDEPENDENT_NUMERIC_A_AND_MODULE_BINDINGS_V1.json'];assert numeric['status']=='EXACT_ADMITTED68_ORIGINAL_NUMERIC_A_AND_CURRENT_LOOKUP_MODULE_INPUT_COMPILER_OBJECT_CUSTODY_PASS' and len(numeric['module_comparisons'])==48 and numeric['scope']=='WindowsUbuntu48' and numeric['new_numeric_queries']==0
  assert numeric['actual_reader_sha256']==H(a.get('actual-methods/working-bytes/mean7_snow_boundary69_numeric_A_custody.py'))
  assert all(v['whole_generated_module_equal_except_explicit_immutable_project_binding'] and v['object_byte_equivalence_claimed'] is False for v in numeric['module_comparisons'])
  parent=values['SWKMEAN69_TRUE_PARENT68_ADMISSION_READ_V2.json'];assert parent['status']=='GENUINE68_CANONICAL_C_S_M_GATES36_ORIGINAL_HTTP_LOGS_AND_UNCHANGED_PRIOR_RAW_PASS' and parent['actual_original_raw_parts']==10 and parent['actual_original_raw_bytes']==170753027
 return dict(qualification_receipt=q,independent_reports_checked=5,original_receipt_sha256=RECEIPT_SHA256,compiler_executions=0,model_executions=0)


def verify():
 current=source();proof=GitArchiveSource(R,current['actual_head']);raw=validate_raw(proof);flat=inherited_flat_admission()
 from mean7_snow_boundary69_parent_admission import parent_admission
 parent=parent_admission(R);macro=inherited_macro();checked=science(proof);selected=selection_source()
 return dict(status='BOUNDED_EXPLICIT_MEAN7_SNOW_BOUNDARY69_CURRENT_SOURCE_FOUR_HOST_EVENT_ROOT_CACHE_NATIVE_COLD_PUBLIC_AND_TRUE68_CANONICAL_PARENT_PASS',current_source=current,raw_custody=raw,inherited_flat_admission=flat,inherited_parent=parent,inherited_macro=macro,science=checked,test_selection=selected,actual_runtime_contexts=48,unique_primary_days=192,exact_full_native_and_original_output_cold_windows=48,actual_native_temperature_node_observations=6528,constituent_native_pointwise_nodes=3264,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True


def publication_dependencies_unchanged():
 guard_previous_source();assert not git('diff','--name-only',PARENT,'HEAD','--','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90');return True


def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)


if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
