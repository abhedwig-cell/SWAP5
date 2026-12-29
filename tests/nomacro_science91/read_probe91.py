"""Independent exact-rational original thermal boundary audit; no model replay."""
import argparse,hashlib,json,math,struct,subprocess
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest();EL=F(1,10**9)
def read(folder,output):
 actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 build=json.loads((folder/'BUILD91.json').read_bytes());producer=build['actual_source'];assert build['original_temperature_and_tridag_whole_bytes_literal'] and build['actual_original_thermal_steps']==4 and build['actual_model_processes']==1 and build['original_project_periods']==0
 for name in ['temperature.f90','tridag.f90']:
  b=(folder/name).read_bytes();assert H(b)==build['source_sha256'][name]==build['units'][name]['sha256']
 assert build['source_manifest_sha256']=='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
 assert {p.name for p in (folder/'results').iterdir()}==set(build['raw_results'])=={'N1-AIR0.bin','N1-AIR1.bin','N2-AIR0.bin','N2-AIR1.bin'}
 rows=[]
 for name,locator in sorted(build['raw_results'].items()):
  raw=(folder/'results'/name).read_bytes();assert len(raw)==locator['bytes'] and H(raw)==locator['sha256'];n,k=struct.unpack_from('<qq',raw);assert n in [1,2] and k in [0,1] and name==f'N{n}-AIR{k}.bin' and len(raw)==16+8*(7*n+6)
  data=struct.unpack_from('<'+'d'*(7*n+6),raw,16);assert all(math.isfinite(x) for x in data);dt,air,t0=map(F,data[:3]);at=3
  def take(count):
   nonlocal at
   v=list(map(F,data[at:at+count]));assert len(v)==count;at+=count;return v
  dz=take(n);distance=take(n+1);theta=take(n);theta0=take(n);capacity=take(n);conductivity=take(n);temperature=take(n);top,bottom=take(2);assert at==len(data)
  assert dt==1 and air==20*k and t0==0 and top==air and bottom==0
  assert dz==[F(10)]*n and distance==([F(5),F(5)] if n==1 else [F(5),F(10),F(5)]) and theta==theta0==[F(.2)]*n
  assert all(c>0 for c in capacity+conductivity) and len(set(capacity))==len(set(conductivity))==1
  storage=[capacity[j]*dz[j]*(temperature[j]-t0) for j in range(n)]
  top_heat=dt*conductivity[0]/distance[0]*(air-temperature[0]);interior=[] if n==1 else [dt*conductivity[1]/distance[1]*(temperature[0]-temperature[1])]
  residual=[storage[0]-top_heat+(interior[0] if n==2 else 0)]
  if n==2:residual.append(storage[1]-interior[0])
  full=sum(storage)-top_heat;assert sum(residual)==full
  # Independent finite-volume equations use the declared actual original C,K.
  g=dt*conductivity[0]/distance[0];c0=capacity[0]*dz[0]
  if n==1:
   expected=[(c0*t0+g*air)/(c0+g)]
   original_overwritten_row=[c0*t0/(c0+g)]
  else:
   h=dt*conductivity[1]/distance[1];c1=capacity[1]*dz[1];a=c0+g+h;b=c1+h;rhs0=c0*t0+g*air;rhs1=c1*t0;det=a*b-h*h;assert det>0
   expected=[(rhs0*b+h*rhs1)/det,(a*rhs1+h*rhs0)/det];original_overwritten_row=None
  err=max(abs(v-e) for v,e in zip(temperature,expected));passed=max(map(abs,residual))<=EL and abs(full)<=EL
  # Do not relabel an actual nonconserving original output as a solver PASS.
  if n==2 or k==0:assert passed and err<F(1,10**10),'Discriminating N2/zero forcing control or harness failed'
  else:assert not passed and err>1 and temperature==original_overwritten_row,'Original N1 hypothesis not confirmed by these actual bytes'
  rows.append(dict(file=name,N=n,air_C=float(air),actual_temperature_C=list(map(float,temperature)),independent_FV_temperature_C=list(map(float,expected)),max_temperature_difference_C=float(err),cell_energy_residual_J_cm2=list(map(float,residual)),column_energy_residual_J_cm2=float(full),energy_gate_J_cm2=float(EL),physical_boundary_balance_pass=passed,literal_overwritten_original_N1_row_matches=(temperature==original_overwritten_row) if n==1 else None,role='ORIGINAL_COMPONENT_BOUNDARY_DISCREPANCY_REMAINS_FAILURE' if not passed else 'DISCRIMINATING_COMPONENT_CONTROL_PASS'))
 r=dict(status='ORIGINAL91_COMPONENT_N1_POSITIVE_TOP_BOUNDARY_DISCREPANCY_OBSERVED_WITH_N2_AND_ZERO_CONTROLS',actual_model_producer=producer,actual_independent_reader=actor,source_manifest_sha256=build['source_manifest_sha256'],rows=rows,original_failed_component_cases=sum(not v['physical_boundary_balance_pass'] for v in rows),discriminating_control_cases=sum(v['physical_boundary_balance_pass'] for v in rows),actual_original_thermal_steps=4,full_original_project_admissibility_established=False,B1_patch_selected=False,production_B1_heat_defect_established=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert actor==subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=R);output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.input,a.output)
