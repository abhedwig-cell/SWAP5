"""Independent inventory/exterior audit; no model evolution or solver in Python."""
import argparse,csv,json,math,hashlib,itertools,gzip
from pathlib import Path
def rows(path):
 with path.open(newline='') as f:return list(csv.DictReader(f))
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()

def audit(run,phase,detailed=True):
 params=rows(run/'parameters.csv')
 numerical_mode=(run/'numerical_mode.txt').read_text().strip() if (run/'numerical_mode.txt').exists() else 'strict'
 energy_w={'strict':1e-4,'budget':1e-3}[numerical_mode]
 lines=phase.read_text().splitlines();ice_cp=float(lines[4].split()[0])
 g0=list(map(float,lines[2].split()));c0=list(map(float,lines[3].split()))
 initial_path=run/'initial_phase_state.csv'
 initial=rows(initial_path) if initial_path.exists() else None
 if initial is not None:
  if len(initial)!=1:raise ValueError('Exactly one actual initial phase row required')
  i=initial[0]
  g0=[float(i[k]) for k in ['ground_liquid_mm','ground_ice_mm','ground_T_C']]
  c0=[float(i[k]) for k in ['canopy_liquid_mm','canopy_ice_mm','canopy_T_C']]
 def pool(x):return x[0]*4180*x[2]+x[1]*(-333580+ice_cp*x[2])
 def inventory(rs,g,c):
  water=g[0]+g[1]+c[0]+c[1];energy=pool(g)+pool(c)
  if len(rs)!=len(params):raise ValueError('Missing actual profile nodes')
  for r,p in zip(rs,params):
   if r['node']!=p['node']:raise ValueError('Node ordering')
   dz=float(p['dz_cm']);sat=float(p['theta_sat']);total=float(r['theta_total']);l=float(r['theta_liquid']);ice=float(r['theta_ice']);T=float(r['T_C'])
   if not all(math.isfinite(v) for v in [dz,sat,total,l,ice,T]):raise ValueError('Nonfinite profile/parameter value')
   if abs(total-l-ice)>1e-12 or min(l,ice)<0:raise ValueError('Native phase inventory mismatch')
   water+=10*dz*total
   energy+=1e4*dz*(float(p['solid_cp_J_cm3_K'])*T+l*float(p['liquid_cp_J_cm3_K'])*T+ice*(-333.58+ice_cp/1000*T)+(sat-total)*float(p['gas_cp_J_cm3_K'])*T)
  return water,energy
 receipts=[];count=0;maximum={k:0. for k in ['water_residual_mm','enthalpy_residual_J_m2','root_residual_mm','reported_storage_difference_J_m2']}
 cumulative={k:0. for k in maximum};worst={}
 with (run/'profiles.csv').open(newline='') as pf,(run/'intervals.csv').open(newline='') as lf:
  groups=itertools.groupby(csv.DictReader(pf),lambda r:float(r['time_seconds']))
  first,group=next(groups);previous=first;water,energy=inventory(list(group),g0,c0)
  if initial is None and first!=0:raise ValueError('Restart audit requires actual initial_phase_state.csv; original phase packet is not the restart state')
  if initial is not None and float(initial[0]['time_seconds'])!=first:raise ValueError('Actual initial phase/profile clocks differ')
  ledger=csv.DictReader(lf)
  node_check={'reference_vapor_mm','condensate_air_mm'}<=set(ledger.fieldnames)
  condensate_check={'condensate_air_liquid_mm','condensate_air_ice_mm','condensate_air_mm'}<=set(ledger.fieldnames)
  dry_condensate_check={'dry_condensate_liquid_mm','dry_condensate_ice_mm','dry_condensation_mm'}<=set(ledger.fieldnames)
  capacity_fields={'canopy_capacity_release_mm','canopy_capacity_release_liquid_mm','canopy_capacity_release_ice_mm','canopy_capacity_release_snow_ice_mm','canopy_capacity_release_T_C','canopy_capacity_release_J_m2'}
  capacity_check=bool(capacity_fields&set(ledger.fieldnames))
  phase_flow_fields={'zero_end_phase_throughflow_evaluations','zero_end_phase_throughflow_used','zero_end_phase_throughflow_ice_mm','zero_end_phase_throughflow_heat_j_m2'}
  phase_flow_check=bool(phase_flow_fields&set(ledger.fieldnames))
  phase_flow_summary=dict(evaluations=0,used_intervals=0);phase_flow_ice=[];phase_flow_heat=[]
  if phase_flow_check and not phase_flow_fields<=set(ledger.fieldnames):raise ValueError('Incomplete native zero-end phase-throughflow schema')
  if capacity_check:
   if not capacity_fields<=set(ledger.fieldnames):raise ValueError('Incomplete native capacity release schema')
   for key in ('capacity_release_phase_residual_mm','capacity_release_excess_residual_mm','capacity_release_enthalpy_residual_J_m2'):maximum[key]=0.;cumulative[key]=0.
  canopy_previous=c0;ground=g0
  for key,enabled in [('atmospheric_node_water_residual_mm',node_check),('condensate_phase_water_residual_mm',condensate_check),('dry_condensate_phase_water_residual_mm',dry_condensate_check)]:
   if enabled:maximum[key]=0.;cumulative[key]=0.
  for r in ledger:
   n=lambda k:float(r[k])
   if not all(math.isfinite(float(v)) for k,v in r.items() if k!='timestamp'):raise ValueError('Nonfinite native ledger')
   if n('start_seconds')!=previous or n('seconds')<=0:raise ValueError('Chronology gap')
   end=previous+n('seconds');g=[n('ground_liquid_mm'),n('ground_ice_mm'),n('ground_T_C')];c=[n('canopy_liquid_mm'),n('canopy_ice_mm'),n('canopy_T_C')]
   if phase_flow_check:
    evaluations=n('zero_end_phase_throughflow_evaluations');used=n('zero_end_phase_throughflow_used')
    ice=n('zero_end_phase_throughflow_ice_mm');heat=n('zero_end_phase_throughflow_heat_j_m2')
    if evaluations<0 or evaluations!=int(evaluations) or used not in (0.,1.) or evaluations<used:raise ValueError('Invalid native phase-throughflow counters')
    if ice<0 or (used==0 and (ice!=0 or heat!=0)):raise ValueError('Unused native phase-throughflow certificate carries material/heat')
    if used:
     if ground[0]!=0 or ground[1]!=0 or g[0]!=0 or g[1]!=0:raise ValueError('Native phase-throughflow has nonzero prior/end ground stock')
     if 'ground_snow_ice_mm' in r and n('ground_snow_ice_mm')!=0:raise ValueError('Native phase-throughflow retains ground snow tracer')
     if 'soil_skin_T_C' in r and n('soil_skin_T_C')<=0:raise ValueError('Native phase-throughflow is not warm exposed ground')
     mode=run/'zero_end_phase_throughflow_mode.txt'
     if not mode.is_file() or mode.read_text().strip()!='zero-end-phase-flow':raise ValueError('Unattested physical phase-throughflow route')
    phase_flow_summary['evaluations']+=int(evaluations);phase_flow_summary['used_intervals']+=int(used)
    phase_flow_ice.append(ice);phase_flow_heat.append(heat)
   profile_time,profile=next(groups);profile=list(profile)
   if profile_time!=end:raise ValueError('Actual accepted endpoint profile clock differs')
   wn,en=inventory(profile,g,c)
   condensate_energy=n('condensate_air_W_m2') if 'condensate_air_W_m2' in r else 0.
   exterior=(n('Rn_W_m2')-n('H_W_m2')-n('vapor_air_W_m2')-condensate_energy)*n('seconds')+n('rain_enthalpy_J_m2')+n('snow_enthalpy_J_m2')-n('bottom_conduction_J_m2')-n('bottom_liquid_J_m2')+n('gas_external_J_m2')-n('runoff_enthalpy_J_m2')
   wr=wn-water-n('rain_mm')-n('snow_mm')+n('wet_vapor_mm')+n('soil_vapor_mm')+n('transpiration_mm')+n('runoff_mm')-n('bottom_flux_cm_day')*n('seconds')/8640
   er=en-energy-exterior
   root=sum(float(p['root_sink_cm_day']) for p in profile)*n('seconds')/8640-n('transpiration_mm')
   receipt=dict(end_seconds=end,water_residual_mm=wr,enthalpy_residual_J_m2=er,root_residual_mm=root,reported_storage_difference_J_m2=en-energy-n('whole_storage_J_m2'))
   if node_check:receipt['atmospheric_node_water_residual_mm']=n('wet_vapor_mm')+n('soil_vapor_mm')+n('transpiration_mm')-n('reference_vapor_mm')-n('condensate_air_mm')
   if condensate_check:receipt['condensate_phase_water_residual_mm']=n('condensate_air_liquid_mm')+n('condensate_air_ice_mm')-n('condensate_air_mm')
   if dry_condensate_check:receipt['dry_condensate_phase_water_residual_mm']=n('dry_condensate_liquid_mm')+n('dry_condensate_ice_mm')-n('dry_condensation_mm')
   if capacity_check:
    total=n('canopy_capacity_release_mm');liquid=n('canopy_capacity_release_liquid_mm');ice=n('canopy_capacity_release_ice_mm');snow=n('canopy_capacity_release_snow_ice_mm');temperature=n('canopy_capacity_release_T_C')
    if min(total,liquid,ice,snow)<0 or snow>ice:raise ValueError('Invalid native capacity release phase/tracer')
    if total>0 and temperature!=canopy_previous[2]:raise ValueError('Native capacity release does not use actual initial donor temperature')
    receipt['capacity_release_phase_residual_mm']=liquid+ice-total
    receipt['capacity_release_excess_residual_mm']=total-max(0.,canopy_previous[0]+canopy_previous[1]-n('canopy_capacity_mm'))
    expected=pool([liquid,ice,temperature])
    receipt['capacity_release_enthalpy_residual_J_m2']=n('canopy_capacity_release_J_m2')-expected
    if abs(receipt['capacity_release_phase_residual_mm'])>1e-8 or abs(receipt['capacity_release_excess_residual_mm'])>1e-8:raise ValueError('Native capacity release does not match actual initial excess')
    if abs(receipt['capacity_release_enthalpy_residual_J_m2'])>max(1e-8,abs(expected)*1e-12):raise ValueError('Native capacity release signed enthalpy differs')
   for key in ('condensate_air_mm','condensate_air_liquid_mm','condensate_air_ice_mm','dry_condensation_mm','dry_condensate_liquid_mm','dry_condensate_ice_mm','canopy_evaporation_mm','canopy_condensation_mm'):
    if key in r and n(key)<0:raise ValueError('Negative native gross phase amount: '+key)
   count+=1
   if detailed:receipts.append(receipt)
   for k in maximum:
    cumulative[k]+=receipt[k]
    if abs(receipt[k])>=maximum[k]:maximum[k]=abs(receipt[k]);worst[k]=receipt
   if abs(wr)>1e-7 or abs(root)>1e-8 or abs(er)>max(.02,n('seconds')*energy_w):raise ValueError('Independent physical budget failed: '+str(receipt))
   # Native row5 is lv*(sum land vapor - reference vapor - condensate),
   # with its unchanged1e-5 W/m2 raw flux gate. Convert that exact gate
   # to interval water units; a fixed mm gate would incorrectly tighten
   # long steps and loosen short steps. Material partitions remain separate.
   for key in ('atmospheric_node_water_residual_mm','condensate_phase_water_residual_mm','dry_condensate_phase_water_residual_mm'):
    limit=n('seconds')*1e-5/2.45e6+1e-12 if key=='atmospheric_node_water_residual_mm' else 1e-8
    if key in receipt and abs(receipt[key])>limit:raise ValueError('Independent atmospheric water partition failed: '+str(receipt))
   previous=end;water=wn;energy=en;canopy_previous=c;ground=g
  if next(groups,None) is not None:raise ValueError('Unconsumed actual endpoint profiles')
 complete=(run/'run_status.txt').read_text().strip()=='COMPLETE_EXPERIMENTAL_NOT_QUALIFIED'
 sources=[phase,run/'profiles.csv',run/'intervals.csv',run/'parameters.csv']+([initial_path] if initial is not None else [])
 if phase_flow_check and (run/'zero_end_phase_throughflow_mode.txt').is_file():sources.append(run/'zero_end_phase_throughflow_mode.txt')
 result=dict(status='PASS_EXPERIMENTAL_NOT_QUALIFIED' if complete else 'INCOMPLETE',intervals=receipts,accepted_steps=count,numerical_mode=numerical_mode,
  independent_energy_budget_W_m2=energy_w,maximum_absolute_residual=maximum,cumulative_residual=cumulative,worst_intervals=worst,
  first_seconds=first,final_seconds=previous,actual_initial_phase_state=initial is not None,input_sha256={p.name:sha(p) for p in sources})
 if phase_flow_check:result['zero_end_phase_throughflow_internal_diagnostics']=dict(**phase_flow_summary,ice_mm=math.fsum(phase_flow_ice),heat_j_m2=math.fsum(phase_flow_heat),scope='Internal conversion diagnostics only; excluded from independently reconstructed exterior water/energy; native conversion certificate is not reconstructed from these four fields')
 (run/'independent_budget_audit.json').write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('phase',type=Path);p.add_argument('--compact',action='store_true');a=p.parse_args();print(json.dumps(audit(a.run,a.phase,not a.compact),indent=2))
