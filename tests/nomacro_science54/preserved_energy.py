"""New composed immutable E52 reader; old owner and arithmetic remain literal.

The original broad baseline guard also covers unrelated macro-only successors.
Current54 independently preserves the actual admitted ZERO10 baseline and all
39 original E52 semantic dependencies, without executing a closed HEAD owner.
"""
import json
from decimal import Decimal as D
from tests.nomacro_energy52.evidence import compact,DATA,PATH,SHA,H
from tests.nomacro_science54.current_scope import BASE,blob,git,tree,validate


def validate_current_energy_dependencies(current,deps):
    validate(current,lambda name:blob('HEAD',name))
    original=blob(BASE,'tests/nomacro_energy52/evidence.py').decode()
    original=original[original.index('\ndef native_science():\n')+1:original.index('\ndef formal_predecessor():')]
    derived=blob('HEAD','tests/nomacro_science54/preserved_energy.py').decode()
    derived=derived[derived.index('\ndef native_science():\n')+1:]
    assert derived.replace("validate_current_energy_dependencies(tree('HEAD'),deps)",
        "validate_dependencies(tree('HEAD'),deps)",1).strip()==original.strip()
    assert len(deps)==39
    for name,pin in deps.items():
        assert current.get(name)==pin['git_entry'],('Changed qualified energy dependency',name)
    assert not ({'app/hybrid_water/macro_crop09.f90','app/hybrid_water/macro_crop09_run.py'} & set(deps))


def native_science():
 z,mf=compact();cl=json.loads(z.read('CLOSURE.json'));assert cl['bounded_actual_water_native4_qualified']and cl['all_raw_actual_Git_and_original_nested_HTTP_CRC_member_SHA_read_back']
 deps=json.loads(z.read('SCIENTIFIC_DEPENDENCIES.json'));assert len(deps)==cl['semantic_source_dependencies']==39;validate_current_energy_dependencies(tree('HEAD'),deps);campaign_reports={}
 expected={'component-owner':('6dd2bd710172d4166fdbb22cdc13d31d02a06ccb',48475371107,'48656634fc2d625158e021d9102f88470b3418ea','0780aef07e753c6e8842e704bc211f3ea39bf921'),'actual-water':('5a6cca5101a367dc150415be4cdf028b88e595eb',48485194124,'5931d921cc205d7233a97070371c418f94ddc42f','bbad2b6a9faa629100659407421f292c31e3dadb')}
 for label,c in cl['campaigns'].items():
  science,run,reader,raw=expected[label];assert c['scientific_actor']==science and c['original_run_id']==run and c['actual_independent_reader']==reader and c['raw_data_commit']==raw
  rt=tree(raw);assert git('rev-parse',raw+'^{tree}').decode().strip()==c['raw_data_tree'];parts=json.loads(z.read(label+'/RAW_PART_GIT_IDENTITIES.json'));assert len(parts)==c['raw_parts']
  for path,pin in parts.items():assert rt[path]==pin['git_entry']and pin['git_entry'].split()[:2]==['100644','blob']
  p=c['raw_index'];ib=blob(raw,p['path']);assert rt[p['path']]==p['git_entry']and len(ib)==p['bytes']and H(ib)==p['sha256']and ib==z.read(label+'/RAW_INDEX.json');ix=json.loads(ib);assert ix['bytes']==p['zip_bytes']and ix['sha256']==p['zip_sha256']
  for row in ix['parts']:assert parts[row['path']]['sha256']==row['sha256']and parts[row['path']]['bytes']==row['bytes']
  custody=json.loads(z.read(label+'/RAW_CUSTODY_RESULT.json'));assert custody['data_commit']==raw and custody['actual_storage_source']==c['actual_raw_storage_source']and custody['all_actual_original_HTTP_members_crc_sha_read_back']
  api=json.loads(z.read(label+'/API.json'));ar=api['run'];assert ar['head_sha']==science and ar['id']==run and ar['event']=='push'and ar['head_branch']=='codex/nomacro-energy52-terminal-transition'and ar['status']=='completed'and ar['conclusion']=='success'
  assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs']);qualification=json.loads(z.read(label+'/QUALIFICATION.json'));assert qualification['scientific_actor']==science and qualification['native_four_contexts_qualified'];pins={p['artifact_id']:p for p in c['original_read_reports']};reports=[]
  for row in api['artifacts']:
   aid=row['id'];body=z.read(label+f'/http-read/{aid}/RESULT.json');r=json.loads(body);assert H(body)==pins[aid]['report_sha256']and r['actual_reader_source']==reader and r['original_scientific_actor']==science and r['original_run_id']==run
   assert r['original_archive_sha256']==row['digest'][7:]==pins[aid]['original_HTTP_sha256']and r['original_archive_bytes']==row['size_in_bytes']==pins[aid]['original_HTTP_bytes']and row['workflow_run']['head_sha']==science
   assert r['all_original_HTTP_members_crc_sha_read']and r['all_source_snapshots_including_hidden_workflow_present_and_exact']and r['independent_arithmetic_equal_to_actual_producer_witness']and r['all_new_objects_and_actual_interfaces_exact']
   assert not r['downloaded_binaries_executed']and not r['bulk_extraction']and r['compiler_executions']==r['model_executions']==r['excluded_pair_actual_selections']==0
   if label=='component-owner':
    assert r['actual_new_compile_link_calls']==7 and r['original_numerical_or_unchanged_partial_compiles']==0 and r['all_11_unchanged_core_and_partial_objects_literal_to_original_Git'];component,owner=r['component_summary'],r['owner_summary']
    assert component['positive_cases']==4 and component['negative_cases']==15 and owner['manufactured_transition_intervals']==3 and owner['fresh_cold_suffix_intervals']==2 and owner['typed_negative_imports_per_process']==22
    assert owner['all_own_accepted_refusal_direct_retry_and_cold_words_exact']and owner['all_cold_physical_parent_bytes_exact']and owner['signed_terminal_rounding_preserved_without_physical_stock_or_port_or_origin_adjustment']and owner['physical_inventory_excludes_empty_surface_rounding_bookkeeping']
    assert D(component['maximum_cell_J_cm2'])<=D('1e-9')and D(component['maximum_combined_interval_J_m2'])<=D('1e-5')and D(component['maximum_combined_mass_kg_m2'])<=D('1e-12')and D(owner['maximum_full_origin_J_cm2'])<=D('1e-9')and D(owner['maximum_physical_mass_kg_m2'])<=D('1e-12')
    summary=dict(maximum_full_origin_J_cm2=owner['maximum_full_origin_J_cm2'],maximum_mass_kg_m2=owner['maximum_physical_mass_kg_m2'])
   else:
    assert r['actual_new_compile_link_calls']==6 and r['original_numerical_or_unchanged_physics_compiles']==0 and r['all_90_original_application_and_6_qualified_physics_objects_literal_to_original_Git']and r['all_five_new_compile_sources_and_one_link_exact'];s=r['independent_full_energy_summary']
    assert s['actual_build_and_execution_source']==science and s['actual_binary_build_source']==science and s['compiler_sha256']==r['compiler_sha256']and s['native_state_coverage']['all_primary_components']==15
    assert s['all_15_primary_components_preserved']and s['all_cold_state_and_actual_parent_bytes_exact']and s['refusal_snapshot']['full_accepted_pending_primary_and_original_public_thermal_bytes_exact']and s['refusal_snapshot']['bytes']==122084
    assert s['branch_counts']['1']>1 and s['branch_counts']['2']==1 and s['branch_counts']['3']>0 and s['actual_intervals']>0 and s['actual_cold_intervals']>0
    for k in ['maximum_cell_J_cm2','maximum_interval_J_cm2','maximum_full_origin_J_cm2','maximum_bare_full_external_J_cm2']:assert D(s[k])<=D('1e-9')
    assert D(s['maximum_origin_mass_kg_m2'])<=D('1e-12')and not s['original_B1_numerical_defect_established']and not s['universal_private_water_crop_rollback_qualified']and s['manufactured_scope_not_historical_or_field_parameters']
    assert set(s['full_original_native_files'])=={'result.end','macro.bin'}and all(p['bytes']>0 and len(p['sha256'])==64 for p in s['full_original_native_files'].values())
    locations=json.loads(z.read(label+f'/http-read/{aid}/RETAINED_SOURCE_LOCATIONS.json'));assert len(locations)==1 and locations[0]['path']=='src/process/mod_partial_phase_soil51.f90'and locations[0]['data']=='06ca21e6279092c55aa0e3b7690be01d2e8fa919'and not locations[0]['original_HTTP_source_snapshot_member_present']
    summary=dict(actual_intervals=s['actual_intervals'],actual_cold_intervals=s['actual_cold_intervals'],maximum_full_origin_J_cm2=s['maximum_full_origin_J_cm2'],maximum_mass_kg_m2=s['maximum_origin_mass_kg_m2'])
   reports.append(dict(original_HTTP_id=aid,original_HTTP_sha256=r['original_archive_sha256'],compiler_sha256=r['compiler_sha256'],optimization=r['optimization'],fresh_report_sha256=H(body),**summary))
  compilers={'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e','863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6'};assert {(r['compiler_sha256'],r['optimization'])for r in reports}=={(c,o)for c in compilers for o in ['O0','O2']}
  campaign_reports[label]=dict(scientific_actor=science,original_run=run,actual_independent_reader=reader,raw_data=raw,raw_parts=len(parts),raw_Git_entries_exact=True,raw_parts_rehashed_in_this_source_gate=False,unchanged_raw_identity_inherited_from_actual_verified_custody=True,original_native_reports=reports)
 assert sum(r['actual_intervals']for r in campaign_reports['actual-water']['original_native_reports'])==2397 and sum(r['actual_cold_intervals']for r in campaign_reports['actual-water']['original_native_reports'])==352
 return dict(status='ACTUAL_IMMUTABLE_NATIVE4_COMPONENT_OWNER_AND_ACTUAL_ORIGINAL_WATER_TRANSITION_TRUE_FULL_EXTERIOR_15_PRIMARY_COLD_REAL_REFUSAL_WITH_CURRENT_PHYSICAL_SOURCES_EXACT',compact_data=DATA,compact_sha256=SHA,semantic_source_dependencies=len(deps),campaigns=campaign_reports,full_true_exterior_qualified_for_declared_domain=True,actual_original_B1_numerical_defect_established=False,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
