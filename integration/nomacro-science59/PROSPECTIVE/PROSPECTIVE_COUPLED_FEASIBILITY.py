"""Prospective manufactured two-cell complete thermal interface feasibility only."""
import hashlib,json,subprocess
from pathlib import Path
import mpmath as mp
mp.mp.dps=100
W=Path(__file__).resolve().parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
BASE='aed586fbd6182cc82e348bd3ea22e7cb886d468b'
raw=subprocess.check_output(['git','show',BASE+':integration/nomacro-science58/CONTRACT.json'],cwd=R)
old=json.loads(raw);p=old['manufactured_parameters'];m0=old['manufactured_initial']['total_water_kg_m2']
def d(x):
 if isinstance(x,float):
  n,k=x.as_integer_ratio();return mp.mpf(n)/k
 return mp.mpf(x)
def fmt(x):return mp.nstr(x,85)
def partition(mass,t):
 tr,ts,a,n,m=map(lambda k:d(p[k]),('theta_r','theta_s','alpha','n','m'))
 theta=d(mass)/(d(p['rho'])*d(p['dz']));se=(theta-tr)/(ts-tr);assert 0<se<1
 psi0=d(float(-((se**(-1/m)-1)**(1/n))/a))
 retention=lambda psi:tr+(ts-tr)*(1+(-a*psi)**n)**(-m)
 threshold=d(p['g'])*d(p['tm'])*psi0/d(p['latent'])
 psi=psi0 if t>=threshold else psi0+d(p['latent'])/(d(p['g'])*(d(p['tm'])+threshold))*(t-threshold)
 total=d(p['rho'])*d(p['dz'])*retention(psi0);liquid=d(p['rho'])*d(p['dz'])*retention(psi)
 return liquid,total-liquid,total

def stock(mass,t):
 l,i,_=partition(mass,t)
 return d(p['background_capacity'])*t+l*d(p['water_cp'])*t+i*(d(p['ice_cp'])*t-d(p['latent']))

sequence=[
 dict(face=[.5,.25,.125],source_in=[.25,.125],source_out=[.125,.125],top_T=15.,bottom_T=0.,source_T=[0.,5.],heat=[-500000.,500000.]),
 dict(face=[-.25,-.125,.25],source_in=[.125,.25],source_out=[.25,.125],top_T=0.,bottom_T=0.,source_T=[5.,15.],heat=[-1500000.,2500000.]),
 dict(face=[.25,.125,-.125],source_in=[.125,.125],source_out=[.125,.375],top_T=0.,bottom_T=10.,source_T=[0.,10.],heat=[-1000000.,1500000.]),
 dict(face=[0.,-.125,.125],source_in=[.125,.125],source_out=[.25,.125],top_T=0.,bottom_T=0.,source_T=[15.,5.],heat=[750000.,-1500000.]),
 dict(face=[.25,.125,.25],source_in=[.25,.25],source_out=[.25,.125],top_T=5.,bottom_T=0.,source_T=[5.,0.],heat=[2250000.,-3000000.])]
conductance=2.;seconds_per_time_unit=1.;initial_time=.125;times=[10.125,20.125,30.125,40.125,50.125]
initial_t=[10.,-.02];origin=[stock(m0,d(t))for t in initial_t];mass=[m0,m0];temperature=list(map(d,initial_t));cumulative=[d(0),d(0)];global_heat=d(0);global_water=d(0);rows=[];prior_time=initial_time

def ports(f,t,dt):
 q=list(map(d,f['face']));cp=d(p['water_cp']);faceE=[q[0]*cp*(d(f['top_T'])if q[0]>0 else t[0]),q[1]*cp*(t[0]if q[1]>0 else t[1]),q[2]*cp*(t[1]if q[2]>0 else d(f['bottom_T']))]
 conduction=d(conductance)*dt*(t[0]-t[1]);net=[]
 for i in range(2):
  value=d(f['heat'][i])+faceE[i]-faceE[i+1]+d(f['source_in'][i])*cp*d(f['source_T'][i])-d(f['source_out'][i])*cp*t[i]
  net.append(value+(-conduction if i==0 else conduction))
 exterior=faceE[0]-faceE[2]+sum(d(f['heat'][i])+d(f['source_in'][i])*cp*d(f['source_T'][i])-d(f['source_out'][i])*cp*t[i]for i in range(2))
 assert abs(sum(net)-exterior)<mp.mpf('1e-80')
 return net,exterior,faceE[1],conduction

for step,f in enumerate(sequence,1):
 dt=(d(times[step-1])-d(prior_time))*d(seconds_per_time_unit)
 changes=[d(f['face'][i])-d(f['face'][i+1])+d(f['source_in'][i])-d(f['source_out'][i])for i in range(2)]
 newmass=[float(d(mass[i])+changes[i])for i in range(2)]
 for i in range(2):assert abs(d(newmass[i])-d(mass[i])-changes[i])<mp.mpf('1e-12')
 def residual(a,b):
  ts=[a,b];net,_,_,_=ports(f,ts,dt)
  return tuple(stock(newmass[i],ts[i])-origin[i]-cumulative[i]-net[i]for i in range(2))
 # Bracketed independent scalar predictors, followed by a simultaneous high precision solve.
 guess=[]
 for i in range(2):
  lo,hi=d(p['tmin']),d(p['tmax'])
  def scalar(t):
   ts=list(temperature);ts[i]=t
   return residual(*ts)[i]
  assert scalar(lo)<0<scalar(hi)
  for _ in range(280):
   mid=(lo+hi)/2
   if scalar(mid)<0:lo=mid
   else:hi=mid
  guess.append((lo+hi)/2)
 answer=mp.findroot(residual,tuple(guess),solver='mdnewton',tol=mp.mpf('1e-70'),maxsteps=100)
 temperature=list(answer);assert all(d(p['tmin'])<=t<=d(p['tmax'])for t in temperature)
 rr=residual(*temperature);assert max(map(abs,rr))<mp.mpf('1e-60')
 net,external,adv,cond=ports(f,temperature,dt);cumulative=[cumulative[i]+net[i]for i in range(2)];global_heat+=external;global_water+=sum(changes)
 phases=[partition(newmass[i],temperature[i])for i in range(2)]
 global_residual=sum(stock(newmass[i],temperature[i])for i in range(2))-sum(origin)-global_heat
 mass_residual=sum(q[2]for q in phases)-sum(partition(m0,d(t))[2]for t in initial_t)-global_water
 assert abs(global_residual)<mp.mpf('1e-60')and abs(mass_residual)<mp.mpf('1e-12')
 rows.append(dict(step=step,time=times[step-1],physical_duration_seconds=fmt(dt),total_water_kg_m2=newmass,temperature_C=list(map(fmt,temperature)),liquid_kg_m2=[fmt(q[0])for q in phases],ice_kg_m2=[fmt(q[1])for q in phases],interior_advective_energy_J_m2=fmt(adv),interior_conductive_energy_J_m2=fmt(cond),exterior_energy_increment_J_m2=fmt(external),fresh_physical_global_energy_residual_J_m2=fmt(global_residual),fresh_physical_global_mass_residual_kg_m2=fmt(mass_residual),local_energy_residuals_J_m2=list(map(fmt,rr))))
 mass=newmass;prior_time=times[step-1]
assert any(d(r['interior_advective_energy_J_m2'])>0 for r in rows)and any(d(r['interior_advective_energy_J_m2'])<0 for r in rows)
assert any(d(r['interior_conductive_energy_J_m2'])>0 for r in rows)and any(d(r['interior_conductive_energy_J_m2'])<0 for r in rows)
assert any(d(r['ice_kg_m2'][0])>0 for r in rows)and any(d(r['ice_kg_m2'][1])==0 for r in rows)
contract=dict(schema='SWAP5_SCIENCE59_PROSPECTIVE_TWO_CELL_THERMAL_INTERFACE_AND_ATOMIC_STATE_V1',status='PROSPECTIVE_NOT_IMPLEMENTED_NOT_QUALIFIED',source_parent=BASE,
 role='Manufactured rigid two-cell prescribed-liquid-flux thermal column with explicit known Fourier interface conductance. No original field coefficients inferred. Code58 is admitted; its separate pure metadata registration awaits external GitHub service recovery.',
 inherited_code58=dict(actual_M=BASE,code_admission_custody='bc089f34f015ac4e8463607a6647a68de8e6a443',native_scientific_actor='cf16dc55ada061367bb24e0d2468f61e8f2f1b4d',native_read_custody='4078d537bfd6e510b8120eeb79b8e77024b17b2b',pending_metadata_custody='06848e4c8f638706e12b19f04b772d6848600f61',pending_metadata_NOT_admitted=True),
 equations=dict(water_per_cell='M1_j-M0_j = face_j-face_(j+1)+gross_in_j-gross_out_j',conduction='Q12=G*(t1-t0)*seconds_per_time_unit*(T1_final-T2_final), computed once; opposite signs at the two cells',internal_liquid_heat='Signed common water face multiplied by the final upwind donor liquid enthalpy, computed once in the complete E13 parent',global_energy='Sum freshly queried physical end stocks - immutable initial stocks - cumulative true exterior heat = 0. Interior transport and conduction excluded from exterior accumulation.'),
 required_new_readonly_seams=[dict(owner='mod_open_soil_energy58',purpose='Validated read-only arbitrary-endpoint physical partition/stock query; reuse private partition/stock bodies literally. No state seeding, import, evolution or rebase.',inverse='Only new public declaration and query procedure; remove those exact additions to recover admitted58 module byte-for-byte; all existing types/signatures/numerical statements literal.'),dict(owner='mod_phase_energy13',purpose='Read-only independently assembled true exterior energy in real128 from actual outer faces and gross source donors. Caloric arithmetic remains owned by E13. Never derive external heat from closing residuals or U1-U0.',inverse='Only a new public declaration and query procedure; old public result/request layouts and full evaluator body literal. New exterior query must retain parent validation and refuse all unknown active donors.')],
 composition=dict(reuse='Actual opaque58 per-cell contexts/state/trials; use same SF57 physical law and E56 actual all-water receipts. No duplicate phase law or caloric formula in parent59.',accepted_state='All old58 states plus one true exterior energy/mass cumulative ledger; all immutable initial origins locked. No partial public cell commit.',trial='All cell trials are scratch from the same committed before-state. Shared donor/conductive interface convergence is explicit, parent complete E13/E56 and fixed-origin global budgets gate publication.',commit='Commit both cell trials into a private state copy, then publish the whole parent only after all cells and global invariants pass.',numerical_policy='Bounded coupled iteration with declared damping/iteration limit; interface heat residual subbudget and all original physical budgets fixed. Actual strict one-iteration refusal after genuine child production must be observed; no invalid-input surrogate.',native='Versioned complete parent frame locks topology/contexts/origins and complete two-child native states. Cold continuation and malformed/cross-context imports must preserve full accepted before bytes.'),
 budgets=dict(local_mass_kg_m2=1e-12,global_mass_kg_m2=1e-12,local_energy_J_m2=1e-5,global_energy_J_m2=1e-5,interface_energy_subbudget_fraction=1/64,no_residual_repair=True,no_origin_reset=True),
 selection=dict(local_first=['O0','O2'],native_after_independent_local=['Windows O0','Windows O2','Ubuntu O0','Ubuntu O2'],original_model_periods=0,independent='Separate high precision simultaneous physical roots plus independent complete E13 port reconstruction, actual shared-interface words, real late-cell refusals, atomic rollback/direct retry and own cold.'),
 material=p,geometry_cells=2,manufactured_initial=dict(temperature_C=initial_t,total_water_kg_m2=[m0,m0],time=initial_time),time_unit_seconds=seconds_per_time_unit,known_interface_conductance_W_m2_K=conductance,times=times,forcing=sequence,
 model_scope_exclusions=['Pressure-driven frozen hydraulic feedback','Vapor and gas','Mobile ice','Solutes/reaction','Expansion/heave','General crop/pond or whole SWAP energy','Historical equivalence'],excluded_combination='SWTILL=1 with SWBOTB=9',excluded_pair_actual_selections=0,implemented=False,qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
result=dict(role='100-digit prospective simultaneous-root feasibility only; no Fortran producer, native, rollback or scientific qualification yet',source_parent=BASE,working_precision_decimal_digits=mp.mp.dps,steps=rows,implemented=False,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
for name,value in [('PROSPECTIVE_COUPLED_ENERGY_CONTRACT_V1.json',contract),('PROSPECTIVE_COUPLED_MATHEMATICAL_FEASIBILITY_V1.json',result)]:
 (W/name).write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps(dict(status='PROSPECTIVE_TWO_CELL_FEASIBILITY_ONLY',temperature_C=[r['temperature_C']for r in rows],ice_kg_m2=[r['ice_kg_m2']for r in rows],interior_conduction_J_m2=[r['interior_conductive_energy_J_m2']for r in rows],whole_SWAP_energy_qualified=False),indent=2))
