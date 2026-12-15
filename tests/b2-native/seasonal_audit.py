"""Independent inventory/exterior audit; no model evolution or solver in Python."""
import argparse,csv,json,math,hashlib
from pathlib import Path
def rows(path):
 with path.open(newline='') as f:return list(csv.DictReader(f))
def audit(run,phase):
 params=rows(run/'parameters.csv');profile=rows(run/'profiles.csv');ledger=rows(run/'intervals.csv')
 numerical_mode=(run/'numerical_mode.txt').read_text().strip() if (run/'numerical_mode.txt').exists() else 'strict'
 energy_w={'strict':1e-4,'budget':1e-3}[numerical_mode]
 bytime={}
 for r in profile:bytime.setdefault(float(r['time_seconds']),[]).append(r)
 lines=phase.read_text().splitlines();g0=list(map(float,lines[2].split()));c0=list(map(float,lines[3].split()))
 def pool(x):return x[0]*4180*x[2]+x[1]*(-333580+2100*x[2])
 def inventory(t,g,c):
  water=g[0]+g[1]+c[0]+c[1];energy=pool(g)+pool(c)
  rs=bytime[t]
  if len(rs)!=len(params):raise ValueError('Missing actual profile nodes')
  for r,p in zip(rs,params):
   if r['node']!=p['node']:raise ValueError('Node ordering')
   dz=float(p['dz_cm']);sat=float(p['theta_sat']);total=float(r['theta_total']);l=float(r['theta_liquid']);ice=float(r['theta_ice']);T=float(r['T_C'])
   if abs(total-l-ice)>1e-12 or min(l,ice)<0:raise ValueError('Native phase inventory mismatch')
   water+=10*dz*total
   energy+=1e4*dz*(float(p['solid_cp_J_cm3_K'])*T+l*float(p['liquid_cp_J_cm3_K'])*T+ice*(-333.58+2.1*T)+(sat-total)*float(p['gas_cp_J_cm3_K'])*T)
  return water,energy
 previous=min(bytime);water,energy=inventory(previous,g0,c0);receipts=[]
 for r in ledger:
  n=lambda k:float(r[k])
  if n('start_seconds')!=previous:raise ValueError('Chronology gap')
  end=previous+n('seconds');g=[n('ground_liquid_mm'),n('ground_ice_mm'),n('ground_T_C')];c=[n('canopy_liquid_mm'),n('canopy_ice_mm'),n('canopy_T_C')]
  wn,en=inventory(end,g,c)
  exterior=(n('Rn_W_m2')-n('H_W_m2')-n('vapor_air_W_m2'))*n('seconds')+n('rain_enthalpy_J_m2')+n('snow_enthalpy_J_m2')-n('bottom_conduction_J_m2')-n('bottom_liquid_J_m2')+n('gas_external_J_m2')-n('runoff_enthalpy_J_m2')
  wr=wn-water-n('rain_mm')-n('snow_mm')+n('wet_vapor_mm')+n('soil_vapor_mm')+n('transpiration_mm')+n('runoff_mm')-n('bottom_flux_cm_day')*n('seconds')/8640
  er=en-energy-exterior
  root=sum(float(p['root_sink_cm_day']) for p in bytime[end])*n('seconds')/8640-n('transpiration_mm')
  receipts.append(dict(end_seconds=end,water_residual_mm=wr,enthalpy_residual_J_m2=er,root_residual_mm=root,reported_storage_difference_J_m2=en-energy-n('whole_storage_J_m2')))
  if abs(wr)>1e-7 or abs(root)>1e-8 or abs(er)>max(.02,n('seconds')*energy_w):raise ValueError('Independent physical budget failed: '+str(receipts[-1]))
  previous=end;water=wn;energy=en
 complete=(run/'run_status.txt').read_text().strip()=='COMPLETE_EXPERIMENTAL_NOT_QUALIFIED'
 result=dict(status='PASS_EXPERIMENTAL_NOT_QUALIFIED' if complete else 'INCOMPLETE',intervals=receipts,input_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [phase,run/'profiles.csv',run/'intervals.csv',run/'parameters.csv']})
 (run/'independent_budget_audit.json').write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('phase',type=Path);a=p.parse_args();print(json.dumps(audit(a.run,a.phase),indent=2))
