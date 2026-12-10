"""Evaluate persisted prospective equations only, preserve any refusal as refusal."""
import importlib.util,json,subprocess,time,traceback
from pathlib import Path
from decimal import Decimal as D
W=Path(__file__).resolve().parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
spec=importlib.util.spec_from_file_location('prospective61',W/'PROSPECTIVE_PROFILE_MATHEMATICS_V1.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
c=json.loads((W/'PROSPECTIVE_PROFILE_THERMAL_CONTRACT_V1.json').read_bytes());rows=[];begin=time.monotonic()
try:
 for case in c['cases']:
  t=time.monotonic();steps=module.ideal_sequence(c,case);rows.append(dict(label=case['label'],cells=case['cells'],wall_seconds=time.monotonic()-t,steps=steps));print(case['label'],'MATHEMATICAL_FEASIBILITY_PASS',flush=True)
 old=json.loads(subprocess.check_output(['git','show','458cf4501f6445ceb92053b3d31d551e324fde6a:integration/nomacro-science60/PROSPECTIVE/PROSPECTIVE_SURFACE_FROZEN_MATHEMATICAL_FEASIBILITY_V1.json'],cwd=R))
 control=next(r for r in rows if r['cells']==2);maximum=D(0)
 for before,after in zip(old['steps'],control['steps']):
  assert before['regime']==after['regime']
  for field in('surface_temperature_used_C','actual_liquid_interface_kg_m2','contact_into_soil_J_m2','true_exterior_energy_increment_J_m2'):
   maximum=max(maximum,abs(D(before[field])-D(after[field])))
  for field in('surface_after_liquid_ice_T','soil_temperature_C','soil_total_water_kg_m2','soil_ice_kg_m2'):
   maximum=max(maximum,*[abs(D(x)-D(y))for x,y in zip(before[field],after[field])])
 assert maximum<D('1e-70'),maximum
 result=dict(status='PROSPECTIVE_ONE_TWO_FOUR_CELL_SIMULTANEOUS_THERMAL_ROOT_FEASIBILITY_ONLY',actual_preceding_code_M=c['actual_preceding_code_M'],working_precision_decimal_digits=100,cases=rows,original60_math_control_reused_data='458cf4501f6445ceb92053b3d31d551e324fde6a',original60_math_control_maximum_absolute_difference=str(maximum),wall_seconds=time.monotonic()-begin,Fortran_producer_executed=False,implemented=False,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (W/'PROSPECTIVE_PROFILE_MATHEMATICAL_FEASIBILITY_V1.json').write_text(json.dumps(result,indent=2));print(result['status'])
except BaseException:
 (W/'PROSPECTIVE_PROFILE_MATHEMATICAL_REFUSAL_V1.json').write_text(json.dumps(dict(role='Original prospective mathematical method/fixture refusal; not a Fortran producer outcome or qualification.',completed_cases=rows,traceback=traceback.format_exc(),wall_seconds=time.monotonic()-begin,Fortran_producer_executed=False,qualified=False),indent=2));raise
