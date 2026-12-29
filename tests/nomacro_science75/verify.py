"""Current75 composed source/science owner; bounded qualification only."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science75.current_scope import check,tree
from tests.nomacro_science75.evidence import canonical74,selected75
SEAL='d2310382399e61607d9c9a75c239a99aade17960'
META={'integration/nomacro-science75/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual75 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science75/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current75 source or science owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();past=canonical74();energy=selected75();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT75_BOUNDED_FROZEN_REFERENCE_COMPLETE_PG62_ENERGY_AND_INNER_ROLLBACK',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,
  actual_retained_canonical74=past,current_selected_frozen_profile_energy=energy,
  functional_release='PRACTICAL_RELEASE06_PRESERVED_AT_LITERAL_DEFAULT290_AND_ACTUAL_WARM_ORIGINAL34_OBSERVER',
  local_residues='QUALIFIED_SELECTED_RIGID_UNSATURATED_N1_N2_ACTUAL_REFERENCE_AND_FROZEN_PHASE_EVERY_CELL',
  full_energy='QUALIFIED_SELECTED_COMPLETE_SOIL_LIQUID_ICE_DRY_GAS_LATENT_SENSIBLE_AND_DECLARED_THERMAL_CONTACT_VENT_CONTROL_VOLUME_ONLY',
  internal_rollback='QUALIFIED_OWN_FROZEN75_NONZERO_GENERATION_ACTUAL_ONE_NEWTON_AND_HEAT_ITERATION_REFUSALS_LATE_DONOR_DIRECT_RETRY_STALE_FORGED_AND_EACH_PROCESS_COLD_ONLY',
  bounded_frozen_profile_energy_qualified=True,bounded_own_inner_water_and_heat_rollback_qualified=True,affected_warm_original34_O0_O2_preserved=True,
  original_default_B1_heat_source_unchanged=True,original_B1_heat_defect_established=False,production_default_heat_repair_selected=False,
  original71_failed_Windows_O2_job_still_failure=True,original71_runtime_failure_cause='UNRESOLVED_NOT_REPRODUCED',three_original_sanitizer_compiler_censors_still_censored=True,two_first73_process_censors_still_censored=True,
  original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word=True,later_native74_energy_integral_low_words_explicitly_preserved=True,
  native_whole_project_cross_opt_bitwise_qualified=False,all_original_physical_energy_and_mass_limits_unchanged=True,
  temporal_convergence_qualified=False,actual_surface_atmosphere_cold_coupling_qualified=False,actual_original_frozen_material_transport_qualified=False,
  whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,canonical_admitted=False,
  old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
