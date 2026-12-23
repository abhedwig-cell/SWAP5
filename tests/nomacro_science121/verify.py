"""Current composed121 owner; old sealed owners are read only as signatures."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science121.current_scope import check,tree,META,expected_custody
from tests.nomacro_science121.evidence import selected
SEAL='3ebef98246ccb57506d73eacf0d4b2da1b58fb6b'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current121 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science121/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('Changed sealed current121 source',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();science=selected(expected_custody());actor=git('rev-parse','HEAD').decode().strip()
 assert science['thermal_prefixes']==72 and science['directed_cold_refusals']==144 and science['actual_original_application_thermal_prefixes']==2782 and science['actual_same_worker_direct_retries']==science['actual_omitted_private_restore_controls']==6 and science['previous120']['source_controls_per_actor']==465
 q=dict(status='CURRENT121_ACTUAL_ORIGINAL_B1_INTERNAL_RETRY_NATIVE_COMPLETE_DECLARED_PREFIX_ENERGY_AND_OPTIONAL_FORWARD_CLOCK_WHOLE_STATE_COLD_WITH_LITERAL_PRIOR_PRESERVATION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,current_selected121=science,actual_retained_canonical120=science['previous120'],functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',bounded_scientific_qualification='SIX_PROFILES_ACTUAL_ORIGINAL_B1_INTERNAL_ROLLBACK_SAME_WORKER_RETRY_FULL_NATIVE_AND_COMPLETE_DECLARED_WARM_PREFIX_ENERGY_PLUS_OPTIONAL_FORWARD_CLOCK_STATE_COLD',new_optional_exact_forward_clock_and_whole_state_qualified=True,actual_original_numeric_B1_private_payload_restored=True,actual_managed_thermal_and_observed_water_and_canopy_refusal_images_unchanged=True,actual_same_worker_direct_retry_and_full_native_equal_original=True,actual_complete_declared_warm_energy_qualified=True,original_E112_actual_heat_owner_preserved=True,joint121_original_application_owner_selected=False,joint_original_application_native_publication_qualified=False,all_legacy_private_heap_qualified=False,new_default_physical_model_selected=False,selected_compiler_flags_or_energy_gates_changed=False,original119_clock_refusal_and_changed_duration_counterfactual_preserved=True,original_O0_negative_harness_cleanup_failure_preserved=True,original_failed118_integrity_and120_compile_refusal_roles_preserved=True,production_default_E26_modified=False,production_default_B1_patch_selected=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,original_frozen_material_full_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',general_release_ready=False,canonical_admitted=False,universal_private_rollback_qualified=False,same_legacy_worker_private_heap_restored=False,all_prior_failure_censor_unequal_signed_zero_and_operator_roles_preserved=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n');print(q['status']);return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
