"""Prospective surface/frozen-column mathematics only; no Fortran producer PASS."""
import hashlib,json,subprocess
from pathlib import Path
import mpmath as mp
mp.mp.dps=100
W=Path(__file__).resolve().parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
BASE='bd4430d21d9cbb411c68ae9c4c892f8d8c69def4'
old=json.loads(subprocess.check_output(['git','show',BASE+':integration/nomacro-science59/CONTRACT.json'],cwd=R));p=old['material'];init=old['manufactured_initial']
def d(x):
 if isinstance(x,float):
  n,k=x.as_integer_ratio();return mp.mpf(n)/k
 return mp.mpf(x)
def text(x):return mp.nstr(x,85)
def partition(mass,t):
 tr,ts,a,n,m=map(lambda k:d(p[k]),('theta_r','theta_s','alpha','n','m'))
 se=(d(mass)/(d(p['rho'])*d(p['dz']))-tr)/(ts-tr);assert 0<se<1
 psi0=d(float(-((se**(-1/m)-1)**(1/n))/a));ret=lambda psi:tr+(ts-tr)*(1+(-a*psi)**n)**(-m)
 threshold=d(p['g'])*d(p['tm'])*psi0/d(p['latent'])
 psi=psi0 if t>=threshold else psi0+d(p['latent'])/(d(p['g'])*(d(p['tm'])+threshold))*(t-threshold)
 scale=d(p['rho'])*d(p['dz']);l=scale*ret(psi);return l,scale*(ret(psi0)-ret(psi)),scale*ret(psi0)
def stock(mass,t):
 l,i,_=partition(mass,t);return d(p['background_capacity'])*t+l*d(p['water_cp'])*t+i*(d(p['ice_cp'])*t-d(p['latent']))
def water_phase(mass,h):
 assert mass>0
 if h < -d(p['latent'])*mass:return d(0),mass,(h+d(p['latent'])*mass)/(mass*d(p['ice_cp']))
 if h<=0:
  ice=-h/d(p['latent']);return mass-ice,ice,d(0)
 return mass,d(0),h/(mass*d(p['water_cp']))
def surface_stock(s):
 l,i,t=s;return l*d(p['water_cp'])*t+i*(d(p['ice_cp'])*t-d(p['latent']))
def hv(t):return d(2501000)+d(1819)*t
atmos=dict(albedo=.2,emissivity=.8,sigma_W_m2_K4=5.670374419e-8,air_contact_J_m2_K=15.)
extra=[dict(shortwave=180000.,longwave_down=4000.,air_T=5.,rain=.125,rain_T=5.,snow=.125,snow_T=-5.,sublimation=.001,evaporation=0.),dict(shortwave=300000.,longwave_down=4000.,air_T=5.,rain=.125,rain_T=5.,snow=0.,snow_T=0.,sublimation=0.,evaporation=0.),dict(shortwave=32000.,longwave_down=3000.,air_T=0.,rain=0.,rain_T=0.,snow=0.,snow_T=0.,sublimation=0.,evaporation=.01),dict(shortwave=16000.,longwave_down=2600.,air_T=0.,rain=0.,rain_T=0.,snow=0.,snow_T=0.,sublimation=0.,evaporation=.005),dict(shortwave=0.,longwave_down=2500.,air_T=-5.,rain=0.,rain_T=0.,snow=.25,snow_T=-5.,sublimation=0.,evaporation=0.)]
G=2.;G12=old['known_interface_conductance_W_m2_K'];retention=1.
mass=list(map(d,init['total_water_kg_m2']));tsoil=list(map(d,init['temperature_C']));surface=[d(1),d(1),d(0)]
origins=[stock(mass[j],tsoil[j])for j in range(2)];soil_cumulative=[d(0),d(0)];global_origin=sum(origins)+surface_stock(surface);global_Morigin=sum(partition(mass[j],tsoil[j])[2]for j in range(2))+sum(surface[:2]);global_ext=d(0);global_Mext=d(0);prior=d(init['time']);rows=[]
for step,(time,soil,f)in enumerate(zip(old['times'],old['forcing'],extra),1):
 dt=(d(time)-prior)*d(old['time_unit_seconds']);bare=sum(surface[:2])==0 and f['rain']==f['snow']==0
 Hbefore=surface_stock(surface);incoming=d(f['rain'])*d(p['water_cp'])*d(f['rain_T'])+d(f['snow'])*(-d(p['latent'])+d(p['ice_cp'])*d(f['snow_T']))
 mixed_mass=sum(surface[:2])+d(f['rain'])+d(f['snow']);mixed_H=Hbefore+incoming
 if not bare:
  mixed=water_phase(mixed_mass,mixed_H);assert d(f['sublimation'])<=mixed[1];m_after=mixed_mass-d(f['sublimation'])
 def atmosphere(t):return d(f['shortwave'])*(1-d(atmos['albedo']))+d(atmos['emissivity'])*d(f['longwave_down'])-d(atmos['emissivity'])*d(atmos['sigma_W_m2_K4'])*dt*(t+d(273.15))**4+d(atmos['air_contact_J_m2_K'])*(d(f['air_T'])-t)
 def evaluate(x,t1,t2):
  ts=[t1,t2]
  if bare:used=x;q=-d(f['evaporation']);heated=[d(0),d(0),d(0)]
  else:
   heated=water_phase(m_after,x);used=heated[2];q=max(heated[0]-d(retention)*heated[1],d(0))
  contact=d(G)*dt*(used-t1);q12=d(soil['face'][1]);qb=d(soil['face'][2]);cp=d(p['water_cp'])
  adv=[q*cp*(used if q>0 else t1),q12*cp*(t1 if q12>0 else t2),qb*cp*(t2 if qb>0 else d(soil['bottom_T']))]
  cond=d(G12)*dt*(t1-t2)
  net=[d(soil['heat'][j])+adv[j]-adv[j+1]+cp*(d(soil['source_in'][j])*d(soil['source_T'][j])-d(soil['source_out'][j])*ts[j])+(contact-cond if j==0 else cond)for j in range(2)]
  newmass=[mass[j]+([q,q12][j]-[q12,qb][j])+d(soil['source_in'][j])-d(soil['source_out'][j])for j in range(2)]
  if bare:r0=atmosphere(used)-contact-d(f['evaporation'])*(hv(used)-cp*t1)
  else:r0=x-Hbefore-incoming-atmosphere(used)+contact+d(f['sublimation'])*hv(mixed[2])
  res=[r0,*[stock(newmass[j],ts[j])-origins[j]-soil_cumulative[j]-net[j]for j in range(2)]]
  return res,used,q,contact,cond,net,newmass,heated,adv
 xguess=d(5)if bare else mixed_H+atmosphere(d(0))-d(f['sublimation'])*hv(mixed[2])
 guess=[]
 for j in range(2):
  lo,hi=d(p['tmin']),d(p['tmax'])
  def scalar(t):
   tt=list(tsoil);tt[j]=t;return evaluate(xguess,*tt)[0][j+1]
  assert scalar(lo)<0<scalar(hi)
  for _ in range(280):
   mid=(lo+hi)/2
   if scalar(mid)<0:lo=mid
   else:hi=mid
  guess.append((lo+hi)/2)
 def residual(x,a,b):return tuple(evaluate(x,a,b)[0])
 answer=list(mp.findroot(residual,(xguess,*guess),solver='mdnewton',tol=mp.mpf('1e-70'),maxsteps=100))
 rr,used,q,contact,cond,net,newmass,heated,adv=evaluate(*answer);assert max(map(abs,rr))<mp.mpf('1e-60')
 assert all(d(p['tmin'])<=t<=d(p['tmax'])for t in[used,*answer[1:]])
 if bare:after=[d(0),d(0),d(0)]
 else:
  if f['sublimation']>0:
   assert atmosphere(used)-contact>=d(f['sublimation'])*(hv(mixed[2])-(-d(p['latent'])+d(p['ice_cp'])*mixed[2]))
  after=[heated[0]-q,heated[1],used]
  if sum(after[:2])==0:after[2]=d(0)
  assert abs(surface_stock(after)-answer[0]+q*d(p['water_cp'])*used)<mp.mpf('1e-75')
 exterior=atmosphere(used)+incoming-d(f['sublimation'])*(hv(mixed[2])if not bare else 0)-d(f['evaporation'])*hv(used)+sum(d(soil['heat'][j])+d(p['water_cp'])*(d(soil['source_in'][j])*d(soil['source_T'][j])-d(soil['source_out'][j])*answer[j+1])for j in range(2))-adv[2]
 externalM=d(f['rain'])+d(f['snow'])-d(f['sublimation'])-d(f['evaporation'])-d(soil['face'][2])+sum(map(d,soil['source_in']))-sum(map(d,soil['source_out']))
 global_ext+=exterior;global_Mext+=externalM;soil_cumulative=[soil_cumulative[j]+net[j]for j in range(2)]
 ge=sum(stock(newmass[j],answer[j+1])for j in range(2))+surface_stock(after)-global_origin-global_ext
 gm=sum(partition(newmass[j],answer[j+1])[2]for j in range(2))+sum(after[:2])-global_Morigin-global_Mext
 assert abs(ge)<mp.mpf('1e-60')and abs(gm)<mp.mpf('1e-12')
 rows.append(dict(step=step,time=time,regime='BARE_EMPTY'if bare else'PHASE_TO_EMPTY'if sum(after[:2])==0 else'PHASE_COEXISTENCE'if after[0]>0 and after[1]>0 else'PHASE_COLD_ICE',surface_temperature_used_C=text(used),surface_after_liquid_ice_T=list(map(text,after)),actual_liquid_interface_kg_m2=text(q),contact_into_soil_J_m2=text(contact),soil_temperature_C=list(map(text,answer[1:])),soil_total_water_kg_m2=list(map(text,newmass)),soil_ice_kg_m2=[text(partition(newmass[j],answer[j+1])[1])for j in range(2)],true_exterior_energy_increment_J_m2=text(exterior),physical_global_energy_residual_J_m2=text(ge),physical_global_mass_residual_kg_m2=text(gm),local_residuals_J_m2=list(map(text,rr))))
 surface=after;mass=newmass;tsoil=answer[1:];prior=d(time)
assert [r['regime']for r in rows]==['PHASE_COEXISTENCE','PHASE_TO_EMPTY','BARE_EMPTY','BARE_EMPTY','PHASE_COLD_ICE']
contract=dict(schema='SCIENCE60_PROSPECTIVE_STAGED_SURFACE_ATMOSPHERE_FROZEN_COLUMN_V1',actual_baseline=BASE,role='Manufactured prospective design and mathematics only, not a Fortran implementation, actual-water/field evidence or qualification. Original E33/E39/E52/59 bodies and default B1 remain literal.',material=p,initial_soil=init,initial_surface=dict(liquid=1.,ice=1.,temperature_C=0.),atmosphere_parameters=atmos,surface_contact_W_m2_K=G,soil_interface_W_m2_K=G12,time_unit_seconds=old['time_unit_seconds'],times=old['times'],surface_forcing=extra,soil_forcing=old['forcing'],soil_top_face_rule='Actual E33 heated liquid export; bare mode negative actual evaporation. Original59 fixture top face ignored, not selected.',retention=retention,required_composition='Reuse actual E33 staged packets and real heated export mass/donor, current59 opaque child, and existing E39 caloric atmosphere law through an explicitly declared read-only seam if needed. No fictitious empty bulk temperature. Bare skin is a massless interface, not thermal inventory.',required_state='Atomic full surface+59 trial/commit and complete native frame; immutable whole-volume origins and true exterior cumulative mass/energy, no partial cell/surface publication or origin reset.',required_negative_controls=['Real late phase/soil refusal after successful other child, no candidate/ledger and exact full accepted native before bytes','Genuine strict coupled iteration refusal, direct retry, complete cold continuation through heated-empty and bare regimes','Unknown active precip/vapor/atmosphere donors and malformed native targets refused'],budgets=dict(local_mass_kg_m2=1e-12,global_mass_kg_m2=1e-12,local_energy_J_m2=1e-5,global_energy_J_m2=1e-5,interface_energy_subbudget_fraction=1/64,no_residual_repair=True),selection=dict(local_first=['O0','O2'],native_only_after_independent_local=['Windows O0','Windows O2','Ubuntu O0','Ubuntu O2'],original_model_periods=0),excluded_scopes=['Pressure-driven frozen hydraulic feedback','General crop/pond/reaction or other unknown active energy','Historical field calibration/equivalence'],implemented=False,qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
result=dict(status='PROSPECTIVE_SIMULTANEOUS_SURFACE_AND_TWO_FROZEN_SOIL_ROOT_FEASIBILITY_ONLY',actual_baseline=BASE,working_precision_decimal_digits=100,steps=rows,Fortran_producer_executed=False,implemented=False,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
for name,value in [('PROSPECTIVE_SURFACE_FROZEN_ENERGY_CONTRACT_V1.json',contract),('PROSPECTIVE_SURFACE_FROZEN_MATHEMATICAL_FEASIBILITY_V1.json',result)]:(W/name).write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps(dict(status=result['status'],regimes=[r['regime']for r in rows],surface_temperature_C=[r['surface_temperature_used_C']for r in rows],soil_temperature_C=[r['soil_temperature_C']for r in rows],qualified=False),indent=2))
