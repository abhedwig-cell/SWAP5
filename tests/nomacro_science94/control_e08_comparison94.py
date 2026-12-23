"""Eight coherent physical/inventory corruptions; original files never changed."""
import argparse,hashlib,json,struct,subprocess,sys
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science94.read_e08_comparison94 import audit
H=lambda b:hashlib.sha256(b).hexdigest()
def control(folder,output):
 actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 original=(folder/'actual-original-inputs/case2.bin').read_bytes();modern=(folder/'results/case2.bin').read_bytes();good=audit(original,modern,2);v=list(struct.unpack_from('<30d',modern,24));cases=[]
 def add(label,changes,case_id=2,global_unchanged=False):
  w=list(v)
  for index,value in changes.items():w[index]=value
  bad=struct.pack('<qqq30d',2,case_id,0,*w)
  if global_unchanged:assert F(w[10])+F(w[11])==F(v[10])+F(v[11])
  cases.append((label,bad,global_unchanged))
 add('opposite_local_temperature_errors_same_column_inventory',{10:v[10]+.015625,11:v[11]-.015625},global_unchanged=True)
 add('opposite_cell_storage_book_errors_same_total',{15:v[15]+.015625,16:v[16]-.015625})
 add('missing_active_internal_gas_transport',{8:0.0})
 add('opposite_internal_water_flow',{5:-v[5]})
 add('wrong_original_conductance_binding',{3:2*v[3]})
 add('fabricated_exterior_heat_book',{13:.015625})
 add('foreign_case_identity',{},case_id=3)
 add('zeroed_active_liquid_enthalpy',{22:0.0})
 rows=[]
 for label,bad,global_unchanged in cases:
  try:audit(original,bad,2)
  except AssertionError:rows.append(dict(control=label,refused=True,coherent_modified_raw_body_sha256=H(bad),hash_guard_not_used_to_reject=True,column_inventory_preserved_by_temperature_mutation=global_unchanged))
  else:raise AssertionError(('physical corruption accepted',label))
 assert len(rows)==8 and (folder/'actual-original-inputs/case2.bin').read_bytes()==original and (folder/'results/case2.bin').read_bytes()==modern
 r=dict(status='EIGHT_CLOSED_E08_INPUT_LOCAL_INVENTORY_DONOR_AND_ROLE_CORRUPTIONS_REFUSED',actual_reader_source=actor,actual_good_original_sha256=H(original),actual_good_modern_sha256=H(modern),controls=rows,count=8,positive_exact_same_raw_body_rechecked=audit(original,modern,2)==good,all_original_input_and_result_bytes_unchanged=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();control(a.input,a.output)
