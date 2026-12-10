"""Use actual native60 observer law for exact N=2 preservation, reuse all prior roots."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
W=Path(__file__).resolve().parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
refused=json.loads((W/'PROSPECTIVE_PROFILE_MATHEMATICAL_REFUSAL_V1.json').read_bytes());rows=refused['completed_cases'];assert[c['cells']for c in rows]==[1,2,4]
source='c9f5bf4e511df6c7e78e797643d73d88f3345b51';path='tests/nomacro_science60/physics.py';body=git('show',source+':'+path)
assert b"t+mp.mpf('273.15')"in body
old_prospective=git('show','458cf4501f6445ceb92053b3d31d551e324fde6a:integration/nomacro-science60/PROSPECTIVE/PROSPECTIVE_SURFACE_FROZEN_FEASIBILITY.py');assert b't+d(273.15)'in old_prospective
data='2dc072c67508b6012dbe2b9c5dff425786669e33';raw=git('show',data+':integration/nomacro-science60/RAW/SCIENCE60_NATIVE_ORIGINAL_HTTP_V1.zip');assert hashlib.sha256(raw).hexdigest()=='17efe316e71820100e2911fb24b7d69d5539ec807a5e0666ee09b0ee2fd85c8d';z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;api=json.loads(z.read('ORIGINAL_ARTIFACTS_API.json'))[0];native=zipfile.ZipFile(io.BytesIO(z.read('original-http/'+str(api['id'])+'.zip')));binding=json.loads(native.read('component/BINDING.json'))
contract=json.loads(git('show','d83e1721f8cd3c3cfbfabd25a49b647370066450:integration/nomacro-science60/CONTRACT.json'));scope={};exec(compile(body,path,'exec'),scope);control=scope['ideal_sequence'](contract,binding['properties'])
new=next(r for r in rows if r['cells']==2);maximum=D(0)
for before,after in zip(control,new['steps']):
 assert before['regime']==after['regime']
 for field in('surface_temperature_used_C','actual_liquid_interface_kg_m2','contact_into_soil_J_m2','true_exterior_energy_increment_J_m2'):
  maximum=max(maximum,abs(D(before[field])-D(after[field])))
 for field in('surface_after_liquid_ice_T','soil_temperature_C','soil_total_water_kg_m2','soil_ice_kg_m2'):
  maximum=max(maximum,*[abs(D(x)-D(y))for x,y in zip(before[field],after[field])])
assert maximum<D('1e-70'),maximum
record=dict(role='Original prospective control-reference mismatch retained; all three general-profile roots reused unchanged. No producer, forcing, physical budget, root result or material changed.',original_refusal_method='EVALUATE_PROSPECTIVE61.py',original_refusal_record='PROSPECTIVE_PROFILE_MATHEMATICAL_REFUSAL_V1.json',cause='Historical prospective60 observer used binary64 273.15 in Kelvin conversion; actual E39 and independently qualified native60 observer use exact real128/decimal273.15. An exact1e-70 comparison between those two distinct mathematical laws was inappropriate. This is not a Fortran defect or failed native producer.',correct_actual_control_source=source,correct_actual_control_path=path,correct_actual_control_sha256=hashlib.sha256(body).hexdigest(),unchanged_exact_mathematical_comparison_limit='1e-70',maximum_absolute_difference=str(maximum),original_math_cases_rerun=0,new_pure_control_root_intervals=5,Fortran_producer_executed=False,whole_SWAP_energy_qualified=False)
(W/'PROSPECTIVE_CONTROL_REFERENCE_RECONCILIATION_V1.json').write_text(json.dumps(record,indent=2));(W/'ACTUAL60_PURE_CONTROL_ROOTS_V1.json').write_text(json.dumps(control,indent=2))
result=dict(status='PROSPECTIVE_ONE_TWO_FOUR_CELL_SIMULTANEOUS_THERMAL_ROOT_FEASIBILITY_ONLY',actual_preceding_code_M='44eeb87b9c3080344f82eece74d479e4a71d09a4',working_precision_decimal_digits=100,cases=rows,actual_qualified60_observer_math_control_source=source,actual_qualified60_observer_math_control_maximum_absolute_difference=str(maximum),original_reference_refusal_retained=True,Fortran_producer_executed=False,implemented=False,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
(W/'PROSPECTIVE_PROFILE_MATHEMATICAL_FEASIBILITY_V1.json').write_text(json.dumps(result,indent=2));print(result['status']);print('ACTUAL60_PURE_CONTROL_MAXIMUM_DIFFERENCE',maximum)
