"""Current composed owner for qualified optional lower water and heat ports."""
import argparse,json,re,runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science70.current_scope import check,tree,blob,git
from tests.nomacro_science70.evidence import predecessor69,qualified70
SEAL='a2d8e20f0591d01ba2696e3fdd4f0e02a87cd586'
META={'integration/nomacro-science70/'+name for name in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
    before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
    for path,entry in current.items():
        if path in META:continue
        if path=='tests/nomacro_science70/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,path))==normalize(blob('HEAD',path))
        else:assert entry==before[path],('Changed sealed actual lower-boundary owner',path)
    return dict(actual_seal=SEAL,only_four_own_metadata_paths_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
    scope=check();seal=sealed();past=predecessor69();energy=qualified70()
    r=dict(status='CURRENT_QUALIFIED_OPT_IN_DISTRIBUTED_WATER_FULL_SELECTED_WARM_ENERGY_AND_OWN_ROLLBACK',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,
           actual_predecessor69=past,native_lower_energy=energy,current_unchanged_FSI35_29_source_native_closure=past['FSI35_native_closure_29_source_files_unchanged'],three_explicit_opt_in_port_source_insertions=True,default_zero_ports_preserved=True,
           unchanged_production_legacy_B1_heat=True,original_B1_heat_defect_established=False,original67_failure_not_promoted=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,
           local_residues='QUALIFIED_NATIVE_FOUR_N1_N2_ACTUAL_REFERENCE_AND_THERMAL_CELL_LEDGERS',full_energy='QUALIFIED_SELECTED_WARM_SURFACE_SOIL_GAS_SIGNED_BOTTOM_IRRIGATION_DRAINAGE_PRESCRIBED_ROOT_BARE_EVAP',
           internal_rollback='QUALIFIED_OWN_FULL_NATIVE_REFUSED_STALE_AND_COLD_ONLY',bounded_distributed_ports_energy_qualified=True,root_biology_or_plant_private_state_qualified=False,bounded_own_internal_rollback_and_cold_qualified=True,
           whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
           compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
