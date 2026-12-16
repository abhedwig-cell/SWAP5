"""Composed current finite-canopy callback/private/energy owner; pure readers."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science107.current_scope import check,tree,META,expected_custody
from tests.nomacro_science107.evidence import previous106,selected
SEAL='aa7e72aa150be1fa9cfe12b677e548170b79acf0'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current107 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science107/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current107 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous106(pins['unchanged_science106_metadata_admission']);science=selected(pins);actor=git('rev-parse','HEAD').decode().strip();assert science.pop('current_binding_rechecked_at')==actor;science['current_binding_rechecked']=True
 assert science['total_actual_energy_prefixes']==72 and science['total_actual_control_refusals']==252 and science['native_original_members_read']==3274 and science['bounded_selected_callback_private_B1_rollback_qualified'] and not science['public_E24_runtime_build_or_period_qualified']
 assert past['source_controls_per_actor']==94 and past['metadata_controls_per_actor']==10 and past['original106_prefix_books']==6140 and past['original106_active_controls']==68 and past['original106_zero_rain_NOT_APPLICABLE']==4
 r=dict(status='CURRENT107_FINITE_CANOPY_CALLBACK_PRIVATE_B1_RESTORE_LITERAL_PRESERVATION_AND_COMPLETE_DECLARED_PREFIX_ENERGY',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical106=past,current_selected107=science,functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',local_residues='UNCHANGED105_106_PLUS_CURRENT_SIX_CONTEXT_REAL_FINITE_CANOPY_CALLBACK_COMPLETE_DECLARED_PREFIX_ENERGY_AND_PRIVATE_STATE',full_energy='CURRENT_DECLARED_WARM_SOIL_LIQUID_GAS_SOLID_SENSIBLE_MASSLESS_SKIN_LEAF_AND_FINITE_CANOPY_LIQUID_HEAT_ACTUAL_EXTERNAL_PORTS_INTERNAL_ROOT_CANCELLATION_BOUNDED_CALLBACK',internal_rollback='SELECTED_GENERATED_FINITE_CANOPY_NUMERIC_B1_CALLBACK_PRIVATE_TRANSACTION_QUALIFIED_NO_EXTERNAL_REFUSAL_TO_RETRY_RESTORE',canonical_admitted=False,bounded_finite_canopy_callback_private_rollback_qualified=True,bounded_finite_canopy_callback_complete_declared_energy_qualified=True,public_E24_runtime_build_or_period_qualified=False,public_E24_runtime_restart_composition_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,cold_process_private_memory_equality=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_unequal_and_operator_roles_preserved=True,original107_checkout_and_CRLF_reader_failures_preserved=True,zero_rain_NOT_APPLICABLE_not_scientific_PASS=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
