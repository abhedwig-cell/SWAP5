"""Short complementary joint-event fixtures; no coefficient/matrix/weather invention."""
from pathlib import Path
import argparse,hashlib,json,subprocess
from mean7_irrigation70_inputs import control
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()

def make(parent,output):
 raw=(parent/'INPUTS.json').read_bytes();prior=json.loads(raw);assert len(prior['cases'])==18
 assert output.is_dir() and not list(output.iterdir());cases=[]
 for row in prior['cases']:
  if row['external']!=1:continue
  original={name:(parent/row['name']/name).read_bytes() for name in row['input_inventory']};assert all(H(b)==row['input_inventory'][n] for n,b in original.items())
  files=dict(original);preserved=row['name']=='cde-type2-file';target=output/row['name'];target.mkdir()
  if not preserved:
   text=files['swap.swp'].decode('cp1252');text=control(text,'TEND','2002-04-01');assert text.count('2002-04-02')==1;text=text.replace('2002-04-02','2002-03-31',1);files['swap.swp']=text.encode('cp1252')
   text=files['mean7-fixed70.irg'].decode('cp1252');assert text.count('2002-04-02')==1;files['mean7-fixed70.irg']=text.replace('2002-04-02','2002-03-31',1).encode('cp1252')
  for name,b in files.items():
   path=target/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
  inventory={name:H(b) for name,b in files.items()};assert all(inventory[n]==pin for n,pin in row['input_inventory'].items() if n not in ('swap.swp','mean7-fixed70.irg'))
  item=dict(row);item.update(input_inventory=inventory,days=7 if preserved else 4,active_gift_days=[2,5] if preserved else [2,3],cold_window=[3,7] if preserved else [1,4],native_theta_days=[2,5,6] if preserved else [1,2,3],role='LABELLED_SYNTHETIC_COMPLEMENTARY_JOINT_EVENT_SOFTWARE_FIXTURE_NOT_FIELD_CALIBRATION',explicit_labelled_changes=[] if preserved else ['TEND Apr4 to Apr1; four complete days','Second fixed gift Apr2 to Mar31; days2/3, cold1-to4 includes future second gift and one post-gift day'],parameter_matrix_weather_crop_and_geometry_bytes_exact=True)
  if preserved:item['original_Windows_O0_observations_reused_without_primary_rerun']=dict(original_input_directory=str((parent/row['name']).resolve()),actual_original_primary_source='7c54061f294f985c01efbffbab9c1e50ca09cbb9',actual_current_native_source='a84c49fba9d08e6b5640b2b0833493bd59f2ffe4',actual_bounded_B_data='d41c9dbe5ad852c7ffe890d0361b4eb5566e11d8',input_inventory_exact=True)
  cases.append(item)
 assert len(cases)==9
 return dict(status='NINE_LABELLED_COMPLEMENTARY_MEAN7_IRRIGATION70_RUNTIME_INPUTS_WRITTEN_NO_MODEL',actual_factory_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),original_source_input_manifest_sha256=H(raw),cases=cases,original_CDE_type2_Windows_O0_physical_evidence_preserved=True,packaging_variants_not_selected_for_duplicate_primary_campaigns=True,new_coefficients_matrices_or_weather_invented=False,compiler_executions=0,model_executions=0,canonical_admission=False)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--parent',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();q=make(a.parent,a.output);(a.output/'INPUTS.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])
