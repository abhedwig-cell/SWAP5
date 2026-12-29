"""Prospective independent100-digit surface/atmosphere/water/ice/dry-gas simultaneous-root equations, no producer/owner executed.
Derived from retained prospective physical equations; actual contract/properties
are inputs, rather than stored prospective output temperatures.
"""
import mpmath as mp
from tests.nomacro_science62.physics import stock as stock62,parts as parts62
def ideal_sequence(contract,case):
 mp.mp.dps=100
 p=case['material'][0];init=case['initial_soil'];ncells=case['cells'];assert ncells==len(case['material'])
 old=dict(times=contract['times'],forcing=case['soil_forcing'],time_unit_seconds=contract['time_unit_seconds'])
 def d(x):
  if isinstance(x,float):
   n,k=x.as_integer_ratio();return mp.mpf(n)/k
  return mp.mpf(x)
 def text(x):return mp.nstr(x,85)
 def partition(mass,t,j):
  pp=case['material'][j];theta=d(mass)/(d(pp['rho'])*d(pp['dz']));l,i,total,gas,dl,threshold=parts62(pp,theta,t);return l,i,total
 def stock(mass,t,j):
  pp=case['material'][j];theta=d(mass)/(d(pp['rho'])*d(pp['dz']));return stock62(pp,theta,t)[0]
 def gas_stock(mass,j):
  pp=case['material'][j];return d(pp['rho_g'])*d(pp['dz'])*(d(pp['theta_s'])-d(mass)/(d(pp['rho'])*d(pp['dz'])))
 def gas_net(newmass,ts):
  result=[]
  for j in range(ncells):
   delta=gas_stock(newmass[j],j)-gas_stock(mass[j],j);assert gas_stock(newmass[j],j)>=0
   result.append(d(case['material'][j]['gas_cp'])*(max(delta,d(0))*d(contract['gas_model']['reservoir_temperature_C'])-max(-delta,d(0))*ts[j]))
  return result
 def water_phase(mass,h):
  assert mass>0
  if h < -d(p['latent'])*mass:return d(0),mass,(h+d(p['latent'])*mass)/(mass*d(p['ice_cp']))
  if h<=0:
   ice=-h/d(p['latent']);return mass-ice,ice,d(0)
  return mass,d(0),h/(mass*d(p['water_cp']))
 def surface_stock(s):
  l,i,t=s;return l*d(p['water_cp'])*t+i*(d(p['ice_cp'])*t-d(p['latent']))
 def hv(t):return d(2501000)+d(1819)*t
 atmos=contract['atmosphere_parameters'];extra=contract['surface_forcing'];G=contract['surface_conductance_W_m2_K'];conductance=case['interior_conductance_W_m2_K'];retention=contract['retention']

 mass=list(map(d,init['total_water_kg_m2']));tsoil=list(map(d,init['temperature_C']));surface=[d(contract['initial_surface'][k])for k in('liquid','ice','temperature_C')]
 origins=[stock(mass[j],tsoil[j],j)for j in range(ncells)];soil_cumulative=[d(0)]*ncells;global_origin=sum(origins)+surface_stock(surface);global_Morigin=sum(partition(mass[j],tsoil[j],j)[2]for j in range(ncells))+sum(surface[:2]);global_ext=d(0);global_Mext=d(0);global_Gorigin=sum(gas_stock(mass[j],j)for j in range(ncells));global_Gext=d(0);prior=d(init['time']);rows=[]
 for step,(time,soil,f)in enumerate(zip(old['times'],old['forcing'],extra),1):
  dt=(d(time)-prior)*d(old['time_unit_seconds']);bare=sum(surface[:2])==0 and f['rain']==f['snow']==0
  Hbefore=surface_stock(surface);incoming=d(f['rain'])*d(p['water_cp'])*d(f['rain_T'])+d(f['snow'])*(-d(p['latent'])+d(p['ice_cp'])*d(f['snow_T']))
  mixed_mass=sum(surface[:2])+d(f['rain'])+d(f['snow']);mixed_H=Hbefore+incoming
  if not bare:
   mixed=water_phase(mixed_mass,mixed_H);assert d(f['sublimation'])<=mixed[1];m_after=mixed_mass-d(f['sublimation'])
  def atmosphere(t):return d(f['shortwave'])*(1-d(atmos['albedo']))+d(atmos['emissivity'])*d(f['longwave_down'])-d(atmos['emissivity'])*d(atmos['sigma_W_m2_K4'])*dt*(t+mp.mpf('273.15'))**4+d(atmos['air_contact_J_m2_K'])*(d(f['air_T'])-t)
  def evaluate(x,*ts):
   t1=ts[0]
   if bare:used=x;q=-d(f['evaporation']);heated=[d(0),d(0),d(0)]
   else:
    heated=water_phase(m_after,x);used=heated[2];q=max(heated[0]-d(retention)*heated[1],d(0))
   contact=d(G)*dt*(used-t1);cp=d(p['water_cp']);faces=[q,*map(d,soil['face'][1:])];assert len(faces)==ncells+1
   adv=[]
   for face,amount in enumerate(faces):
    donor=(used if amount>0 else ts[0])if face==0 else(ts[-1]if amount>0 else d(soil['bottom_T']))if face==ncells else(ts[face-1]if amount>0 else ts[face])
    adv.append(amount*cp*donor)
   cond=[contact,*[d(conductance[j])*dt*(ts[j]-ts[j+1])for j in range(ncells-1)],d(0)]
   net=[d(soil['heat'][j])+adv[j]-adv[j+1]+cp*(d(soil['source_in'][j])*d(soil['source_T'][j])-d(soil['source_out'][j])*ts[j])+cond[j]-cond[j+1]for j in range(ncells)]
   newmass=[mass[j]+faces[j]-faces[j+1]+d(soil['source_in'][j])-d(soil['source_out'][j])for j in range(ncells)]
   gnet=gas_net(newmass,ts);net=[net[j]+gnet[j]for j in range(ncells)]
   if bare:r0=atmosphere(used)-contact-d(f['evaporation'])*(hv(used)-cp*t1)
   else:r0=x-Hbefore-incoming-atmosphere(used)+contact+d(f['sublimation'])*hv(mixed[2])
   res=[r0,*[stock(newmass[j],ts[j],j)-origins[j]-soil_cumulative[j]-net[j]for j in range(ncells)]]
   return res,used,q,contact,cond,net,newmass,heated,adv
  xguess=d(5)if bare else mixed_H+atmosphere(d(0))-d(f['sublimation'])*hv(mixed[2])
  guess=[]
  for j in range(ncells):
   lo,hi=d(p['tmin']),d(p['tmax'])
   # With fixed surface unknown xguess and fixed face signs, the
   # local heat/advective/conductive/gas net is affine in this cell T.
   # Evaluate actual full packets at both endpoints once, then avoid
   # recomputing every other cell's phase law at each scalar bracket.
   low_vector=list(tsoil);low_vector[j]=lo
   high_vector=list(tsoil);high_vector[j]=hi
   low_result=evaluate(xguess,*low_vector);high_result=evaluate(xguess,*high_vector)
   fixed_mass=low_result[6][j];assert fixed_mass==high_result[6][j]
   anchor=lo;net_low=low_result[5][j];slope=(high_result[5][j]-net_low)/(hi-lo)
   def scalar(t):return stock(fixed_mass,t,j)-origins[j]-soil_cumulative[j]-net_low-slope*(t-anchor)
   midpoint=(lo+hi)/2;mid_vector=list(tsoil);mid_vector[j]=midpoint
   assert abs(scalar(midpoint)-evaluate(xguess,*mid_vector)[0][j+1])<mp.mpf('1e-80')
   assert scalar(lo)<0<scalar(hi)
   for _ in range(280):
    mid=(lo+hi)/2
    if scalar(mid)<0:lo=mid
    else:hi=mid
   guess.append((lo+hi)/2)
  def residual(*x):return tuple(evaluate(*x)[0])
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
  exterior=atmosphere(used)+incoming-d(f['sublimation'])*(hv(mixed[2])if not bare else 0)-d(f['evaporation'])*hv(used)+sum(d(soil['heat'][j])+d(p['water_cp'])*(d(soil['source_in'][j])*d(soil['source_T'][j])-d(soil['source_out'][j])*answer[j+1])for j in range(ncells))-adv[ncells]
  externalM=d(f['rain'])+d(f['snow'])-d(f['sublimation'])-d(f['evaporation'])-d(soil['face'][ncells])+sum(map(d,soil['source_in']))-sum(map(d,soil['source_out']))
  exterior+=sum(gas_net(newmass,answer[1:]));gas_delta=[gas_stock(newmass[j],j)-gas_stock(mass[j],j)for j in range(ncells)];global_Gext+=sum(gas_delta)
  gres=sum(gas_stock(newmass[j],j)for j in range(ncells))-global_Gorigin-global_Gext;assert abs(gres)<mp.mpf('1e-60')
  global_ext+=exterior;global_Mext+=externalM;soil_cumulative=[soil_cumulative[j]+net[j]for j in range(ncells)]
  ge=sum(stock(newmass[j],answer[j+1],j)for j in range(ncells))+surface_stock(after)-global_origin-global_ext
  gm=sum(partition(newmass[j],answer[j+1],j)[2]for j in range(ncells))+sum(after[:2])-global_Morigin-global_Mext
  assert abs(ge)<mp.mpf('1e-60')and abs(gm)<mp.mpf('1e-12')
  rows.append(dict(gas_exterior_energy_increment_J_m2=text(sum(gas_net(newmass,answer[1:]))),physical_global_gas_mass_residual_kg_m2=text(gres),gas_mass_kg_m2=[text(gas_stock(newmass[j],j))for j in range(ncells)],step=step,time=time,regime='BARE_EMPTY'if bare else'PHASE_TO_EMPTY'if sum(after[:2])==0 else'PHASE_COEXISTENCE'if after[0]>0 and after[1]>0 else'PHASE_COLD_ICE',surface_temperature_used_C=text(used),surface_after_liquid_ice_T=list(map(text,after)),actual_liquid_interface_kg_m2=text(q),contact_into_soil_J_m2=text(contact),soil_temperature_C=list(map(text,answer[1:])),soil_total_water_kg_m2=list(map(text,newmass)),soil_ice_kg_m2=[text(partition(newmass[j],answer[j+1],j)[1])for j in range(ncells)],true_exterior_energy_increment_J_m2=text(exterior),physical_global_energy_residual_J_m2=text(ge),physical_global_mass_residual_kg_m2=text(gm),local_residuals_J_m2=list(map(text,rr))))
  surface=after;mass=newmass;tsoil=answer[1:];prior=d(time)
 assert [r['regime']for r in rows]==['PHASE_COEXISTENCE','PHASE_TO_EMPTY','BARE_EMPTY','BARE_EMPTY','PHASE_COLD_ICE']
 return rows
