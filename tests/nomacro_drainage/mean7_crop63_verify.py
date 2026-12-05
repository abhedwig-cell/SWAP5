"""Current crop63 source owner; bounded four-host science and true predecessor custody."""
import ast,hashlib,json,re,runpy,subprocess,sys
from contextlib import ExitStack
from decimal import Decimal
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_crop63_parent_admission import parent_admission
from mean7_crop63_source_inheritance import PROGRAM_FILES,production
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata


PREFIX='integration/f-ci/nomacro-complete01/';SELF='tests/nomacro_drainage/mean7_crop63_verify.py'
PARENT='b55c81c0e1f9a23c02f519f166abfbf492c02b8f'
QUALIFIED_DATA='ef54b0f8cad59c04504809dc6c699a9db21203a8'
METHOD_SOURCE='97b237fcf41263e144187b0c76317ecf2a2adbd2'
RECEIPT_SHA256='2e61f2ffb1cb573291891059a4322ca63b06aed9267c531e3b6ee2bd4ec40c45'
ORIGINAL_RECEIPT_SHA256='427926b2dd2da8a9d19f150277a0fb40747689aaaf00c5511f78a9358fdcb6ff'
SCIENCE_ARCHIVE='SWKMEAN63_QUALIFIED_FOUR_HOST_INDEPENDENT_NATIVE_GROWTH_STRESS_COLD_PUBLIC_SOURCE_AND_ORIGINAL_OBSERVER_ROLES_RAW_V6'
SCIENCE_SHA256='3fe0e6b952e30d130e0b424531682606db5bf261d5d2419a4ac1ec2ce2cb9e6f'
SEALED='a6911dcee361951ccb6d3fcbb778b074908d4406'
H=lambda b:hashlib.sha256(b).hexdigest();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
FCI='.github/workflows/fci-canonical.yml'
FROSS_CACHE='.github/workflows/fci107-rossfast-transform-cache-admission.yml'
OLD_SELECTION_RECORD=PREFIX+'SWKMEAN62_PR1857_CHECKOUT_CAPACITY_CORRECTION_TEST_SELECTION_V1.json'
SELECTION_RECORD=PREFIX+'SWKMEAN63_CURRENT_OWNER_PR_TEST_SELECTION_V1.json'
HOOK='          if [[ -f tests/nomacro_drainage/mean7_crop63_verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_drainage/mean7_crop63_verify.py > "$RUNNER_TEMP/modular-feedback/mean7-crop63-admission.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/mean7-crop63-admission.json\n'


def inherited_tree():
 before,now=tree(PARENT),tree('HEAD');assert before.keys()<=now.keys()
 allowed=PROGRAM_FILES|{'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',FCI,FROSS_CACHE,PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in before:
  if path not in allowed:assert now[path]==before[path],'Changed inherited admitted dependency: '+path
 assert git('rev-parse','HEAD:src')==git('rev-parse',PARENT+':src'),'Changed admitted canonical physical source tree'
 actual,prior=git('cat-file','blob','HEAD:'+FCI),git('cat-file','blob',PARENT+':'+FCI)
 assert actual.count(HOOK.encode())==actual.count(ARTIFACT.encode())==1 and actual.replace(HOOK.encode(),b'          ',1).replace(ARTIFACT.encode(),b'',1)==prior,'Changed canonical workflow beyond exact crop63 owner dispatch/artifact'
 actual,prior=git('cat-file','blob','HEAD:'+FROSS_CACHE),git('cat-file','blob',PARENT+':'+FROSS_CACHE)
 assert actual.count(SELECTION_RECORD.encode())==1 and actual.replace(SELECTION_RECORD.encode(),OLD_SELECTION_RECORD.encode(),1)==prior,'Changed RossFast workflow beyond exact current work-unit selection reference'
 return dict(actual_canonical=PARENT,whole_production_SRC_unchanged=True,existing_RossFast_and_FSI_owner_bodies_and_guards_unchanged=True)


def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source63 anchor not sealed'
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
 new=b' import mean7_crop63_verify as closed_owner\n';old=b' import mean7_thermal62_verify as closed_owner\n';assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,unchanged_inherited_owner_registration=preservation,source_or_HEAD_projected=False)

def validate_raw(proof):
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA)
 with ExitStack() as st:
  a=Archive(proof,SCIENCE_ARCHIVE,st);assert a.record['sha256']==SCIENCE_SHA256
  records=json.loads(a.get('SWKMEAN63_QUALIFIED_RAW_RECORDS_V1.json'));assert len(records)==11
 checked=0;compressed_bytes=0
 for stem,pin in records.items():
  path=PREFIX+stem+'.json';body=git('cat-file','blob',proof.revision+':'+path);m=json.loads(body)
  assert H(body)==pin['manifest_sha256'] and m['sha256']==pin['sha256'] and m['bytes']==pin['bytes'] and len(m['parts'])==pin['parts'],'Changed qualified crop63 archive manifest: '+path
  assert current[path]==qualified[path],'Changed qualified crop63 raw Git object: '+path
  digest=hashlib.sha256();size=0
  for part in m['parts']:
   path=PREFIX+part['file'];assert current[path]==qualified[path],'Changed qualified crop63 raw Git object: '+path
   b=git('cat-file','blob',proof.revision+':'+path);assert len(b)==part['bytes'] and H(b)==part['sha256'];digest.update(b);size+=len(b);checked+=1
  assert size==pin['bytes'] and digest.hexdigest()==pin['sha256'];compressed_bytes+=size
 for path in [PREFIX+SCIENCE_ARCHIVE+'.json',PREFIX+SCIENCE_ARCHIVE+'.zip',PREFIX+'SWKMEAN63_SCIENTIFIC_QUALIFICATION_V1.json']:
  assert current[path]==qualified[path],'Changed independent crop63 scientific custody: '+path
 return dict(actual_qualified_data=QUALIFIED_DATA,original_producer_archives=11,science_archive=SCIENCE_ARCHIVE,compressed_bytes_checked=compressed_bytes,actual_parts_hashed=checked,original_SOURCE_BUILD_native_input_and_failure_roles_retained=True)


def science(proof):
 flat=git('cat-file','blob',proof.revision+':'+PREFIX+'SWKMEAN63_SCIENTIFIC_QUALIFICATION_V1.json');assert H(flat)==RECEIPT_SHA256
 q=json.loads(flat)
 assert q['status']=='BOUNDED_EXPLICIT_MEAN7_CROP_ROOT_HEAT_WATER_CDE_AGE_INDEPENDENT_FOUR_HOST_SCIENCE_QUALIFIED_CANONICAL_ADMISSION_PENDING'
 assert q['actual_parent_canonical']==PARENT and q['actual_reviewed_production_source']=='4ef62f267b2b37be99aa9403f7cb84342202d55e'
 assert tuple(q[k] for k in ('actual_contexts','actual_primary_days','exact_full_native_and_original_output_cold_windows','actual_restored_native_pointwise_nodes','WOFOST_positive_biomass_growth_contexts','simple_active_phenology_and_root_extension_contexts','public_contexts','public_native_endpoints','public_one_day_trials_separate','coherent_nonfinite_WOFOST_native_refusals','genuine_current_native_controls','early_source_refusals'))==(56,224,56,5712,28,28,14,112,56,8,4,6)
 assert Decimal(q['minimum_measured_positive_WOFOST_root_growth_kg_ha'])>0
 for k in ('maximum_daily_water_cm','maximum_every_prefix_water_cm','maximum_daily_CDE_mg_cm2','maximum_every_prefix_CDE_mg_cm2'):assert Decimal(q[k])<=Decimal('1e-10')
 assert (q['Hupsel1096_daily_cm'],q['Hupsel1096_stronger_prefix_failure_cm'])==('9.99765498e-11','2.6692277665e-10')
 for k in ('canonical_admission','historical_field_calibration','source_BUILD_native_and_failure_identities_rewritten','new_physical_inventory','native_layout_changed','full_heat_energy_PDE_equivalence_claimed','whole_WOFOST_or_oxygen_physiology_qualified','universal_inner_donor_substep_rollback_claimed','chemically_active_plant_uptake_or_new_plant_chemical_store_claimed','old_primary_periods_reexecuted','excluded_SWTILL1_SWBOTB9_model_or_negative_selections'):assert not q[k]
 reports={}
 with ExitStack() as st:
  a=Archive(proof,SCIENCE_ARCHIVE,st);assert a.record['sha256']==SCIENCE_SHA256
  for name in a.names:a.get(name)
  original=a.get('SWKMEAN63_SCIENTIFIC_QUALIFICATION_V1.json');assert H(original)==ORIGINAL_RECEIPT_SHA256 and json.loads(original)==q
  identity=json.loads(a.get('SCIENTIFIC_METHOD_SOURCE_IDENTITY_AND_ORIGINAL_OBSERVER_ROLES_V1.json'))
  assert identity['original_scientific_receipt_raw_bytes_sha256']==ORIGINAL_RECEIPT_SHA256 and identity['flat_Git_scientific_receipt_bytes_sha256']==RECEIPT_SHA256
  executed=Archive(proof,'SWKMEAN63_COMPLETE_CURRENT_WINDOWS_NATIVE_COLD_PUBLIC_PROVIDER_AND_ORIGINAL_OBSERVER_ROLES_RAW_V5',st)
  b0=executed.get('actual-controllers/mean7_crop63_archive_science.py')
  assert H(b0)==identity['original_executed_archive_observer_whole_body_sha256']=='4c18e91d019d65005d8d5939a39e16070256f60917dd2fe3a3309912fadb10d2'
  assert git('cat-file','blob','HEAD:tests/nomacro_drainage/mean7_crop63_archive_science.py')==b0
  # V6 retains the later B1 observer extension; B0 is the actual four-report producer in V5.
  b1=a.get('actual-controllers/mean7_crop63_archive_science.py')
  defs=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  old_defs,new_defs=defs(b0),defs(b1)
  assert set(new_defs)-set(old_defs)=={'native_controls'} and all(new_defs[n]==body for n,body in old_defs.items())
  current_guard=defs(git('cat-file','blob','HEAD:tests/nomacro_drainage/mean7_crop63_guard_science.py'))
  assert current_guard['native_controls']==new_defs['native_controls']
  for label,pin in q['exact_independent_reports'].items():
   body=a.get(pin['file']);assert H(body)==pin['sha256'];v=json.loads(body);reports[label]=v
   assert v['status'].endswith('COLD_AND_PUBLIC_PASS') and len(v['contexts'])==14
   assert (v['actual_primary_days'],v['actual_full_native_and_original_output_cold_windows'])==(56,14)
   assert v['compiler_executions']==v['model_executions']==v['old_primary_periods_reexecuted']==0
   for c in v['contexts']:
    n=c['retained_native'];assert n['status']=='INDEPENDENT_RETAINED_CROP63_WATER_CONSTITUENT_FULL_NATIVE_COLD_AND_ORIGINAL_OUTPUT_PASS' and n['exact_complete_native_cold']
    for key in ('daily_water_max_cm','every_prefix_water_max_cm','daily_CDE_max_mg_cm2','every_prefix_CDE_max_mg_cm2'):assert Decimal(n[key])<=Decimal('1e-10')
    for key in ('native_object_and_node_laws','actual_uptake_and_stress'):assert c[key]['status'].endswith('_PASS')
    growth=c['actual_growth']
    if c['native_object_and_node_laws']['crop_type']==1:
     assert growth['status']=='ACTIVE_ORIGINAL_SIMPLE_PHENOLOGY_AND_ROOT_EXTENSION_WOFOST_BIOMASS_CORRECTLY_INACTIVE' and growth['DVS']>0 and growth['RD_cm']>0
    else:assert growth['status']=='ORIGINAL_WOFOST_INITIAL_ROOT_MASS_VS_ACTUAL_RESTORED_POSITIVE_ROOT_BIOMASS_GROWTH_PASS'
   for name,digest in v['actual_external_observer_sources'].items():
    assert H(b0 if name=='mean7_crop63_archive_science.py' else a.get('actual-controllers/'+name))==digest
  assert sum(v['actual_public_contexts'] for v in reports.values())==14
  controls=a.get('SWKMEAN63_FOUR_HOST_COHERENT_NATIVE_GUARD_INDEPENDENT_GIT_READ_V1.json');assert H(controls)==q['coherent_native_guard_report_sha256']
  for v in json.loads(controls).values():
   assert v['genuine_controls']==1 and v['nonfinite_refusals']==2
   assert [o['READY'] for o in v['observations']]==[True,False,False] and all(o['original_binding_and_receipt_unchanged'] for o in v['observations'])
  early=a.get('SWKMEAN63_SIX_EARLY_SOURCE_CONTROLS_V1.json');assert H(early)==q['early_source_control_report_sha256'] and len(json.loads(early)['controls'])==6
  for name in ('mean7_crop63_archive_science.py','mean7_crop63_growth_science.py','mean7_crop63_parent_admission.py','mean7_crop63_source_inheritance.py'):
   path='tests/nomacro_drainage/'+name
   assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',METHOD_SOURCE+':'+path),'Changed qualified scientific reader: '+path
 return dict(qualification_receipt=q,independent_reports_checked=4,original_receipt_sha256=ORIGINAL_RECEIPT_SHA256,flat_Git_receipt_sha256=RECEIPT_SHA256,compiler_executions=0,model_executions=0)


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

def verify():
 current=source();proof=GitArchiveSource(R,current['actual_head']);raw=validate_raw(proof);parent=parent_admission(proof.revision);macro=inherited_macro();checked=science(proof);selected=selection_source()
 return dict(status='BOUNDED_EXPLICIT_MEAN7_CROP63_CURRENT_SOURCE_FOUR_HOST_NATIVE_GROWTH_STRESS_COLD_PUBLIC_AND_TRUE62_CANONICAL_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_nonmacro_canonical=parent,inherited_actual_macro_canonical=macro,actual_owner_test_selection=selected,independent_science_and_original_custody=checked,actual_primary_days=224,actual_cold_windows=56,public_native_endpoints=112,public_one_day_trials_separate=56,native_pointwise_nodes=5712,coherent_nonfinite_native_refusals=8,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True

def publication_dependencies_unchanged():
 guard_previous_source();assert not git('diff','--name-only',PARENT,'HEAD','--','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90');return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
