"""Evaluate prospective equations before any new numerical producer exists."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science62.physics import ideal_sequence
H=lambda b:hashlib.sha256(b).hexdigest()
def main(fixture,output):
 c=json.loads(fixture.read_bytes());assert [x['cells']for x in c['cases']]==[1,2,34]and not c['producer_implemented']and not c['qualified'];rows=[ideal_sequence(case)for case in c['cases']]
 assert max(float(r['maximum_first_step_energy_error_if_dry_gas_inventory_and_ports_both_omitted_J_m2'])for r in rows[:2])>1e-5
 result=dict(status='PROSPECTIVE100_DIGIT_WATER_ICE_GAS_PROFILE_ROOTS_AND_BOTH_SPECIES_BALANCES_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),fixture_sha256=H(fixture.read_bytes()),method_sha256={n:H((ROOT/'tests/nomacro_science62'/n).read_bytes())for n in ['physics.py','fixture.py','solve_prospective.py']},cases=rows,producer_implemented=False,qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,old_closed_owner_executed=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k!='cases'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--fixture',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.fixture,a.output)
