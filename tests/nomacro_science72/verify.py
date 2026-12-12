"""Actual composed72 source and bounded warm-energy admission owner."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science72.current_scope import check,tree
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science72.evidence import selected72,retained_predecessors
SEAL='91700b8897da6217a8b818def78ebc075d637206'
META={'integration/nomacro-science72/'+name for name in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Actual source/science candidate must be frozen before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science72/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('Changed sealed actual72 source or scientific owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=retained_predecessors();energy=selected72()
 actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT72_BOUNDED_WARM_SURFACE_SOIL_GAS_ROBIN_ENERGY_AND_OWN_ROLLBACK_WITH_ORIGINAL_FAILURES_RETAINED',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_predecessors=past,current_selected_Robin_energy=energy,
 local_residues='QUALIFIED_SELECTED_WARM_LOCAL_AND_NATIVE_N1_N2_N4_N34_SCOPES_AT_ACTUAL_RETAINED_IDENTITIES',full_energy='QUALIFIED_SELECTED_WARM_SOIL_GAS_SURFACE_SIGNED_BOTTOM_DISTRIBUTED_PORT_AND_ROBIN_EXTERIOR_ONLY',internal_rollback='QUALIFIED_OWN_NATIVE_INVALID_LATE_REFUSAL_DIRECT_RETRY_STALE_AND_PROCESS_COLD_ONLY',
 bounded_selected_warm_energy_qualified=True,bounded_selected_own_rollback_qualified=True,default_complete_application_source_unchanged=True,original_production_B1_heat_unchanged=True,original_B1_heat_defect_established=False,
 original71_failed_Windows_O2_job_still_failure=True,original71_runtime_failure_cause='UNRESOLVED_NOT_REPRODUCED',three_original_sanitizer_compiler_censors_still_censored=True,
 native72_Ubuntu_O2_pressure_head_one_ulp_difference_preserved=True,native72_whole_frame_cross_optimization_bitwise_qualified=False,all_original_physical_energy_and_mass_limits_unchanged=True,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,root_biology_or_crop_private_state_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_model_periods_repeated=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
