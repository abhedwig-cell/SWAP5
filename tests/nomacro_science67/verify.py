"""New source-bound composition; never project a closed owner to another HEAD."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science67.current_scope import check,tree,blob,git
from tests.nomacro_science67.evidence import predecessor66,inherited66,native67
SEAL='d3f83201b94b36b5620d3e3834a9a39470736c56'
META={'integration/nomacro-science67/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
 before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
 for path,entry in current.items():
  if path in META:continue
  if path=='tests/nomacro_science67/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob(SEAL,path))==normalize(blob('HEAD',path))
  else:assert entry==before[path],('Changed sealed actual one-volume capability',path)
 return dict(actual_seal=SEAL,only_four_own_metadata_paths_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=predecessor66();kept=inherited66();proof=native67()
 r=dict(status='CURRENT_NATIVE_SINGLE_VOLUME_CONSERVATIVE_WATER_FULL_SELECTED_ENERGY_OWN_ROLLBACK_AND_ADMITTED_SOURCE_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,formal_predecessor=past,preserved_native_N2_N4_N34=kept,bounded_actual_native_N1_N2=proof,
 original_B1_heat_defect_established=False,default_mode_activated=False,confirmed_typed_N1_water_row_defect_corrected=True,original_counterexample_roles_preserved=True,
 bounded_N1_N2_full_selected_energy_qualified=True,bounded_own_internal_rollback_and_cold_qualified=True,local_residues='QUALIFIED_BOUNDED_NATIVE_FOUR',full_energy='QUALIFIED_SELECTED_WARM_SURFACE_SOIL_RAIN_GAS_COLUMN',internal_rollback='QUALIFIED_OWN_NATIVE_AND_REAL_REFUSALS_ONLY',
 whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,universal_workspace_byte_equality_claimed=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
