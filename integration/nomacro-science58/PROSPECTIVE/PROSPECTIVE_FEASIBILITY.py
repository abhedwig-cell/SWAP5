"""Prospective high precision feasibility; no production implementation qualification."""
import hashlib,json,subprocess
from pathlib import Path
import mpmath as mp
mp.mp.dps=100
W=Path(__file__).resolve().parent
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
P='f50dcf99a73c92411352790b8ce780499ac90528'
def d(x):
 if isinstance(x,float):
  n,k=x.as_integer_ratio();return mp.mpf(n)/k
 return mp.mpf(x)
def fmt(x):return mp.nstr(x,85)
p=dict(theta_r=.05,theta_s=.45,alpha=2.,n=1.5,m=1/3,rho=1000.,dz=.1,tm=273.15,g=9.81,latent=333580.,water_cp=4180.,ice_cp=2100.,background_capacity=10000.,tmin=-20.,tmax=20.)
def retention(psi):return d(p['theta_r'])+(d(p['theta_s'])-d(p['theta_r']))*(1+(-d(p['alpha'])*psi)**d(p['n']))**(-d(p['m']))
mass=float(d(p['rho'])*d(p['dz'])*retention(d(-1.)))
def psi_for(mass):
 theta=d(mass)/(d(p['rho'])*d(p['dz']));se=(theta-d(p['theta_r']))/(d(p['theta_s'])-d(p['theta_r']))
 assert 0<se<1
 # Explicit binary64 material reference consumed by unchanged SF57 law.
 return float(-((se**(-1/d(p['m']))-1)**(1/d(p['n'])))/d(p['alpha']))
def phase(mass,t):
 psi=d(psi_for(mass));threshold=d(p['g'])*d(p['tm'])*psi/d(p['latent'])
 total=d(p['rho'])*d(p['dz'])*retention(psi)
 head=psi if t>=threshold else psi+d(p['latent'])/(d(p['g'])*(d(p['tm'])+threshold))*(t-threshold)
 liquid=d(p['rho'])*d(p['dz'])*retention(head)
 return liquid,total-liquid,total,threshold

def stock(mass,t):
 l,i,_,_=phase(mass,t)
 return d(p['background_capacity'])*t+l*d(p['water_cp'])*t+i*(d(p['ice_cp'])*t-d(p['latent']))
def amounts(f):
 top,bottom,si,so=map(d,[f['top'],f['bottom'],f['source_in'],f['source_out']])
 incoming=max(top,0)+max(-bottom,0)+si;outgoing=max(-top,0)+max(bottom,0)+so
 gain=d(p['water_cp'])*(max(top,0)*d(f['top_T'])+max(-bottom,0)*d(f['bottom_T'])+si*d(f['source_T']))
 return incoming,outgoing,gain

def solve(mass,target,f):
 _,outgoing,gain=amounts(f)
 def residual(t):return stock(mass,t)-target-gain+outgoing*d(p['water_cp'])*t
 lo,hi=d(p['tmin']),d(p['tmax']);assert residual(lo)<0<residual(hi)
 for _ in range(400):
  mid=(lo+hi)/2
  if residual(mid)<0:lo=mid
  else:hi=mid
 t=(lo+hi)/2
 assert abs(residual(t))<mp.mpf('1e-80')
 return t,gain-outgoing*d(p['water_cp'])*t

flows=[(.5,-.125,.25,.125,15.,5.,0.,-500000.),(-.25,.25,.125,.375,0.,0.,5.,-1500000.),(.25,.125,.25,.125,0.,0.,0.,-1000000.),(0.,.25,.125,.125,0.,0.,15.,750000.),(.25,.25,.25,.25,5.,0.,5.,2250000.)]
forcing=[dict(zip(('top','bottom','source_in','source_out','top_T','bottom_T','source_T','heat'),v)) for v in flows]
t=d(10.);origin=stock(mass,t);morigin=phase(mass,t)[2];cumQ=d(0);cumM=d(0);rows=[]
for j,f in enumerate(forcing,1):
 inc,out,gain=amounts(f);netM=inc-out;newmass=float(d(mass)+netM)
 assert abs(d(newmass)-d(mass)-netM)<mp.mpf('1e-12')
 newt,adv=solve(newmass,origin+cumQ+d(f['heat']),f)
 cumQ+=d(f['heat'])+adv;cumM+=netM
 l,i,total,threshold=phase(newmass,newt)
 er=stock(newmass,newt)-origin-cumQ;mr=total-morigin-cumM
 assert abs(er)<mp.mpf('1e-75') and abs(mr)<mp.mpf('1e-12')
 rows.append(dict(step=j,total_water_input_kg_m2=newmass,temperature_C=fmt(newt),liquid_kg_m2=fmt(l),ice_kg_m2=fmt(i),threshold_C=fmt(threshold),net_water_kg_m2=fmt(netM),advective_heat_J_m2=fmt(adv),fixed_origin_energy_residual_J_m2=fmt(er),fixed_origin_mass_residual_kg_m2=fmt(mr)))
 mass=newmass;t=newt
assert any(d(r['ice_kg_m2'])>0 for r in rows) and d(rows[-1]['ice_kg_m2'])==0
# Same net water and external heat, different genuine gross donor enthalpy.
probe=dict(top=0.,bottom=0.,source_in=1.,source_out=1.,top_T=0.,bottom_T=0.,source_T=15.,heat=0.)
mass0=float(d(p['rho'])*d(p['dz'])*retention(d(-1.)));t0=d(-1.)
warm,adv=solve(mass0,stock(mass0,t0),probe)
assert warm>t0 and adv>0
contract=dict(schema='SWAP5_SCIENCE58_PROSPECTIVE_OPEN_RIGID_SOIL_ENERGY_V1',source_parent=P,status='PROSPECTIVE_NOT_IMPLEMENTED_NOT_QUALIFIED',
 role='Manufactured prescribed liquid-flux one-cell thermal calorimeter. Mathematical feasibility is not a production or historical PASS.',
 reference_model='Literal SF57 Dall Amico freezing/drying law and E13 caloric accounting; no RFCP to ice inference.',
 physical_scope=dict(rigid_fixed_volume=True,equal_water_ice_density=True,ice_immobile=True,water_ports='LIQUID_ONLY_EXPLICIT',hydraulics='Independently supplied prescribed total-water receipt; no pressure or ice-impedance hydraulic solve',pressure_work='Excluded by selected rigid atmospheric-ice thermal model',vapor=False,gas=False,solute=False,chemistry=False,expansion=False),
 equations=dict(water='M1-M0 = top-bottom+gross_source_in-gross_source_out',energy='U1-U0 = Q_known + cp_w*(max(top,0)*Ttop + max(-bottom,0)*Tbottom + gross_source_in*Tsource - (max(-top,0)+max(bottom,0)+gross_source_out)*T1)',stock='U = C_background*T + liquid*cp_w*T + ice*(cp_i*T-Lf)',material_reference='Invert MvG retention at each supplied total-water endpoint; binary64 psi0 explicit. Evaluate unchanged SF57 partition; never import or reuse a closed SF57 state across a mass change.'),
 authority=dict(caloric='Unchanged mod_phase_energy13 owns actual ledgers and energy arithmetic',binding='Unchanged mod_soil_phase_inventory_binding56 binds actual endpoints signed faces and gross sources',partition='Unchanged mod_closed_soil_freezing57 public factory and partition as temporary reference evaluator only',thermal_state='New opaque context/state/trial with immutable initial energy and mass origins; no closed SF57 state rebasing'),
 budgets=dict(local_mass_kg_m2=1e-12,global_mass_kg_m2=1e-12,local_energy_J_m2=1e-5,global_energy_J_m2=1e-5,root_subbudget_fraction=1/64,no_residual_repair=True),
 required_refusals=['Unknown active donor even when net water zero','Unknown thermal heat even when numerical heat zero','Non-liquid-only water convention or unknown phase role','Mismatched context generation interval owner endpoint ports','Nonfinite/out-of-domain data or unbracketed thermal forcing','Any own water or caloric parent failure','Altered immutable energy/mass origins, wrong native context or generation','Stale/repeated candidate commit'],
 transactional_contract='Trial leaves accepted native bytes, pending publication and cumulative ledgers unchanged. Refusal exposes no valid candidate/ledger. Retry equals direct route; own cold continuation exact on each native host/optimization.',
 evidence_plan=dict(independent='100-digit separately implemented inverse MvG partition scalar open enthalpy solve and all actual port ledgers; original raw refusal images plus direct/retry/cold words',native=['Windows O0','Windows O2','Ubuntu O0','Ubuntu O2'],reuse='Closed57 physical law and all prior accepted evidence literal; no old owner at new HEAD; new composed source owner required'),
 manufactured_parameters=p,manufactured_initial=dict(temperature_C=10.,time=.125,total_water_kg_m2=mass0),forcing=forcing,
 excluded_combination='SWTILL=1 with SWBOTB=9',excluded_combination_selected_count=0,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',default_B1_defect_demonstrated=False)
result=dict(role='100-digit prospective mathematical feasibility only; no Fortran producer, no native/rollback or original-period qualification',source_parent=P,working_precision_decimal_digits=mp.mp.dps,steps=rows,gross_zero_net_discriminator=dict(initial_C=-1.,source_in_kg_m2=1.,source_out_kg_m2=1.,source_T_C=15.,external_heat_J_m2=0.,final_C=fmt(warm),advective_heat_J_m2=fmt(adv)),implementation_qualified=False,whole_SWAP_energy_qualified=False,excluded_combination_selected_count=0)
for name,value in [('PROSPECTIVE_OPEN_SOIL_ENERGY_CONTRACT_V1.json',contract),('PROSPECTIVE_MATHEMATICAL_FEASIBILITY_V1.json',result)]:
 (W/name).write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps(dict(status='PROSPECTIVE_FEASIBILITY_ONLY',temperatures_C=[r['temperature_C'] for r in rows],ice_kg_m2=[r['ice_kg_m2'] for r in rows],zero_net_final_C=fmt(warm),whole_SWAP_energy_qualified=False),indent=2))
