"""Actual composed73 source and bounded material-energy admission owner."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science73.current_scope import check,tree
from tests.nomacro_science73.evidence import canonical72,selected73
SEAL='eb3ebedea7f17f80bf2e1cd5b388fad6c4d11aba'
META={'integration/nomacro-science73/'+name for name in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Actual source/science candidate must be frozen before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science73/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current73 source or scientific owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical72();energy=selected73()
 actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT73_BOUNDED_ACTUAL_REFERENCE_MATERIAL_ENERGY_AND_OWN_ROLLBACK_WITH_ORIGINAL_ROLES_RETAINED',
  actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,
  actual_retained_canonical72=past,current_selected_material_energy=energy,
  local_residues='QUALIFIED_SELECTED_WARM_ORIGINAL34_ACTUAL_REFERENCE_MATERIAL_SCOPES',
  full_energy='QUALIFIED_SELECTED_WARM_SOURCE_BOUND_DEVRIES_SOIL_GAS_SURFACE_AND_BOTTOM_RESERVOIR_EXTERIOR_ONLY',
  internal_rollback='QUALIFIED_OWN_MATERIAL_DOMAIN_NATIVE_INVALID_LATE_REFUSAL_DIRECT_RETRY_STALE_AND_PROCESS_COLD_ONLY',
  functional_release='PRACTICAL_RELEASE06_PRESERVED_AT_UNCHANGED_DEFAULT_APPLICATION_SOURCE',
  bounded_selected_material_energy_qualified=True,bounded_selected_own_rollback_qualified=True,
  original_production_B1_heat_source_unchanged=True,original_B1_heat_defect_established=False,
  original71_failed_Windows_O2_job_still_failure=True,original71_runtime_failure_cause='UNRESOLVED_NOT_REPRODUCED',
  three_original_sanitizer_compiler_censors_still_censored=True,two_first73_process_censors_still_censored=True,
  original_Ubuntu72_pressure_one_ULP_is_same_actual_native_water_word=True,native73_whole_cross_opt_bitwise_qualified=False,
  all_original_physical_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False,
  historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,
  root_biology_or_crop_private_state_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,canonical_admitted=False,
  old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,
  compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
