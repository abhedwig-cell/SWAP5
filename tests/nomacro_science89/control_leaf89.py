"""Coherent physical reader corruptions in memory; no original byte changes."""
import argparse,contextlib,copy,io,json,struct
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science89 import read_leaf89 as reader
from tests.nomacro_science89.retained_roots89 import RetainedRoots89
def pack(w):return struct.pack('<'+'Q'*len(w),*w)
def bit(v):return struct.unpack('<Q',struct.pack('<d',v))[0]
def main(directory,output):
 actor=git('rev-parse','HEAD').decode().strip();original=reader.inventory(directory)
 with contextlib.redirect_stdout(io.StringIO()):baseline=reader.main(directory,None)
 req_raw=(directory/'case1-before.bin').read_bytes();res_raw=(directory/'case1-result.bin').read_bytes();req=reader.request(req_raw);res=reader.result(res_raw)
 bindings=json.loads(git('show','HEAD:tests/nomacro_science89/ROOT_PACKET_BINDINGS_V1.json'));roots=RetainedRoots89(baseline['input_context'],bindings);case=roots.case(0);leaf=reader.leaf_balance(req,res)
 controls=[]
 def reject(label,fn):
  try:fn()
  except (AssertionError,KeyError,ValueError):controls.append(label)
  else:raise AssertionError(('accepted coherent caloric or internal-port corruption',label))
 result_changes=[('published_leaf_temperature',16,30.),('signed_root_heat_zero',17,0.),('signed_root_heat_unsigned',17,abs(float(reader.rational([reader.words(res_raw)[17]])[0]))),('air_heat_zero',18,0.),('vapor_heat_zero',19,0.),('mass_report',20,.001),('energy_report',21,.001)]
 for label,at,value in result_changes:
  w=reader.words(res_raw);w[at]=bit(value);altered=reader.result(pack(w));reject(label,lambda altered=altered:reader.leaf_balance(req,altered))
 for label,at,value in [('cold_donor_wrongly_delegated_warm',8,1),('whole_crop_promotion',9,1),('whole_swap_promotion',10,1),('partial_leaf_publication',12,0),('parent_failure_promoted',5,1902)]:
  w=reader.words(res_raw);w[at]=value;altered=reader.result(pack(w));reject(label,lambda altered=altered:reader.leaf_balance(req,altered))
 request_changes=[('phase_unknown',29,0,False),('forcing_unknown',4,0,False),('root_unit_factor10_cell1',23,10*float(reader.rational(req['root'])[0]),True),('root_mass_missing',23,0.,True),('unsigned_donor_cell1',27,abs(float(reader.rational(req['donor'])[0])),True),('donor_temperature_changed',27,10.,True),('radiation_power_mistaken_as_integrated_heat',15,.1*86.4,True),('contact_duration_duplicated',16,.01*86.4,True),('transpiration_missing',18,0.,True),('unqualified_cold_leaf_range',19,-1.,True),('unqualified_donor_range',21,-21.,True)]
 for label,at,value,is_float in request_changes:
  w=reader.words(req_raw);w[at]=bit(value) if is_float else value;altered=reader.request(pack(w));reject(label,lambda altered=altered:reader.leaf_balance(altered,res))
 # Equal/opposite published air and vapor errors leave the scalar total intact;
 # the primitive caloric checks must still reject their physically false values.
 w=reader.words(res_raw)
 for at in [18,19]:w[at]=bit(float(reader.rational([w[at]])[0])+.001)
 altered=reader.result(pack(w));reject('cancelled_air_vapor_primitive_errors',lambda:reader.leaf_balance(req,altered))
 for label,key,value in [('root_enthalpy_sign_clamped','root_enthalpy_J_m2',abs(leaf['root_enthalpy_J_m2'])),('root_cm_unit_factor10','root_cm',[10*v for v in leaf['root_cm']]),('root_water_export_duplicated','transpiration_kg_m2',2*leaf['transpiration_kg_m2'])]:
  bad=copy.deepcopy(leaf);bad[key]=value;reject(label,lambda bad=bad:reader.soil_leaf_balance(case,bad,{}))
 for label,value in [('root_added_again_as_external',leaf['leaf_own_exterior_J_m2']+leaf['root_enthalpy_J_m2']),('root_removed_twice',leaf['leaf_own_exterior_J_m2']-leaf['root_enthalpy_J_m2']),('leaf_own_exterior_missing',F(0))]:
  bad=copy.deepcopy(leaf);bad['leaf_own_exterior_J_m2']=value;reject(label,lambda bad=bad:reader.soil_leaf_balance(case,bad,{}))
 for label,key,at,delta in [('equal_opposite_interior_liquid_energy_errors','FACE',1,.001),('equal_opposite_interior_conductive_heat_errors','CALORIC_CONDUCTION',1,1.),('altered_local_phase_inventory','CALORIC_M1',0,.01),('duplicated_actual_root_thermal_sink','CALORIC_SOURCE_OUT',0,float(case['root'][0]))]:
  bad=copy.deepcopy(case);v=reader.binary64(bad['row'][key]);v[at]+=F(delta);bad['row'][key]=[f'{bit(float(x)):016x}' for x in v];reject(label,lambda bad=bad:reader.soil_leaf_balance(bad,leaf,{}))
 assert len(controls)==len(set(controls)) and len(controls)==34
 with contextlib.redirect_stdout(io.StringIO()):after=reader.main(directory,None)
 assert baseline==after and original==reader.inventory(directory) and actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r=dict(status='THIRTY_FOUR_COHERENT_LEAF_ROOT_INTERNAL_PORT_AND_COMPLETE_ENERGY_CORRUPTIONS_REFUSED',actual_reader=actor,refused=controls,count=len(controls),full_baseline_report_exact_after_controls=True,positive_reports_kept_in_memory=True,all_original_source_and_raw_bytes_unchanged=True,compiler_executions=0,model_executions=0,new_heat_periods=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,excluded_pair_actual_selections=0)
 if output is not None:
  assert not output.resolve().is_relative_to(reader.R);body=(json.dumps(r,indent=2)+'\n').encode()
  if output.exists() and output.resolve().is_relative_to(directory.resolve()):assert output.read_bytes()==body
  else:output.write_bytes(body)
 print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
