"""New composed registration successor, with no old owner projected to another HEAD."""
import argparse,json,re,runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science68.current_scope import check,tree,blob,git
from tests.nomacro_science68.evidence import actual67,original_local68,predecessor66,inherited66,native67
SEAL='2eb606c7cf6317d0458b9b754eb9734c720efb7c'
META={'integration/nomacro-science68/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
 before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
 for path,entry in current.items():
  if path in META:continue
  if path=='tests/nomacro_science68/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob(SEAL,path))==normalize(blob('HEAD',path))
  else:assert entry==before[path],('Changed sealed actual registration successor',path)
 return dict(actual_seal=SEAL,only_four_own_metadata_paths_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=predecessor66();code67=actual67();kept=inherited66();energy=native67();local=original_local68()
 registry=runpy.run_path(str(ROOT/'tests/fci/verify_fsi35_nomacro_source.py'))['verify_source']()
 r=dict(status='CURRENT_EXACT_FSI35_SOURCE_SUCCESSOR_ORIGINAL_NATIVE_ORACLES_AND_UNCHANGED_BOUNDED_ENERGY_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,formal_predecessor66=past,actual67_source_and_failed_postimage=code67,preserved_native_N2_N4_N34=kept,preserved_native_N1_N2=energy,original_FSI35_local_native=local,current_FSI35_source_registry=registry,physics_changed=False,original67_failure_not_promoted=True,original_native_assertions_unchanged=True,
 local_residues='REUSED_UNCHANGED_BOUNDED_NATIVE_FOUR',full_energy='REUSED_UNCHANGED_SELECTED_WARM_SURFACE_SOIL_RAIN_GAS_COLUMN',internal_rollback='REUSED_UNCHANGED_OWN_NATIVE_AND_REAL_REFUSALS_ONLY',
 whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
