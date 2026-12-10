"""Current composed protocol owner; every older scientific owner stays closed."""
import argparse
import json
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).resolve().parent))
from tests.nomacro_science55.current_scope import check,tree,blob,git
from tests.nomacro_science55.predecessor import predecessor
from tests.nomacro_science55.parallel_phase import verify as phase11
from tests.nomacro_science54.evidence import native_science,parallel_admission
from tests.nomacro_science55.evidence import local_science,energy_source_contract
from tests.nomacro_science53.evidence import native_science as preserved_Feddes_science
from tests.nomacro_science55.preserved_energy import native_science as preserved_energy52_science

SEAL='c2be2d26497f119b88ef73ddee20b4dc64d3d1a8'
META={'integration/nomacro-science55/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}


def sealed():
    before,current=tree(SEAL),tree('HEAD')
    assert set(before)-META==set(current)-META
    for name,row in current.items():
        if name in META:continue
        if name=='tests/nomacro_science55/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,name))==normalize(blob('HEAD',name))
        else:assert row==before[name],('Changed sealed microscopic oxygen capability',name)
    return dict(actual_seal=SEAL,only_four_own_metadata_files_excepted=True)


def publication_dependencies_unchanged():
    check();sealed();return True


def verify(output):
    scope=check();seal=sealed();phase=phase11(output.parent/(output.stem+'-original-phase11-read'));past=predecessor();parallel=parallel_admission();micro=native_science();local=local_science();contract=energy_source_contract()
    feddes=preserved_Feddes_science();energy=preserved_energy52_science()
    result=dict(status='CURRENT_LOCAL_ORIGINAL_RETRY_AND_CONSTITUTIVE_FINDING_WITH_PRIOR_NATIVE4_ENERGY_AND_ROLLBACK_PRESERVED',
        actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
        scope=scope,seal=seal,formal_predecessor=past,parallel_ZERO10_admission_preserved=parallel,parallel_PHASE11_source_and_original_science_preserved=phase,
        unchanged_energy52_native_science=energy,unchanged_Feddes_native_science=feddes,
        bounded_microscopic_oxygen_native_science=micro,
        bounded_local_original_retry_science=local,explicit_energy_source_contract=contract,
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
