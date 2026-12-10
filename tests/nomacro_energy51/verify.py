"""Current composed partial liquid-drain positive-ice full-energy admission; immutable genuine actors, zero replay."""
import argparse,json,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.current_scope import check,tree,blob,git
from tests.nomacro_energy51.evidence import formal_predecessor,native_science
from tests.nomacro_energy50.evidence import native_science as unchanged_persistent_ice_science
from tests.nomacro_energy49.evidence import native_science as unchanged_internal_receiver_science
from tests.nomacro_energy48.evidence import native_science as unchanged_phase_bare_science
from tests.nomacro_energy47.evidence import verify as unchanged_warm_bare_science
SEAL='82fa5837ea6a2f2cffeac72cb6c26fc3f586d7c3'
META={'integration/nomacro-energy51/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
 old,current=tree(SEAL),tree('HEAD');assert set(old)-META==set(current)-META
 for name,row in current.items():
  if name in META:continue
  if name=='tests/nomacro_energy51/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert norm(blob(SEAL,name))==norm(blob('HEAD',name))
  else:assert row==old[name],('Changed sealed capability',name)
 return dict(actual_seal=SEAL,only_own_four_metadata_files_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=formal_predecessor();native=native_science();persistent=unchanged_persistent_ice_science();receiver=unchanged_internal_receiver_science();phase=unchanged_phase_bare_science();warm=unchanged_warm_bare_science();warm.pop('original_native_reports')
 result=dict(status='CURRENT_E51_PARTIAL_LIQUID_DRAIN_POSITIVE_ICE_ACTUAL_WATER_FULL_ENERGY_FIXED_ORIGINS_NATIVE4_COLD_REAL_REFUSAL_AND_ALL_ADMITTED_E50_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,formal_predecessor=past,unchanged_actual_water_warm_bare_science=warm,unchanged_terminal_exterior_phase_bare_science=phase,unchanged_internal_liquid_soil_native_science=receiver,unchanged_persistent_ice_native_science=persistent,partial_drain_positive_ice_native_science=native,actual_original_B1_equations_and_default_mode_preserved=True,actual_original_B1_numerical_defect_established=False,bounded_actual_original_water_partial_drain_positive_ice_native4_qualified=True,full_combined_soil_phase_energy_for_declared_domain_qualified=True,general_whole_SWAP_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();verify(a.output)
