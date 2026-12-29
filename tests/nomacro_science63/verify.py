"""New composed current source owner; original historical science remains separate."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science63.current_scope import check,tree,blob,git
from tests.nomacro_science63.evidence import native_science,predecessor
SEAL='a4d5995646e94f3d98a544b2e05f52b0ade39568'
META={'integration/nomacro-science63/'+n for n in('STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def sealed():
 before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
 for name,row in current.items():
  if name in META:continue
  if name=='tests/nomacro_science63/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob(SEAL,name))==normalize(blob('HEAD',name))
  else:assert row==before[name],('Changed sealed coupled thermal capability',name)
 return dict(actual_seal=SEAL,only_four_own_metadata_files_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=predecessor();native=native_science()
 r=dict(status='CURRENT_NATIVE4_COMPLETE_SURFACE_ATMOSPHERE_WATER_ICE_GAS_AND_ATOMIC_OWN_STATE_WITH_ADMITTED_SCIENCE62_AND_ALL_OLD_SOURCE_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,formal_predecessor=past,bounded_native_complete_surface_atmosphere_water_ice_gas_science=native,actual_original_B1_equations_and_default_mode_preserved=True,actual_original_B1_heat_defect_established=False,bounded_complete_surface_atmosphere_water_ice_gas_energy_and_atomic_own_state_qualified=True,general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2));print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
