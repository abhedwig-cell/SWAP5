"""Independent exact-rational inventory and FV equations, no compiler/model execution."""
import argparse,hashlib,json,math,struct,sys
from datetime import date
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest();EL=F(1,10**9);ML=F(1,10**12)
NAMES=['dz','distance','porosity','water0','water1','T0','T1','capacity','conductivity','quartz','clay','organic','q','root','immobile','irrigation','head']
def frames(raw):
 off=0;rows=[]
 while off<len(raw):
  assert len(raw)-off>=128,'TRUNCATED_FRAME';header=struct.unpack_from('<9q7d',raw,off);magic,n,step,*_=header
  assert magic==9501 and 2<=n<=10000 and step==len(rows)+1,'FRAME_IDENTITY'
  assert header[3:9]==(0,0,6,0,3,1),'DECLARED_DOMAIN'
  size=144+136*n;assert len(raw)-off>=size,'TRUNCATED_FRAME';offset=off+128;v={};loc={}
  for name in NAMES:
   count=n+int(name in ['distance','q']);loc[name]=offset;values=struct.unpack_from('<'+str(count)+'d',raw,offset);assert all(math.isfinite(x) for x in values),'NONFINITE';v[name]=list(map(F,values));offset+=8*count
  assert offset==off+size;scalar=list(header[-7:]);assert all(math.isfinite(x) for x in scalar);rows.append(dict(header=header,v=v,loc=loc,scalar=list(map(F,scalar)),offset=off));off+=size
 assert rows and off==len(raw),'EMPTY_OR_TRAILING';return rows
def capacities(v,name):
 solid=[(v['quartz'][i]*2660*800+v['clay'][i]*2650*900+v['organic'][i]*1300*1920)/10**6 for i in range(len(v['dz']))]
 return [solid[i]+F(418,100)*w+F(1212,10**6)*(v['porosity'][i]-w) for i,w in enumerate(v[name])]
def inventory(v,water,temp):return sum(dz*c*t for dz,c,t in zip(v['dz'],capacities(v,water),v[temp]))
def audit(raw,case):
 fs=frames(raw);out=[];previous=None;first=fs[0]['v'];initial=[(10,10),(5,20),(20,5)][case];depth=F(0)
 for i,dz in enumerate(first['dz']):
  expected=F(initial[0])+F(initial[1]-initial[0])*(depth+dz/2)/200;depth+=dz
  assert abs(first['T0'][i]-expected)*dz*first['capacity'][i]<=EL,'INITIAL_PROFILE'
 for row in fs:
  v=row['v'];t,dt,pond,qtop,qbot,tetop,tebot=row['scalar'];n=len(v['dz']);assert dt>0 and pond==qtop==qbot==0,'PRESCRIBED_CLOSED_WATER'
  assert all(x>0 for x in v['dz']+v['distance']+v['capacity']+v['conductivity']),'POSITIVE_MATERIAL_GEOMETRY'
  assert all(x==0 for x in v['root']+v['immobile']+v['irrigation']),'INACTIVE_MATERIAL_SOURCES'
  assert all(F(0)<=w<=p<=1 for name in ['water0','water1'] for w,p in zip(v[name],v['porosity'])),'WATER_DOMAIN'
  assert tetop==v['T1'][0],'ZERO_TOP_HEAT'
  face=[F(0)]+[dt*v['conductivity'][i]*(v['T1'][i-1]-v['T1'][i])/v['distance'][i] for i in range(1,n)]+[F(0)]
  conductive=[v['dz'][i]*v['capacity'][i]*(v['T1'][i]-v['T0'][i])-(face[i]-face[i+1]) for i in range(n)]
  assert max(map(abs,conductive))<=EL and abs(sum(conductive))<=EL,'THERMAL_EQUATIONS'
  c0,c1=capacities(v,'water0'),capacities(v,'water1');temperature_bound=max(map(abs,v['T0']+v['T1']))
  constitutive=[abs(v['capacity'][i]-(c0[i]+c1[i])/2)*v['dz'][i]*temperature_bound for i in range(n)];assert max(constitutive)<=EL,'CONSTITUTIVE_CAPACITY'
  reconstructed_mass=[v['dz'][i]*(v['water1'][i]-v['water0'][i])-dt*(v['q'][i+1]-v['q'][i]) for i in range(n)]
  assert max(map(abs,reconstructed_mass))*10<=ML,'LOCAL_RECONSTRUCTED_MASS'
  physical_face=list(v['q']);physical_face[0]=physical_face[-1]=F(0)
  physical_mass=[v['dz'][i]*(v['water1'][i]-v['water0'][i])-dt*(physical_face[i+1]-physical_face[i]) for i in range(n)]
  water=sum(v['dz'][i]*(v['water1'][i]-v['water0'][i]) for i in range(n));assert sum(physical_mass)==water
  error_bound=(F(418,100)-F(1212,10**6))*temperature_bound*sum(map(abs,physical_mass))
  stock=inventory(v,'water1','T1')-inventory(v,'water0','T0');robust=abs(stock)>error_bound+EL
  assert robust==(case!=0),'CONTROL_OR_GRADIENT_DISCRIMINATOR'
  if previous is not None:
   p=previous['v'];assert t>previous['scalar'][0],'CLOCK_ORDER'
   assert all(v[k]==p[k] for k in ['dz','distance','porosity','quartz','clay','organic']),'CHANGED_MATERIAL_GEOMETRY'
   assert v['T0']==p['T1'] and v['water0']==p['water1'],'NONCONTIGUOUS_STATE'
  out.append(dict(step=row['header'][2],clock=float(t),dt=float(dt),true_inventory_change_J_cm2=float(stock),maximum_cell_conduction_residual_J_cm2=float(max(map(abs,conductive))),column_conduction_residual_J_cm2=float(sum(conductive)),maximum_constitutive_energy_residual_J_cm2=float(max(constitutive)),column_water_change_cm=float(water),maximum_reconstructed_cell_mass_residual_kg_m2=float(max(map(abs,reconstructed_mass))*10),maximum_prescribed_boundary_cell_mass_residual_kg_m2=float(max(map(abs,physical_mass))*10),measured_water_residual_enthalpy_bound_J_cm2=float(error_bound),original_reconstructed_q_top_cm_day=float(v['q'][0]),true_inventory_within_original_energy_limit=abs(stock)<=EL,heat_inventory_failure_exceeds_measured_water_error_bound=robust))
  previous=row
 start=fs[0]['scalar'][0];end=fs[-1]['scalar'][0]+fs[-1]['scalar'][1];days=(date(2002,5,11)-date(2002,5,10)).days+1;assert abs(end-start-days)<F(1,10**8),'ORIGINAL_CLOCK_DURATION'
 prefix=inventory(fs[-1]['v'],'water1','T1')-inventory(first,'water0','T0');assert prefix==sum(inventory(row['v'],'water1','T1')-inventory(row['v'],'water0','T0') for row in fs),'STOCK_TELESCOPING'
 return dict(status='BOUNDED95_ORIGINAL_CONDUCTION_PASS_WITH_TYPED_INVENTORY_NEGATIVES_AND_MEASURED_WATER_RESIDUALS',case=case,nodes=len(first['dz']),frames=len(fs),actual_original_duration_days=days,original_preexecution_one_day_label_qualified=False,actual_dt_sum_days=float(sum(row['scalar'][1] for row in fs)),prefix_true_inventory_change_J_cm2=float(prefix),maximum_cell_conduction_residual_J_cm2=max(r['maximum_cell_conduction_residual_J_cm2'] for r in out),maximum_prescribed_boundary_mass_residual_kg_m2=max(r['maximum_prescribed_boundary_cell_mass_residual_kg_m2'] for r in out),original_strict_inventory_energy_limit_failure_frames=sum(not r['true_inventory_within_original_energy_limit'] for r in out),robust_heat_inventory_failure_frames=sum(r['heat_inventory_failure_exceeds_measured_water_error_bound'] for r in out),all_original_energy_and_mass_limits_unchanged=True,complete_prescribed_boundary_water_balance_qualified=False,original_full_sensible_energy_qualified=False,production_default_B1_heat_defect_established=False,B1_patch_selected=False,whole_SWAP_energy_qualified=False,rows=out)
def controls(raw):
 fs=frames(raw);first=fs[0];v=first['v'];n=len(v['dz']);c1=capacities(v,'water1');mutations=[]
 def altered(name,index,value):
  b=bytearray(raw);struct.pack_into('<d',b,first['loc'][name]+index*8,float(value));return b
 mutations.append(('truncated',raw[:-1]))
 mutations.append(('interior_flux_equal_opposite_cell_mass_errors',altered('q',n//2,v['q'][n//2]+F(1,10000))))
 mutations.append(('capacity',altered('capacity',0,v['capacity'][0]+F(1,100))))
 b=altered('T1',n//2,v['T1'][n//2]+F(1,100));i,j=n//2,n//2+1;delta=F(1,100)*v['dz'][i]*c1[i]/(v['dz'][j]*c1[j]);struct.pack_into('<d',b,first['loc']['T1']+j*8,float(v['T1'][j]-delta));new=frames(bytes(b))[0]['v'];assert abs(inventory(new,'water1','T1')-inventory(v,'water1','T1'))<=EL;mutations.append(('opposite_cell_T_errors_column_inventory_preserved',b))
 mutations.append(('foreign_initial_profile',altered('T0',0,v['T0'][0]+1)))
 b=bytearray(raw);struct.pack_into('<d',b,72+3*8,.001);mutations.append(('fake_exterior_water',b))
 mutations.append(('porosity',altered('porosity',0,v['porosity'][0]+F(1,100))))
 b=bytearray(raw);struct.pack_into('<q',b,4*8,1);mutations.append(('foreign_macro_header_not_model_selection',b))
 refused=[]
 for name,b in mutations:
  try:audit(bytes(b),0)
  except (AssertionError,struct.error) as e:refused.append(dict(name=name,reason=str(e),refused=True))
  else:raise AssertionError(('Accepted invalid95 physical control',name))
 assert len(refused)==8;return refused
def read(results,output,expected_report_days=6):
 execution=json.loads((results/'EXECUTION95.json').read_bytes());assert execution['status']=='ACTUAL_ORIGINAL95_CLI_INPUT_ACCEPTED_AND_SELECTED_ENDPOINT_TRACE_ON_OFF_EXACT_PENDING_INDEPENDENT_BALANCE_READ' and execution['new_model_processes']==6 and execution['new_original_project_days']==expected_report_days
 reports=[];bodies=[]
 for case in range(3):
  off=results/('case'+str(case)+'-trace0');on=results/('case'+str(case)+'-trace1');assert (off/'selected-endpoint95.bin').read_bytes()==(on/'selected-endpoint95.bin').read_bytes();assert (on/'swap.ok').is_file() and (off/'swap.ok').is_file()
  raw=(on/'accepted-water-heat95.bin').read_bytes();reports.append(audit(raw,case));bodies.append(raw)
 decoded=[frames(b) for b in bodies]
 assert len({len(v) for v in decoded})==1
 for triple in zip(*decoded):
  for k in ['dz','distance','porosity','water0','water1','q','root','immobile','irrigation','head']:assert triple[0]['v'][k]==triple[1]['v'][k]==triple[2]['v'][k],('Different hydraulic control trajectory',k)
  assert triple[0]['scalar'][:5]==triple[1]['scalar'][:5]==triple[2]['scalar'][:5]
 ctrl=controls(bodies[0]);r=dict(status='INDEPENDENT95_EXACT_RATIONAL_ACTUAL_ORIGINAL_HYDRAULIC_THERMAL_DISCRIMINATOR_READ',actual_independent_reader_source=subprocess_head(),actual_model_execution_source=execution['actual_execution_source'],actual_model_build_source=execution['actual_build_source'],optimization=execution['optimization'],raw_sha256=[H(b) for b in bodies],cases=reports,physical_controls_refused=ctrl,count=len(ctrl),all_three_actual_hydraulic_trajectories_exact=True,all_three_selected_endpoint_on_off_exact=True,original_execution_report_calendar_days_field_preserved=expected_report_days,actual_original_calendar_days_for_six_successful_processes=12,original_report_bytes_rewritten=False,original_model_periods_reexecuted=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(status=r['status'],optimization=r['optimization'],frames=sum(v['frames'] for v in reports),robust_negative_frames=sum(v['robust_heat_inventory_failure_frames'] for v in reports),controls_refused=len(ctrl),actual_successful_original_days=12,prefix_inventory_changes_J_cm2=[v['prefix_true_inventory_change_J_cm2'] for v in reports])));return r
def subprocess_head():
 import subprocess
 return subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.results,a.output)
