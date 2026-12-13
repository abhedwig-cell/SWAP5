"""Independent exact-rational original conduction and full closed sensible inventory."""
import argparse,hashlib,json,math,struct,subprocess
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest();EL=F(1,10**9)
def read(folder,output,expected_producer='d11cc1298e1dc827cdc09b6e2618dca89331186c'):
 actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 b=json.loads((folder/'BUILD94.json').read_bytes());assert b['actual_source']==expected_producer and b['actual_compiles']==9 and b['actual_links']==b['actual_model_processes']==1 and b['actual_original_thermal_steps']==4 and b['original_hydraulic_solves']==b['original_project_periods']==0
 assert b['original_temperature_and_tridag_whole_bytes_literal'] and b['original_afgen_2_body_literal'] and b['source_manifest_sha256']=='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
 for name in ['temperature.f90','tridag.f90']:assert H((folder/name).read_bytes())==b['source_sha256'][name]==b['units'][name]['sha256']
 assert H((folder/'afgen_2_literal.f90').read_bytes())==b['units']['afgen_2_literal.f90']['sha256']
 assert set(b['raw_results'])=={f'case{i}.bin' for i in range(4)};rows=[]
 for case in range(4):
  name=f'case{case}.bin';raw=(folder/'results'/name).read_bytes();assert H(raw)==b['raw_results'][name]['sha256'] and len(raw)==b['raw_results'][name]['bytes']==224
  n,k=struct.unpack_from('<qq',raw);assert n==2 and k==case;vals=struct.unpack_from('<26d',raw,16);assert all(map(math.isfinite,vals));at=0
  def take(count):
   nonlocal at
   v=list(map(F,vals[at:at+count]));assert len(v)==count;at+=count;return v
  dt=take(1)[0];dz=take(2);distance=take(3);th0=take(2);th1=take(2);t0=take(2);t1=take(2);cap=take(2);conductivity=take(2);fq,fc,fo=take(3);sat=take(2);top,bottom,qt=take(3);assert at==26
  assert dt==F(1,4) and dz==[F(10)]*2 and distance==[F(5),F(10),F(5)] and th0==[F(1,4),F(3,8)] and sat==[F(1,2)]*2
  assert th1==(th0 if case==0 else [F(5,16)]*2) and t0==([F(10)]*2 if case==1 else ([F(20),F(5)] if case==3 else [F(5),F(20)]))
  assert all(F(0)<=x<=s for x,s in zip(th0+th1,sat+sat)) and all(x>0 for x in cap+conductivity) and sum(th0)==sum(th1)
  assert qt==0 and top==t1[0] and bottom==t0[1]
  interior=dt*conductivity[1]/distance[1]*(t1[0]-t1[1]);faces=[F(0),interior,F(0)]
  conductive_residual=[dz[j]*cap[j]*(t1[j]-t0[j])-(faces[j]-faces[j+1]) for j in range(2)]
  assert max(map(abs,conductive_residual))<=EL and abs(sum(conductive_residual))<=EL
  c0,c1=(cap[j]*dz[j] for j in range(2));h=dt*conductivity[1]/distance[1];det=(c0+h)*(c1+h)-h*h;rhs0=c0*t0[0];rhs1=c1*t0[1];expected=[((c1+h)*rhs0+h*rhs1)/det,(h*rhs0+(c0+h)*rhs1)/det]
  assert max(abs(x-y) for x,y in zip(t1,expected))<F(1,10**10)
  solid=(fq*2660*800+fc*2650*900+fo*1300*1920)/10**6;water=F(418,100);air=F(1212,10**6)
  capacity0=[solid+water*th0[j]+air*(sat[j]-th0[j]) for j in range(2)];capacity1=[solid+water*th1[j]+air*(sat[j]-th1[j]) for j in range(2)]
  capacitymid=[(x+y)/2 for x,y in zip(capacity0,capacity1)];assert max(abs(x-y) for x,y in zip(cap,capacitymid))<F(1,10**12)
  stocks0=[dz[j]*capacity0[j]*t0[j] for j in range(2)];stocks1=[dz[j]*capacity1[j]*t1[j] for j in range(2)];du=[y-x for x,y in zip(stocks0,stocks1)]
  composition=[dz[j]*(capacity1[j]-capacity0[j])*(t1[j]+t0[j])/2 for j in range(2)];midincrement=[dz[j]*capacitymid[j]*(t1[j]-t0[j]) for j in range(2)]
  assert du==[x+y for x,y in zip(midincrement,composition)]
  column=sum(du);passed=abs(column)<=EL
  if case in [0,1]:assert passed,'Fixed-water/constant-temperature discriminating control failed'
  rows.append(dict(case=case,actual_temperature_C=list(map(float,t1)),independent_original_conductive_FV_temperature_C=list(map(float,expected)),original_midpoint_conductive_cell_residual_J_cm2=list(map(float,conductive_residual)),original_midpoint_conductive_column_residual_J_cm2=float(sum(conductive_residual)),full_sensible_inventory_cell_change_J_cm2=list(map(float,du)),full_sensible_inventory_column_change_J_cm2=float(column),exact_full_sensible_inventory_column_change_J_cm2=str(column),physical_exterior_heat_J_cm2=0,physical_exterior_mass_kg_m2=0,whole_column_water_change_kg_m2=0,whole_column_gas_volume_change_m3_m2=0,composition_identity_contribution_J_cm2=float(sum(composition)),energy_gate_J_cm2=float(EL),original_conduction_equations_pass=True,closed_complete_sensible_inventory_pass=passed,role='CLOSED_DECLARED_COMPONENT_INVENTORY_PASS' if passed else 'ORIGINAL_CONDUCTION_MODEL_CLOSED_COMPONENT_INVENTORY_FAILURE_PRESERVED',prescribed_internal_mass_redistribution_not_original_hydraulic_solve=True))
 r=dict(status='ORIGINAL94_CLOSED_COMPONENT_CONDUCTION_AND_TRUE_SENSIBLE_INVENTORY_INDEPENDENTLY_READ',actual_model_producer=b['actual_source'],actual_independent_reader=actor,reader_sha256=H(Path(__file__).read_bytes()),rows=rows,original_conduction_cases_pass=sum(x['original_conduction_equations_pass'] for x in rows),closed_inventory_cases_pass=sum(x['closed_complete_sensible_inventory_pass'] for x in rows),closed_inventory_cases_failure=sum(not x['closed_complete_sensible_inventory_pass'] for x in rows),scope='Literal original thermal component with declared conservative internal water redistribution and zero exterior heat/mass. No actual original hydraulic solve or full project admissibility. Sensible thermal inventory, not mechanical/chemical energy.',full_original_project_admissibility_established=False,production_default_B1_heat_defect_established=False,B1_patch_selected=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert actor==subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=R);output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.input,a.output)
