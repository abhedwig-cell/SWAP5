"""Genuine admitted predecessor and original current native science; zero models."""
import copy,hashlib,io,json,zipfile
from decimal import Decimal as D
from tests.nomacro_energy51.current_scope import BASE,SCI,FCI,PUB,RC1,blob,git,tree
from tests.nomacro_energy48.evidence import archive
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='165598b1011ac76fa9b62b5630e43cd83e4c8668';RAW='df616698fb75ad8a514ae7a34c3907f1b661d12c'
PATH='integration/nomacro-energy51/AUDIT/ENERGY51_SCIENCE_CLOSURE_V1.zip';SHA='43d7fcf44d912e5ca6a569407b62b0ce0fc2849cd7473ad4e6809ad87fbb219c'
RUN=48464456289;READER='dbd0916f683a1307139cc1d6d1008d18aff80a3c'
COMPILERS={'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e','863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6'}
COMPONENTS=['ready','identity','steps','clock','liquid','phase_mass','energy_origin','energy_exterior','mass_origin','mass_exterior','water','temperature']

def compact():return archive(DATA,PATH,SHA)

def validate_dependencies(current,dependencies):
 for name,row in tree(BASE).items():
  if name not in [FCI,PUB,RC1]:assert current.get(name)==row,('Changed inherited admitted scientific source or oracle',name)
 for name,pin in dependencies.items():assert current.get(name)==pin['git_entry'],('Changed qualified scientific dependency',name)

def native_science():
 z,mf=compact();cl=json.loads(z.read('CLOSURE.json'));assert cl['scientific_actor']==SCI and cl['original_run_id']==RUN and cl['actual_independent_readers']==[READER] and cl['raw_data_commit']==RAW and cl['all_raw_actual_Git_and_original_nested_HTTP_CRC_member_SHA_previously_read_back']
 rt=tree(RAW);assert git('rev-parse',RAW+'^{tree}').decode().strip()==cl['raw_data_tree'];parts=json.loads(z.read('RAW_PART_GIT_IDENTITIES.json'));assert len(parts)==cl['raw_parts']==8
 for name,pin in parts.items():assert rt[name]==pin['git_entry'] and pin['git_entry'].split()[:2]==['100644','blob']
 pin=cl['raw_index'];b=blob(RAW,pin['path']);assert rt[pin['path']]==pin['git_entry'] and len(b)==pin['bytes'] and H(b)==pin['sha256'] and b==z.read('raw-index/NATIVE.json');index=json.loads(b);assert index['sha256']==pin['zip_sha256'] and index['bytes']==pin['zip_bytes']
 for p in index['parts']:assert parts[p['path']]['sha256']==p['sha256'] and parts[p['path']]['bytes']==p['bytes']
 custody=json.loads(z.read('RAW_CUSTODY_RESULT.json'));assert custody['data_commit']==RAW and custody['actual_storage_source']==cl['actual_raw_storage_source'] and custody['all_actual_original_HTTP_members_crc_sha_read_back'] and custody['all_original_source_and_failure_roles_preserved']
 deps=json.loads(z.read('SCIENTIFIC_DEPENDENCIES.json'));assert len(deps)==cl['semantic_source_dependencies']==42;validate_dependencies(tree('HEAD'),deps)
 api=json.loads(z.read('native-main/API.json'));assert api['run']['head_sha']==SCI and api['run']['id']==RUN and len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in api['jobs'])
 ar=api['run'];assert ar['head_sha']==SCI and ar['event']=='push' and ar['head_branch']=='codex/nomacro-energy51-original-b1-contract' and ar['status']=='completed' and ar['conclusion']=='success'
 closure=json.loads(z.read('NATIVE4_CLOSURE.json'));assert closure['scientific_actor']==SCI and closure['run_id']==RUN and closure['native_four_contexts_qualified'] and closure['actual_native_jobs_terminal_success']==4
 pins={r['artifact_id']:r for r in cl['original_read_reports']};contexts={r['artifact_id']:r for r in closure['contexts']};reports=[]
 for row in api['artifacts']:
  aid=row['id'];body=z.read(f'http-read/{aid}/RESULT.json');r=json.loads(body);assert H(body)==pins[aid]['report_sha256']==contexts[aid]['fresh_report_sha256'] and pins[aid]['reader']==READER
  assert r['status']=='ALL_ORIGINAL_HTTP_CRC_SOURCE_COMPILER_PRODUCTS_AND_FRESH_100_DIGIT_FULL_ENERGY_NATIVE_COLD_READ_PASS' and r['artifact_id']==aid and r['original_scientific_actor']==SCI and r['original_run_id']==RUN and r['actual_reader_source']==READER
  assert r['original_archive_sha256']==row['digest'][7:]==contexts[aid]['sha256'] and r['original_archive_bytes']==row['size_in_bytes']==contexts[aid]['bytes'] and row['workflow_run']['head_sha']==SCI and row['workflow_run']['id']==RUN
  for k in ['all_original_members_crc_sha_read','all_original_source_snapshots_and_selected_dependencies_exact','all_90_original_application_objects_exact','all_new_objects_and_actual_interfaces_exact','all_original_caller_and_case_inverses_exact','producer_contract_identity_bound_to_actual_original_bytes','independent_arithmetic_equal_to_original_witness']:assert r[k],k
  assert r['accepted_original_compiler_products_data']=='53e0f6b2f871a3cdbf2961ebefab2ea743e64009' and not r['downloaded_binaries_executed'] and not r['bulk_extraction']
  for k in ['compiler_executions','model_executions','old_original_periods_reexecuted','excluded_pair_actual_selections']:assert r[k]==0
  c,o,e=r['component_summary'],r['owned_summary'],r['independent_full_energy_summary']
  for q in [c,o,e]:assert q['actual_reader_source']==READER and not q['whole_SWAP_energy_qualified'] and q['historical_scientific_equivalence']=='NOT_QUALIFIED'
  assert c['positive_cases']==4 and c['negative_cases']==14 and c['all_actual_parents_read'] and c['input_and_proposal_and_observer_and_direct_retry_bytes_exact'];assert D(c['maximum_cell_J_cm2'])<=D('1e-9') and D(c['maximum_combined_interval_J_m2'])<=D('1e-5') and D(c['maximum_combined_mass_kg_m2'])<=D('1e-12')
  assert c['local_negative_control']=='EQUAL_OPPOSITE_LOCAL_ERRORS_WITH_COLUMN_CANCELLATION_REFUSED' and c['internal_contact_negative_control']=='DOUBLE_COUNTED_INTERNAL_CONTACT_REFUSED'
  assert o['all_state_components_serialized']==COMPONENTS and o['manufactured_intervals']==3 and o['fresh_cold_intervals']==2 and o['native_negative_imports_per_process']==15 and o['full_accepted_state_refusal_and_retry_bytes_exact'] and o['all_cold_physical_state_bytes_exact']
  assert D(o['maximum_cell_J_cm2'])<=D('1e-9') and D(o['maximum_origin_J_cm2'])<=D('1e-9') and D(o['maximum_origin_mass_kg_m2'])<=D('1e-12')
  assert e['actual_build_and_execution_source']==SCI and e['compiler_sha256']==r['compiler_sha256'] and e['native_state_coverage']['all_components']==COMPONENTS and not e['native_state_coverage']['accepted_diagnostic_caches_exist']
  for k in ['maximum_cell_J_cm2','maximum_interval_J_cm2','maximum_full_origin_J_cm2']:assert D(e[k])<=D('1e-9')
  assert D(e['maximum_origin_mass_kg_m2'])<=D('1e-12') and e['actual_intervals']==contexts[aid]['actual_intervals'] and e['actual_cold_intervals']>0 and e['actual_hot_phase_parents']==2*(e['actual_intervals']+1) and e['actual_hot_soil_parents']==e['actual_intervals']+1
  assert set(e['full_original_native_files'])=={'result.end','macro.bin'} and all(p['bytes']>0 and len(p['sha256'])==64 for p in e['full_original_native_files'].values())
  assert e['refusal_snapshot']['bytes']==121852 and e['refusal_snapshot']['full_accepted_pending_and_declared_original_public_thermal_bytes_exact'] and e['all_cold_state_and_actual_parent_bytes_exact'] and e['cold_parent_arithmetic_inherited_only_after_actual_full_byte_identity']
  assert e['manufactured_scope_not_historical_or_field_parameters'] and e['original_B1_default_unchanged'] and not e['original_B1_numerical_defect_established'] and not e['universal_private_water_crop_rollback_qualified']
  omitted=r['omitted_hidden_HTTP_workflow_recovered_only_from_actual_Git'];assert len(omitted)==1 and omitted[0]['path']=='.github/workflows/nomacro-energy51.yml' and omitted[0]['git_actor']==SCI and not omitted[0]['original_HTTP_member_present']
  reports.append(dict(original_HTTP_id=aid,original_HTTP_sha256=r['original_archive_sha256'],original_HTTP_reader=READER,compiler_sha256=r['compiler_sha256'],optimization=r['optimization'],actual_intervals=e['actual_intervals'],actual_phase_parents=e['actual_hot_phase_parents'],actual_soil_parents=e['actual_hot_soil_parents'],maximum_full_origin_J_cm2=e['maximum_full_origin_J_cm2'],maximum_mass_kg_m2=e['maximum_origin_mass_kg_m2'],fresh_report_sha256=H(body)))
 assert {(r['compiler_sha256'],r['optimization'])for r in reports}=={(c,o)for c in COMPILERS for o in ['O0','O2']} and sum(r['actual_intervals']for r in reports)==2232
 return dict(status='ACTUAL_IMMUTABLE_NATIVE4_PARTIAL_LIQUID_DRAIN_POSITIVE_ICE_FULL_ENERGY_FIXED_ORIGINS_REAL_REFUSAL_AND_COMPLETE_COLD_WITH_CURRENT_SEMANTIC_SOURCES_EXACT',scientific_source=SCI,scientific_run=RUN,original_HTTP_reader=READER,compact_data=DATA,compact_sha256=SHA,raw_data=RAW,raw_parts=len(parts),raw_original_nested_members_previously_verified_by_actual_storage=custody['actual_storage_source'],raw_parts_rehashed_in_this_source_gate=False,unchanged_raw_identity_inherited_from_actual_verified_custody=True,raw_Git_entries_exact=True,physical_source_dependencies_exact=len(deps),original_native_reports=reports,actual_intervals=sum(r['actual_intervals']for r in reports),maximum_full_origin_J_cm2=str(max(D(r['maximum_full_origin_J_cm2'])for r in reports)),maximum_mass_kg_m2=str(max(D(r['maximum_mass_kg_m2'])for r in reports)),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
CODE='6d58a45b46af450bd6f0d909f95c1ecd4ac69333';META='21a7c25b1f117c11925cdd8ff9aa7dfc5cd9c0a7'
def formal_predecessor():
 code,cm=archive(CODE,'integration/nomacro-energy50/AUDIT/ENERGY50_CODE_ADMISSION_RAW_V1.zip','d44d5a6a1cf5be7afd416ebc62361b6d6f0fa858344faba9346b1648893f13db');meta,mm=archive(META,'integration/nomacro-energy50/AUDIT/ENERGY50_METADATA_SCOPE_V1.zip','206ddf587ffa17a0579db2388ebe8b81d83306fac7014d477e0853635a6e85d6');actors=cm['actual_admission'];ma=mm['actual_metadata'];assert ma['P']==actors['M']==mm['original_admitted_code_M']and ma['M']==BASE and mm['code_custody_data']==CODE;reports=[]
 for label in ['C','S','M']:
  actor=actors[label];assert git('rev-parse',actor+'^{tree}').decode().strip()==actors['actual_tree'];assert code.read('actors/'+label+'.commit')==git('cat-file','commit',actor);r=json.loads(code.read('actors/'+label+'.json'));assert r['actual_head']==r['scope']['actual_head']==actor and r['actual_tree']==actors['actual_tree'];n=copy.deepcopy(r);n.pop('actual_head');n['scope'].pop('actual_head');reports.append(n)
 assert reports[0]==reports[1]==reports[2];mr=[]
 for label in ['C','S','M']:
  actor=ma[label];assert git('rev-parse',actor+'^{tree}').decode().strip()==ma['actual_tree'];assert meta.read('METADATA_'+label+'.commit')==git('cat-file','commit',actor);r=json.loads(meta.read('METADATA_ACTUAL_'+label+'.json'));assert r['actual_metadata_head']==actor and r['admitted_code_M']==actors['M'];r.pop('actual_metadata_head');mr.append(r)
 assert mr[0]==mr[1]==mr[2]
 for a in [actors,ma]:
  for label in ['S','M']:assert git('show','-s','--format=%P',a[label]).decode().split()==[a['P'],a['C']]
 changed={r.decode()for r in git('diff','--name-only',actors['M'],BASE).splitlines()};assert changed=={'integration/nomacro-energy50/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
 for label,name in [('S','PR_SOURCE_HTTP.zip'),('M','CANONICAL_SOURCE_HTTP.zip')]:
  z=zipfile.ZipFile(io.BytesIO(code.read('audit/'+name)));assert z.testzip()is None;paths=[p for p in z.namelist()if p.endswith('nomacro-energy50.json')];assert len(paths)==1;assert json.loads(z.read(paths[0]))==json.loads(code.read('actors/'+label+'.json'))
 assert actors['premerge_guard_observed_zero_exit_before_separate_merge_call']and actors['PR_selected_terminal_success']==11 and actors['canonical_selected_terminal_success']==5 and ma['premerge_guard_observed_zero_exit_before_separate_merge_call']
 return dict(status='ACTUAL_CLOSED_E50_CODE_FOUR_METADATA_C_S_M_AND_ORIGINAL_HTTP_EXACT',code_data=CODE,metadata_data=META,code_actors={k:actors[k]for k in ['P','C','S','M','actual_tree']},metadata_actors={k:ma[k]for k in ['P','C','S','M','actual_tree']},retained_original_M_report_sha256=H(code.read('actors/M.json')),all_prior_scientific_macro_crop_and_functional_capabilities_held_by_exact_original_source_report=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False,cancelled_jobs_not_scientific_PASS=True,compiler_executions=0,model_executions=0)
