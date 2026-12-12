"""Current76 composed owner: bounded temporal energy qualification only."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science76.current_scope import check,tree
from tests.nomacro_science76.evidence import canonical75,selected76
SEAL='78c0602099f61cb6b8c8874de622f31726b5de9d'
META={'integration/nomacro-science76/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual76 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science76/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current76 source or science owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical75();energy=selected76();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT76_BOUNDED_FROZEN_TEMPORAL_ENERGY_LONG_RESOLVED_SHORT_ICE_UNRESOLVED',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical75=past,current_selected_temporal_energy=energy,
 functional_release='PRACTICAL_RELEASE06_PRESERVED_AT_LITERAL_DEFAULT290_AND_ALL_PRIOR_PRODUCTION_SOURCE',
 local_residues='QUALIFIED_SELECTED_RIGID_UNSATURATED_N2_REFERENCE_SHORT_LONG_EVERY_CELL',
 full_energy='QUALIFIED_SELECTED_COMPLETE_SOIL_LIQUID_ICE_DRY_GAS_LATENT_SENSIBLE_AND_DECLARED_THERMAL_CONTACT_VENT_CONTROL_VOLUME_ONLY',
 internal_rollback='QUALIFIED_OWN_ACTIVE_INCOMING_GAS_DONOR_REFUSAL_UNCHANGED_STATE_EXACT_RETRY_AND_TARGETED_COLD; UNCHANGED75_INNER_WATER_HEAT_REFUSAL_EVIDENCE_REUSED',
 bounded_temporal_profile_energy_qualified=True,bounded_long_empirical_endpoint_first_order_trend_qualified=True,short_ice_temporal_difference_still_unresolved=True,bounded_active_gas_donor_rollback_qualified=True,
 original_default_B1_heat_source_unchanged=True,original_B1_heat_defect_established=False,production_default_heat_repair_selected=False,
 original71_failed_Windows_O2_job_still_failure=True,original71_runtime_failure_cause='UNRESOLVED_NOT_REPRODUCED',three_original_sanitizer_compiler_censors_still_censored=True,two_first73_process_censors_still_censored=True,
 original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word=True,later_native74_energy_integral_low_words_explicitly_preserved=True,original75_first_compile_failure_preserved=True,original75_first_low_word_control_assertion_failure_preserved=True,
 native_whole_project_cross_opt_bitwise_qualified=False,all_original_physical_energy_and_mass_limits_unchanged=True,absolute_continuum_accuracy_certified=False,actual_surface_atmosphere_cold_coupling_qualified=False,actual_original_frozen_material_transport_qualified=False,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
