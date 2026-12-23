"""Current composed owner for qualified optional lower water and heat ports."""
import argparse,json,re,runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science69.current_scope import check,tree,blob,git
from tests.nomacro_science69.evidence import predecessor68,qualified69
SEAL='2b0600475360da28962a75f8b929893d4e03bc02'
META={'integration/nomacro-science69/'+name for name in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
    before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
    for path,entry in current.items():
        if path in META:continue
        if path=='tests/nomacro_science69/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,path))==normalize(blob('HEAD',path))
        else:assert entry==before[path],('Changed sealed actual lower-boundary owner',path)
    return dict(actual_seal=SEAL,only_four_own_metadata_paths_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
    scope=check();seal=sealed();past=predecessor68();energy=qualified69()
    registry=runpy.run_path(str(ROOT/'tests/fci/verify_fsi35_nomacro_source.py'))['verify_source']()
    r=dict(status='CURRENT_QUALIFIED_OPT_IN_LOWER_WATER_HEAT_FULL_SELECTED_WARM_ENERGY_AND_OWN_ROLLBACK',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,
           actual_predecessor68=past,native_lower_energy=energy,current_unchanged_FSI35_source_registry=registry,one_explicit_opt_in_joint_boundary=True,default_zero_boundary_preserved=True,
           unchanged_production_legacy_B1_heat=True,original_B1_heat_defect_established=False,original67_failure_not_promoted=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,
           local_residues='QUALIFIED_NATIVE_FOUR_N1_N2_ACTUAL_REFERENCE_AND_THERMAL_CELL_LEDGERS',full_energy='QUALIFIED_SELECTED_WARM_SURFACE_SOIL_RAIN_DRY_GAS_AND_SIGNED_BOTTOM_WATER_HEAT',
           internal_rollback='QUALIFIED_OWN_FULL_NATIVE_REFUSED_STALE_AND_COLD_ONLY',bounded_signed_lower_boundary_energy_qualified=True,bounded_own_internal_rollback_and_cold_qualified=True,
           whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
           compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
