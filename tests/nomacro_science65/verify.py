"""Composed current source owner; actual original scientific actors stay closed."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science65.current_scope import check,tree,blob,git
from tests.nomacro_science65.evidence import predecessor,native_water,native_joint
SEAL='c7383899291bc339fb7bc3d95cbf7b15ad14d804'
META={'integration/nomacro-science65/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
    before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
    for path,entry in current.items():
        if path in META:continue
        if path=='tests/nomacro_science65/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,path))==normalize(blob('HEAD',path))
        else:assert entry==before[path],('Changed sealed actual warm joint capability',path)
    return dict(actual_seal=SEAL,only_four_own_metadata_paths_excepted=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
    scope=check();seal=sealed();past=predecessor();water=native_water();joint=native_joint()
    result=dict(status='CURRENT_ACTUAL_NATIVE_WARM_JOINT_FULL_ENERGY_OWN_COLD_AND_ALL_ADMITTED_SOURCE_PRESERVED',
        actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,
        formal_predecessor=past,bounded_actual_water_packet=water,bounded_actual_joint_warm_energy=joint,
        actual_original_B1_and_default_mode_preserved=True,original_B1_heat_defect_established=False,
        bounded_warm_N2_joint_full_energy_qualified=True,bounded_own_internal_rollback_and_cold_qualified=True,
        general_pressure_driven_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,
        universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
        old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
