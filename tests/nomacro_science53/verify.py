"""Current composed bounded root repair and literal admitted full-energy proof."""
import argparse
import json
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science53.current_scope import check,tree,blob,git
from tests.nomacro_science53.evidence import predecessor,native_science
from tests.nomacro_energy52.evidence import native_science as preserved_energy52_science

SEAL='008ed6b77e2b56c1891f0b4e1150ac9c7afe669a'
META={'integration/nomacro-science53/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}


def sealed():
    before,current=tree(SEAL),tree('HEAD')
    assert set(before)-META==set(current)-META
    for name,row in current.items():
        if name in META:continue
        if name=='tests/nomacro_science53/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,name))==normalize(blob('HEAD',name))
        else:assert row==before[name],('Changed sealed root capability',name)
    return dict(actual_seal=SEAL,only_four_own_metadata_files_excepted=True)


def publication_dependencies_unchanged():
    check();sealed();return True


def verify(output):
    scope=check();seal=sealed();past=predecessor();root=native_science()
    # Pure immutable source/raw utility, not the closed E52 whole-tree owner.
    energy=preserved_energy52_science()
    result=dict(status='CURRENT_BOUNDED_ROOT_REVALIDATION_NATIVE4_AND_ALL_ADMITTED_E52_FULL_ENERGY_PRESERVED',
        actual_head=git('rev-parse','HEAD').decode().strip(),
        actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
        scope=scope,seal=seal,formal_predecessor=past,
        unchanged_energy52_native_science=energy,bounded_root_revalidation_native_science=root,
        actual_original_B1_equations_and_default_mode_preserved=True,
        actual_original_B1_heat_defect_established=False,
        bounded_Feddes_root_revalidation_qualified=True,
        optional_component_only_not_public_default_repair=True,
        whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,
        historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
        old_closed_owners_executed=False,old_owner_HEAD_projected=False,
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['status']);return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    verify(p.parse_args().output)
