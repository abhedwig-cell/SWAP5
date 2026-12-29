"""Current81: actual point-family water/skin energy and bounded recovery owner."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science81.current_scope import check,tree
from tests.nomacro_science81.evidence import canonical80,selected81
SEAL='f9d4c69934d35f576e567c31c71bb3dc915e9f77'
META={'integration/nomacro-science81/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual81 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science81/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current81 source or science owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():
 # No new point-law/cold-skin option is selected in app. The three changed
 # default-closure units are explicitly qualified with retained default proofs;
 # this method selects reuse, it never assigns a new numerical publication PASS.
 check();sealed();return True

def verify(output):
 scope=check();seal=sealed();past=canonical80();energy=selected81();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT81_BOUNDED_FROZEN_POINT_FAMILY_LIQUID_SKIN_COMPLETE_ENERGY_AND_RECOVERY',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical80=past,current_selected81_point_family_liquid_skin_complete_energy=energy,
 functional_release='PRACTICAL_RELEASE06_RETAINED_LITERAL_APP_AND287_DEFAULT_CLOSURE_ENTRIES_THREE_QUALIFIED_DEFAULT_UNITS_WITH_EXACT_SELECTED_PRESERVATION',
 local_residues='QUALIFIED_SELECTED_RIGID_UNSATURATED_FROZEN_AND_MIXED_N2_ACTUAL_REFERENCE_EVERY_CELL',
 full_energy='QUALIFIED_SELECTED_SOIL_LIQUID_ICE_DRY_GAS_AND_POSITIVE_LIQUID_SKIN_WITH_ACTUAL_RAIN_INFILTRATION_POND_VAPOR_RUNOFF_ATMOSPHERE_AND_DECLARED_CONTACTS_ONLY',
 internal_rollback='QUALIFIED_OWN_FULL_ACCEPTED_STATE_REFUSALS_AND_EXACT_RETRY_PLUS_TARGETED_SAME_WORKSPACE_NEWTON_REFUSAL_RECEIPT_CLEARING_AND_PRISTINE_RECONSTRUCTION_ONLY',
 bounded81_point_family_liquid_skin_complete_energy_and_own_rollback_qualified=True,bounded_actual_rain_infiltration_pond_vapor_runoff_cold_energy_coupling_qualified=True,bounded_cold_liquid_skin_point_family_actual_water_energy_qualified=True,bounded_own_one_Newton_outer_heat_active_gas_rollback_qualified=True,same_workspace_refusal_reconstruction_qualified=True,
 original_default_B1_heat_source_unchanged=True,original_B1_heat_defect_established=False,production_default_heat_repair_selected=False,all_original_energy_and_mass_limits_unchanged=True,
 original81_first_warm_ghost_full_models_still_unqualified=True,original81_coupled_fixture_compiler_failures_still_failure=True,original81_first_full_reader_native_layout_refusal_preserved=True,original81_first_internal_retry_optional_macro_field_refusal_preserved=True,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,native_whole_project_cross_opt_bitwise_qualified=False,absolute_continuum_accuracy_certified=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,SWTILL1_with_SWBOTB9_excluded=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 # Preserve the admitted original roles literally as separate historical roles.
 ca=past['actual_code_admission']
 for key in ['short76_ice_temporal_difference_still_unresolved','retained76_long_empirical_endpoint_trend_qualified','original71_failed_Windows_O2_job_still_failure','original71_runtime_failure_cause','three_original_sanitizer_compiler_censors_still_censored','two_first73_process_censors_still_censored','original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word','later_native74_energy_integral_low_words_explicitly_preserved','original75_first_compile_failure_preserved','original75_first_low_word_control_assertion_failure_preserved','original77_first_radiation_unit_failures_still_failure','original77_first_reader_sum_bound_assertion_still_failure','original78_O0_nonfinite_guard_SIGFPE_still_failure','original78_four_native_setup_ref_failures_still_failure','original79_Ubuntu_O2_clock_assertion_job_still_failure','original79_first_read_only_Windows_audit_failures_still_failure','original79_first_diagnostic_parser_refusals_preserved','original80_first_source_status_guard_refusal_preserved','empirical_short_fields_first_order','unresolved_short_fields','empirical_long_fields_first_order','unresolved_long_fields','all_short_or_long_fields_resolved_first_order']:r[key]=ca[key]
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
