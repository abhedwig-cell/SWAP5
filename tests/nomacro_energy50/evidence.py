"""Genuine admitted predecessor and original current native science; zero models."""
import copy,hashlib,io,json,zipfile
from decimal import Decimal as D
from tests.nomacro_energy50.current_scope import BASE,SCI,FCI,PUB,RC1,blob,git,tree
from tests.nomacro_energy48.evidence import archive
H=lambda b:hashlib.sha256(b).hexdigest()
CODE='640dea047e90723e306b4fa57e95d8483dd346f6';META='778bf3ebbb261b39f1627a7c438cb48a2c5ff510'
def formal_predecessor():
 code,cm=archive(CODE,'integration/nomacro-energy49/AUDIT/ENERGY49_CODE_ADMISSION_RAW_V1.zip','46a3414965126c4d897f9fbfe4520777480683a955c2b5b178045f8aa540a727');meta,mm=archive(META,'integration/nomacro-energy49/AUDIT/ENERGY49_METADATA_SCOPE_V1.zip','0f09e39b096afeedccd99e3ac46fcbf03d17bfc8cbe1e88d8c1a42392efd1b5b');actors=cm['actual_admission'];ma=mm['actual_metadata'];assert ma['P']==actors['M']==mm['original_admitted_code_M']and ma['M']==BASE and mm['code_custody_data']==CODE;reports=[]
 for label in ['C','S','M']:
  actor=actors[label];assert git('rev-parse',actor+'^{tree}').decode().strip()==actors['actual_tree'];assert code.read('actors/'+label+'.commit')==git('cat-file','commit',actor);r=json.loads(code.read('actors/'+label+'.json'));assert r['actual_head']==r['scope']['actual_head']==actor and r['actual_tree']==actors['actual_tree'];n=copy.deepcopy(r);n.pop('actual_head');n['scope'].pop('actual_head');reports.append(n)
 assert reports[0]==reports[1]==reports[2];mr=[]
 for label in ['C','S','M']:
  actor=ma[label];assert git('rev-parse',actor+'^{tree}').decode().strip()==ma['actual_tree'];assert meta.read('METADATA_'+label+'.commit')==git('cat-file','commit',actor);r=json.loads(meta.read('METADATA_ACTUAL_'+label+'.json'));assert r['actual_metadata_head']==actor and r['admitted_code_M']==actors['M'];r.pop('actual_metadata_head');mr.append(r)
 assert mr[0]==mr[1]==mr[2]
 for a in [actors,ma]:
  for label in ['S','M']:assert git('show','-s','--format=%P',a[label]).decode().split()==[a['P'],a['C']]
 changed={r.decode()for r in git('diff','--name-only',actors['M'],BASE).splitlines()};assert changed=={'integration/nomacro-energy49/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
 for label,name in [('S','PR_SOURCE_HTTP.zip'),('M','CANONICAL_SOURCE_HTTP.zip')]:
  z=zipfile.ZipFile(io.BytesIO(code.read('audit/'+name)));assert z.testzip()is None;paths=[p for p in z.namelist()if p.endswith('nomacro-energy49.json')];assert len(paths)==1;assert json.loads(z.read(paths[0]))==json.loads(code.read('actors/'+label+'.json'))
 assert actors['premerge_guard_observed_zero_exit_before_separate_merge_call']and actors['PR_selected_terminal_success']==11 and actors['canonical_selected_terminal_success']==5 and ma['premerge_guard_observed_zero_exit_before_separate_merge_call']
 return dict(status='ACTUAL_CLOSED_E49_CODE_FOUR_METADATA_C_S_M_AND_ORIGINAL_HTTP_EXACT',code_data=CODE,metadata_data=META,code_actors={k:actors[k]for k in ['P','C','S','M','actual_tree']},metadata_actors={k:ma[k]for k in ['P','C','S','M','actual_tree']},retained_original_M_report_sha256=H(code.read('actors/M.json')),all_prior_scientific_macro_crop_and_functional_capabilities_held_by_exact_original_source_report=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False,cancelled_jobs_not_scientific_PASS=True,compiler_executions=0,model_executions=0)
# Append after the genuine formal-predecessor implementation and resolve only
# from the actual completed native raw/compact custody receipts.
DATA='927c1d4ccd5ab5885d30e33e6af9b32519c5baa2';RAW='f148ae3e17c5fb443353cb293dccaeaceb0dcf8c';PATH='integration/nomacro-energy50/AUDIT/ENERGY50_SCIENCE_CLOSURE_V1.zip';SHA='c6ccfb214c972671588a59cc652a8b220b4f4924a8462eb082ad936f1aae6b0c'
RUN=48440871947
READERS={16353470314:'33536d82a44602aca79387e5d0e4be3f155d3c53',16351208322:'33536d82a44602aca79387e5d0e4be3f155d3c53',16351597161:'7c1c7f41f852255cc2276f9cb93327d9fbd93055',16351467420:'7c1c7f41f852255cc2276f9cb93327d9fbd93055'}

def compact():return archive(DATA,PATH,SHA)
def validate_dependencies(current,dependencies):
 for name,row in tree(BASE).items():
  if name not in [FCI,PUB,RC1]:assert current.get(name)==row,('Changed inherited admitted scientific source or oracle',name)
 for name,pin in dependencies.items():assert current.get(name)==pin['git_entry'],('Changed qualified scientific dependency',name)

def native_science():
 z,mf=compact();closure=json.loads(z.read('CLOSURE.json'));assert closure['scientific_source']==SCI and closure['original_run']==RUN and closure['original_HTTP_readers']=={str(k):v for k,v in READERS.items()}and closure['raw_data_commit']==RAW and closure['all_raw_bytes_parts_outer_and_original_nested_HTTP_CRC_and_member_SHA_previously_verified'];rawtree=tree(RAW);assert git('rev-parse',RAW+'^{tree}').decode().strip()==closure['raw_data_tree'];parts=json.loads(z.read('RAW_PART_GIT_IDENTITIES.json'));assert len(parts)==closure['raw_parts']
 for name,pin in parts.items():assert rawtree[name]==pin['git_entry']and pin['git_entry'].split()[:2]==['100644','blob']
 pin=closure['raw_index'];b=blob(RAW,pin['path']);assert rawtree[pin['path']]==pin['git_entry']and len(b)==pin['bytes']and H(b)==pin['sha256']and b==z.read('raw-index/NATIVE.json');index=json.loads(b);assert index['sha256']==pin['zip_sha256']and index['bytes']==pin['zip_bytes']
 for p in index['parts']:assert parts[p['path']]['sha256']==p['sha256']and parts[p['path']]['bytes']==p['bytes']
 custody=json.loads(z.read('RAW_CUSTODY_RESULT.json'));assert custody['data_commit']==RAW and custody['actual_storage_source']==closure['actual_raw_storage_source']and custody['all_actual_Git_outer_and_original_nested_HTTP_CRC_and_member_SHA_verified'];deps=json.loads(z.read('SCIENTIFIC_DEPENDENCIES.json'));validate_dependencies(tree('HEAD'),deps)
 api=json.loads(z.read('native-main/API.json'));assert api['source']==SCI and api['run']==RUN and len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs']);actual_run=api['original_run'];assert actual_run['head_sha']==SCI and actual_run['event']=='push'and actual_run['head_branch']=='codex/nomacro-energy50-persistent-phase'and actual_run['status']=='completed'and actual_run['conclusion']=='success';reports=[]
 for row in api['artifacts']:
  aid=row['id'];body=z.read(f'http-read/{aid}/RESULT.json');r=json.loads(body);assert r['actual_reader_source']==READERS[aid]and r['original_scientific_source']==SCI and r['original_run']==RUN and r['original_HTTP_artifact']==aid and r['original_HTTP_sha256']==row['digest'][7:];assert row['workflow_run']['head_sha']==SCI and row['workflow_run']['id']==RUN
  assert r['status']=='ORIGINAL_NATIVE_HTTP_ALL_CRC_SHA_CURRENT_COMPILER_PRODUCTS_AND_FRESH_100_DIGIT_COMPONENT_OWNER_ACTUAL_WATER_FULL_ENERGY_COLD_REFUSAL_PASS'
  assert r['downloaded_binary_executions']==r['compiler_calls']==r['model_calls']==r['original_numerical_compiles']==r['original_periods_repeated']==r['excluded_pair_actual_selections']==0 and r['actual_compile_link_executions']==14;assert r['all_original_compiler_products_and_source_bytes_verified']and r['all_original_CRC32_and_member_SHA256_verified']and r['original_independent_parent_witness_bytes_exact']and r['original_HTTP_read_directly_without_bulk_extraction']and not r['whole_SWAP_energy_qualified']
  c=r['fresh_component'];o=r['fresh_owner'];e=r['fresh_actual_water_energy'];cold=r['fresh_full_native_cold_refusal'];assert c['positive_cases']==4 and c['negative_cases']==12 and D(c['maximum_full_external_energy_J_m2'])<=D('1e-5')
  if r.get('original_completed_component_read_reused'):assert c['actual_reader_source']==r['actual_component_reader']=='33536d82a44602aca79387e5d0e4be3f155d3c53'
  else:assert c['actual_reader_source']==r['actual_reader_source']
  assert o['genuine_post_acceptance_refusal']and o['valid_retry_without_owned_restore_exact']and o['fresh_worker_complete_words_exact']and o['complete_phase_cache_exact_to_actual_GNU_records']and o['every_soil_cache_field_exact_to_actual_cells']and len(o['typed_codec_negatives'])==20 and o['primary_mass_advanced_by_actual_ports_only']and o['full_energy_includes_primary_ice_enthalpy']
  assert o['actual_reader_source']==e['actual_reader_source']==cold['actual_reader_source']==READERS[aid]
  for key in ['maximum_cell_J_cm2','maximum_interval_J_cm2','maximum_combined_full_origin_J_cm2']:assert D(e[key])<=D('1e-9')
  assert D(e['maximum_combined_mass_kg_m2'])<=D('1e-12')and len(e['days'])==2 and all(d['complete_all_native_words_exact_except_explicit_calendar_canonicalization']and d['original_end_SNOW_primary_join']for d in e['days']);assert e['all_complete_phase_and_soil_cache_fields_verified']and e['all_primary_mass_and_enthalpy_native_words_verified']and e['actual_initial_parents']==e['actual_root_groups']==e['thermal_steps']+2
  refusal=e['genuine_physical_refusal'];assert refusal['genuine_status']==5024 and refusal['genuine_physical_status']==5005 and refusal['all_direct_and_no_restore_retry_physical_parents_exact']and refusal['no_root_bound']['no_root_in_declared_domain']and D(refusal['no_root_bound']['upper_domain_source_residual_J_m2'])<0
  assert cold['same_complete_source_input_build_binding']and cold['genuine_after_acceptance_refusal_and_no_restore_retry']and cold['cold_cell_frames_exact']==cold['cold_complete_owner_cache_frames_exact']>0 and cold['cold_parent_physical_records_exact']>0 and cold['unchanged_hot_100_digit_parent_arithmetic_reused_only_after_literal_body_equality']and all(p['every_byte_exact']for p in cold['files'].values())
  assert cold['every_cold_binary_body_fully_read_and_hashed']and cold['hot_original_body_hashes_reused_from_complete_actual_independent_read']and cold['all_phase_context_forcing_and_soil_packet_bytes_exact']and cold['all_initial_and_caloric_binary_bytes_exact']
  reports.append(dict(original_HTTP_id=aid,original_HTTP_sha256=r['original_HTTP_sha256'],original_HTTP_reader=READERS[aid],original_component_reader=c['actual_reader_source'],compiler_sha256=r['compiler_sha256'],optimization=r['optimization'],actual_thermal_steps=e['thermal_steps'],actual_initial_parents=e['actual_initial_parents'],actual_soil_parents=e['actual_soil_parents'],actual_phase_parents=e['actual_phase_parents'],maximum_full_origin_J_cm2=e['maximum_combined_full_origin_J_cm2'],maximum_mass_kg_m2=e['maximum_combined_mass_kg_m2'],actual_original_fresh_report_sha256=H(body)))
 assert len({(r['compiler_sha256'],r['optimization'])for r in reports})==4
 return dict(status='ACTUAL_IMMUTABLE_NATIVE4_CONSERVATIVE_PRIMARY_MASS_PERSISTENT_PHASE_FULL_ENERGY_ORIGIN_COMPLETE_COLD_GENUINE_REFUSAL_REUSED_WITH_CURRENT_SEMANTIC_SOURCES_EXACT',scientific_source=SCI,scientific_run=RUN,original_HTTP_readers=READERS,compact_data=DATA,compact_sha256=SHA,raw_data=RAW,raw_parts=len(parts),raw_original_nested_members_previously_verified_by_actual_storage=custody['actual_storage_source'],raw_parts_rehashed_in_this_source_gate=False,unchanged_raw_identity_inherited_from_actual_verified_custody=True,raw_Git_entries_exact=True,physical_source_dependencies_exact=len(deps),original_native_reports=reports,actual_thermal_steps=sum(r['actual_thermal_steps']for r in reports),maximum_full_origin_J_cm2=str(max(D(r['maximum_full_origin_J_cm2'])for r in reports)),maximum_mass_kg_m2=str(max(D(r['maximum_mass_kg_m2'])for r in reports)),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
