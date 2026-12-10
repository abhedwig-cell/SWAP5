"""Current composed protocol owner; every older scientific owner stays closed."""
import argparse
import json
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science54.current_scope import check,tree,blob,git
from tests.nomacro_science54.evidence import predecessor,native_science,parallel_admission
from tests.nomacro_science53.evidence import native_science as preserved_Feddes_science
from tests.nomacro_science54.preserved_energy import native_science as preserved_energy52_science

SEAL='0fe1db803b2f8d8c0b5667dd4471cc123ea96144'
META={'integration/nomacro-science54/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}


def sealed():
    before,current=tree(SEAL),tree('HEAD')
    assert set(before)-META==set(current)-META
    for name,row in current.items():
        if name in META:continue
        if name=='tests/nomacro_science54/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,name))==normalize(blob('HEAD',name))
        else:assert row==before[name],('Changed sealed microscopic oxygen capability',name)
    return dict(actual_seal=SEAL,only_four_own_metadata_files_excepted=True)


def publication_dependencies_unchanged():
    check();sealed();return True


def verify(output):
    scope=check();seal=sealed();past=predecessor();parallel=parallel_admission();micro=native_science()
    feddes=preserved_Feddes_science();energy=preserved_energy52_science()
    result=dict(status='CURRENT_BOUNDED_ORIGINAL_MICRO_OXYGEN_NATIVE4_PROTOCOL_AND_ALL_ADMITTED_FEDDES_FULL_ENERGY_PRESERVED',
        actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
        scope=scope,seal=seal,formal_predecessor=past,parallel_ZERO10_admission_preserved=parallel,
        unchanged_energy52_native_science=energy,unchanged_Feddes_native_science=feddes,
        bounded_microscopic_oxygen_native_science=micro,
        actual_original_B1_equations_and_default_mode_preserved=True,
        actual_original_B1_heat_defect_established=False,
        bounded_original_micro_oxygen_protocol_qualified=True,
        public_micro_oxygen_repair_integrated=False,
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
