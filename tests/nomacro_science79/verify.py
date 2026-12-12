"""Current79 owner: immutable original model evidence and bounded temporal qualification."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science79.current_scope import check,tree
from tests.nomacro_science79.evidence import canonical78,selected78,selected79
SEAL='19fad4e164fa10bbf6a237563ddf4f8c8dc66f7d'
META={'integration/nomacro-science79/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual77 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science79/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current77 source or science owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical78();energy=selected78();temporal=selected79();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT79_BOUNDED_TEMPORAL_COLD_BARE_LIQUID_EVAPORATION_COMPLETE_ENERGY_AND_OWN_COLD',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical78=past,unchanged_selected78_cold_bare_liquid_evaporation_energy=energy,current_selected79_temporal_complete_energy=temporal,
 functional_release='PRACTICAL_RELEASE06_PRESERVED_AT_LITERAL_DEFAULT290_AND_ALL_PRIOR_PRODUCTION_SOURCE',
 local_residues='QUALIFIED_SELECTED_RIGID_UNSATURATED_FROZEN_AND_MIXED_N2_ACTUAL_REFERENCE_EVERY_CELL',
 full_energy='QUALIFIED_SELECTED_COMPLETE_SOIL_LIQUID_ICE_DRY_GAS_LATENT_SENSIBLE_AND_EMPTY_SKIN_LIQUID_TO_VAPOR_ATMOSPHERE_CONTROL_VOLUME_WITH_DECLARED_CONTACTS_ONLY',
 internal_rollback='QUALIFIED_OWN_NONZERO_GENERATION_ACTUAL_ONE_NEWTON_OUTER_HEAT_AND_ACTIVE_GAS_REFUSALS_UNCHANGED_FULL_STATE_EXACT_RETRY_STALE_FORGED_AND_TARGETED_PROCESS_COLD_ONLY',
 bounded_cold_bare_atmosphere_actual_water_energy_qualified=True,bounded_own_one_Newton_outer_heat_active_gas_rollback_qualified=True,short76_ice_temporal_difference_still_unresolved=True,retained76_long_empirical_endpoint_trend_qualified=True,current_bare_surface_temporal_convergence_qualified=False,
 original_default_B1_heat_source_unchanged=True,original_B1_heat_defect_established=False,production_default_heat_repair_selected=False,
 original71_failed_Windows_O2_job_still_failure=True,original71_runtime_failure_cause='UNRESOLVED_NOT_REPRODUCED',three_original_sanitizer_compiler_censors_still_censored=True,two_first73_process_censors_still_censored=True,
 original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word=True,later_native74_energy_integral_low_words_explicitly_preserved=True,original75_first_compile_failure_preserved=True,original75_first_low_word_control_assertion_failure_preserved=True,
 original77_first_radiation_unit_failures_still_failure=True,original77_first_reader_sum_bound_assertion_still_failure=True,
 native_whole_project_cross_opt_bitwise_qualified=False,all_original_physical_energy_and_mass_limits_unchanged=True,all_original_primitive_interface_limits_unchanged=True,absolute_continuum_accuracy_certified=False,actual_surface_atmosphere_cold_coupling_qualified=False,actual_dynamic_surface_mass_cold_coupling_qualified=False,bounded_actual_liquid_evaporation_cold_coupling_qualified=True,bounded79_every_new_subinterval_complete_energy_and_own_cold_qualified=True,empirical_short_fields_first_order=25,unresolved_short_fields=11,empirical_long_fields_first_order=27,unresolved_long_fields=9,all_short_or_long_fields_resolved_first_order=False,original79_Ubuntu_O2_clock_assertion_job_still_failure=True,original79_first_read_only_Windows_audit_failures_still_failure=True,original79_first_diagnostic_parser_refusals_preserved=True,original78_O0_nonfinite_guard_SIGFPE_still_failure=True,original78_four_native_setup_ref_failures_still_failure=True,actual_original_frozen_material_transport_qualified=False,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
