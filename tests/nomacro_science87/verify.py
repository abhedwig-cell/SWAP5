"""Current87 composed owner: bounded combined energy and corrected read-only host proof."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science87.current_scope import check,tree
from tests.nomacro_science87.evidence import canonical86,selected87
SEAL='734017e6b004de1a7518c811d02ba3628450a4f1'
META={'integration/nomacro-science87/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual87 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science87/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current87 source or scientific owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();past=canonical86();energy=selected87();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT87_BOUNDED_ROOT_DYNAMIC_FROZEN_SURFACE_COMPLETE_ENERGY_WITH_ORIGINAL_FAILURES_AND_CORRECTED_HOST_READONLY_PROOF',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical86=past,current_selected87_combined_complete_energy=energy,
 functional_release='PRACTICAL_RELEASE06_RETAINED_LITERAL_PRIOR_PRODUCTION_APP_REFERENCE_AND290_DEFAULT_BUILD_INPUTS_ONE_NEW_ISOLATED_READ_ONLY_OBSERVER',
 local_residues='QUALIFIED_SELECTED_RIGID_FROZEN_MIXED_N2_WITH_ACTIVE_ROOT_AND_DYNAMIC_POINT_LAW_HYDRAULIC_TOP_EVERY_ACTUAL_CELL_AND_SURFACE',
 full_energy='QUALIFIED_SELECTED_PERSISTENT_SOIL_LIQUID_ICE_DRY_GAS_AND_POSITIVE_LIQUID_SKIN_WITH_ATMOSPHERE_RAIN_RUNOFF_EVAPORATION_AND_SIGNED_ROOT_ENTHALPY_EXTERIOR_ONCE_FULL_FIXED_ORIGIN_PLUS_UNCHANGED_PRIOR_ENERGY85_EVIDENCE',
 internal_rollback='QUALIFIED_OWN_ACCEPTED_STATE_REAL_NEWTON_OUTER_HEAT_INCOMING_GAS_REFUSALS_EXACT_RETRY_AND_NATIVE_CHAINED_COLD_WITH_SAME_SOLVE_OBSERVER_NEGATIVES_UNCHANGED86_WORKSPACE_PROOF_REUSED',
 bounded_persistent_root_dynamic_frozen_surface_complete_energy_qualified=True,native_four_corrected_host_readonly_qualified=True,original_four_native_inventory_control_jobs_remain_failure=True,corrected_four_host_readonly_jobs_terminal_success=True,unchanged_past_energy_and_rollback_proofs_reused=True,
 original_default_B1_heat_source_unchanged=True,production_B1_heat_defect_established=False,production_default_heat_repair_selected=False,all_original_energy_and_mass_limits_unchanged=True,only_one_new_isolated_read_only_observer=True,
 actual_soil_heat_J_m2_per_cell_per_interval=[500,-200,300],original_unit_label_error_preserved=True,original_mistyped_500W_soil_power_condition='NOT_SELECTED_NOT_QUALIFIED',
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,native_whole_project_cross_opt_bitwise_qualified=False,absolute_continuum_accuracy_certified=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,SWTILL1_with_SWBOTB9_excluded=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 ca=past['actual_code_admission'];r['prior_failure_and_unresolved_roles']=dict(ca['prior_failure_and_unresolved_roles'])
 r['prior_failure_and_unresolved_roles'].update({k:v for k,v in ca.items() if any(t in k.lower() for t in ['original','unresolved','censor','short76','retained76','later_native74']) and k!='prior_failure_and_unresolved_roles'})
 r['prior_failure_and_unresolved_roles']['earlier86_native_residual_differences']=past['unchanged_selected86_evidence']['original_native_residual_diagnostic_differences']
 r['prior_failure_and_unresolved_roles']['original87_native_control_inventory_failures']=dict(original_jobs_terminal_failure=4,original_model_and_independent_read_steps_success=4,separate_corrected_host_readonly_jobs_success=4,old_failures_promoted=False,new_models_for_correction=0)
 r['prior_failure_and_unresolved_roles']['original87_wrong500W_soil_power_label']='NOT_SELECTED_NOT_QUALIFIED'
 roles=r['prior_failure_and_unresolved_roles'];assert roles['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and roles['unresolved_short_fields']==11 and roles['unresolved_long_fields']==9
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
