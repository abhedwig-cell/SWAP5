"""Independent exact inventory, upwind liquid/gas transport and matrix oracle."""
import argparse,hashlib,json,math,struct,subprocess
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest();EL=F(1,10**9)
def audit(original,modern,case):
 assert len(original)==224 and len(modern)==264;assert struct.unpack_from('<qq',original)==(2,case) and struct.unpack_from('<qqq',modern)==(2,case,0)
 ov=struct.unpack_from('<26d',original,16);mv=struct.unpack_from('<30d',modern,24);assert all(map(math.isfinite,ov+mv));o=list(map(F,ov));v=list(map(F,mv))
 dt=o[0];dz=o[1:3];dist=o[3:6];th0=o[6:8];th1=o[8:10];t0=o[10:12];sat=o[21:23];solid,cw,cg,g=v[:4];wf=v[4:7];gf=v[7:10];t=v[10:12];total_storage,total_exterior,native_residual=v[12:15]
 assert dt==F(1,4) and dz==[F(10)]*2 and dist==[F(5),F(10),F(5)] and th0==[F(1,4),F(3,8)] and sat==[F(1,2)]*2
 assert th1==(th0 if case==0 else [F(5,16)]*2) and t0==([F(10)]*2 if case==1 else ([F(20),F(5)] if case==3 else [F(5),F(20)]))
 expected_solid=(o[18]*2660*800+o[19]*2650*900+o[20]*1300*1920)/10**6;assert abs(solid-expected_solid)<F(1,10**12)
 assert cw==F(4.18) and cg==F(.001212) and g==F(float(dt*o[17]/dist[1]))
 volume=dz[0]*(th1[0]-th0[0]);assert wf==[F(0),-volume,F(0)] and gf==[F(0),volume,F(0)] and total_exterior==0
 c0=[solid+cw*th0[j]+cg*(sat[j]-th0[j]) for j in range(2)];c1=[solid+cw*th1[j]+cg*(sat[j]-th1[j]) for j in range(2)]
 du=[dz[j]*(c1[j]*t[j]-c0[j]*t0[j]) for j in range(2)];qc=[F(0),g*(t[0]-t[1]),F(0)];qw=[F(0),-cw*volume*t[1],F(0)];qg=[F(0),cg*volume*t[0],F(0)]
 transfer=[x+y+z for x,y,z in zip(qc,qw,qg)];local=[du[j]-(transfer[j]-transfer[j+1]) for j in range(2)];assert max(map(abs,local))<=EL and abs(sum(du))<=EL
 a=dz[0]*c1[0]+g+cg*volume;b=-g-cw*volume;c=-g-cg*volume;d=dz[1]*c1[1]+g+cw*volume;det=a*d-b*c;assert det>0;rhs0=dz[0]*c0[0]*t0[0];rhs1=dz[1]*c0[1]*t0[1];oracle=[(d*rhs0-b*rhs1)/det,(a*rhs1-c*rhs0)/det]
 assert max(abs(x-y) for x,y in zip(t,oracle))<F(1,10**10)
 for actual,expected in [(v[15:17],du),(v[17:19],[transfer[0]-transfer[1],transfer[1]-transfer[2]]),(v[19:21],local),(v[21:24],qw),(v[24:27],qg),(v[27:30],qc)]:assert max(abs(x-y) for x,y in zip(actual,expected))<=EL
 assert abs(total_storage-sum(du))<=EL and abs(native_residual-sum(local))<=EL
 return dict(case=case,temperature_C=list(map(float,t)),independent_matrix_temperature_C=list(map(float,oracle)),independent_cell_energy_residual_J_cm2=list(map(float,local)),independent_closed_column_inventory_change_J_cm2=float(sum(du)),exact_closed_column_inventory_change_J_cm2=str(sum(du)),actual_exterior_heat_J_cm2=float(total_exterior),liquid_interior_enthalpy_J_cm2=float(qw[1]),gas_interior_enthalpy_J_cm2=float(qg[1]),conductive_interior_enthalpy_J_cm2=float(qc[1]),energy_gate_J_cm2=float(EL),every_cell_and_column_balance_pass=True,all_internal_exchanges_cancel=True,original_conduction_result_not_rewritten=True)
def read(folder,output,expected_producer='b9096bc66ea036b9ce4c178d8028e6b558a027a1',expected_original_producer='d11cc1298e1dc827cdc09b6e2618dca89331186c'):
 actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R);b=json.loads((folder/'BUILD_E08_94.json').read_bytes())
 assert b['actual_source']==expected_producer and b['original_model_source']==expected_original_producer and b['actual_compiles']==4 and b['actual_links']==b['actual_model_processes']==1 and b['actual_E08_trials']==4 and b['original_thermal_steps_reexecuted']==0
 assert b['all_three_E08_physical_sources_literal_to_qualified92']
 for src,sha in b['source_sha256'].items():assert H((folder/Path(src).name).read_bytes())==sha
 assert set(b['raw_results'])==set(b['actual_original_inputs'])=={f'case{i}.bin' for i in range(4)};rows=[]
 for case in range(4):
  name=f'case{case}.bin';original=(folder/'actual-original-inputs'/name).read_bytes();modern=(folder/'results'/name).read_bytes();assert H(original)==b['actual_original_inputs'][name]['sha256'] and H(modern)==b['raw_results'][name]['sha256'];rows.append(audit(original,modern,case))
 r=dict(status='FOUR_LITERAL_E08_CLOSED_COMPONENT_FULL_INVENTORY_UPWIND_AND_MATRIX_GATES_PASS',actual_model_producer=b['actual_source'],actual_original_model_producer=b['original_model_source'],actual_independent_reader=actor,reader_sha256=H(Path(__file__).read_bytes()),rows=rows,original_negative_conduction_inventory_results_preserved=True,all_three_E08_physical_sources_unchanged=True,complete_for_declared_liquid_gas_sensible_component=True,not_a_new_default_B1_repair=True,full_original_project_admissibility_established=False,production_default_B1_heat_defect_established=False,B1_patch_selected=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert actor==subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=R);output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.input,a.output)
