"""Join four actual original HTTP reads; no inferred host, source or coupled claim."""
import argparse,hashlib,json,pathlib,sys
from decimal import Decimal as D
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
SCI='6dd2bd710172d4166fdbb22cdc13d31d02a06ccb';READER='48656634fc2d625158e021d9102f88470b3418ea';RUN=48475371107
H=lambda b:hashlib.sha256(b).hexdigest()

def close(directory,output):
 scope=check();api=json.loads((directory/'API.json').read_bytes());assert api['run']['id']==RUN and api['run']['head_sha']==SCI and api['run']['status']=='completed'and api['run']['conclusion']=='success'
 assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs']);contexts=[]
 for a in api['artifacts']:
  aid=a['id'];archive=(directory/(str(aid)+'.zip')).read_bytes();assert len(archive)==a['size_in_bytes']and'sha256:'+H(archive)==a['digest'];body=(directory/f'read-{aid}-v3/RESULT.json').read_bytes();r=json.loads(body)
  assert r['original_scientific_actor']==SCI and r['original_run_id']==RUN and r['actual_reader_source']==READER and r['original_archive_sha256']==H(archive)
  for k in ['all_original_HTTP_members_crc_sha_read','all_source_snapshots_including_hidden_workflow_present_and_exact','all_11_unchanged_core_and_partial_objects_literal_to_original_Git','all_new_objects_and_actual_interfaces_exact','all_five_new_compile_sources_and_two_links_exact','independent_arithmetic_equal_to_actual_producer_witness']:assert r[k],k
  assert r['actual_new_compile_link_calls']==7 and r['original_numerical_or_unchanged_partial_compiles']==r['original_periods_reexecuted']==r['excluded_pair_actual_selections']==0 and not r['downloaded_binaries_executed']and not r['bulk_extraction']
  c,o=r['component_summary'],r['owner_summary'];assert c['positive_cases']==4 and c['negative_cases']==15 and o['manufactured_transition_intervals']==3 and o['fresh_cold_suffix_intervals']==2 and o['typed_negative_imports_per_process']==22
  assert o['all_own_accepted_refusal_direct_retry_and_cold_words_exact']and o['all_cold_physical_parent_bytes_exact']and o['signed_terminal_rounding_preserved_without_physical_stock_or_port_or_origin_adjustment']and o['physical_inventory_excludes_empty_surface_rounding_bookkeeping']
  assert D(c['maximum_cell_J_cm2'])<=D('1e-9')and D(c['maximum_combined_interval_J_m2'])<=D('1e-5')and D(c['maximum_combined_mass_kg_m2'])<=D('1e-12')
  assert D(o['maximum_cell_J_cm2'])<=D('1e-9')and D(o['maximum_full_origin_J_cm2'])<=D('1e-9')and D(o['maximum_physical_mass_kg_m2'])<=D('1e-12')
  contexts.append(dict(artifact_id=aid,artifact_name=a['name'],bytes=len(archive),sha256=H(archive),compiler_sha256=r['compiler_sha256'],optimization=r['optimization'],actual_reader_source=READER,fresh_report_sha256=H(body),actual_phase_parents=o['actual_phase_parents'],actual_soil_parents=o['actual_soil_parents'],maximum_full_origin_J_cm2=o['maximum_full_origin_J_cm2'],maximum_physical_mass_kg_m2=o['maximum_physical_mass_kg_m2'],all_original_HTTP_and_fresh_arithmetic_pass=True))
 assert len({(r['compiler_sha256'],r['optimization'])for r in contexts})==4
 result=dict(status='FOUR_GENUINE_NATIVE_CONTEXTS_ORIGINAL_HTTP_AND_FRESH_COMPONENT_SHARED_ORIGIN_OWNER_ENERGY_COLD_REFUSAL_AND_ROUNDING_QUALIFIED_BOUNDED',actual_closure_source=scope['actual_source'],scientific_actor=SCI,run_id=RUN,actual_independent_reader=READER,contexts=contexts,native_four_contexts_qualified=True,qualification_scope='Manufactured terminal explicit component and fixed-origin partial-terminal-bare typed owner only',maximum_full_origin_J_cm2=str(max(D(c['maximum_full_origin_J_cm2'])for c in contexts)),maximum_physical_mass_kg_m2=str(max(D(c['maximum_physical_mass_kg_m2'])for c in contexts)),new_compile_link_calls_each_context=7,original_numerical_or_unchanged_partial_compiles=0,original_periods_reexecuted=0,original_B1_and_default_literal=True,actual_original_B1_numerical_defect_established=False,actual_original_water_coupling_qualified=False,universal_private_water_crop_rollback_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
 output.write_bytes((json.dumps(result,indent=2)+'\n').encode());print({k:v for k,v in result.items()if k!='contexts'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();close(a.directory,a.output)
