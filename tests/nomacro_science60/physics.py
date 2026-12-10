"""Pure independent100-digit simultaneous-root observer, no producer/owner executed.
Derived from retained prospective physical equations; actual contract/properties
are inputs, rather than stored prospective output temperatures.
"""
import mpmath as mp
def ideal_sequence(contract,properties):
 mp.mp.dps=100
 p=contract['material'];init=contract['initial_soil']
 old=dict(times=contract['times'],forcing=contract['soil_forcing'],time_unit_seconds=contract['time_unit_seconds'])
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
 atmos=contract['atmosphere_parameters'];extra=contract['surface_forcing'];G=properties['surface_conductance'];G12=properties['soil_conductance'];retention=properties['retention']
 
 mass=list(map(d,init['total_water_kg_m2']));tsoil=list(map(d,init['temperature_C']));surface=[d(contract['initial_surface'][k])for k in('liquid','ice','temperature_C')]
 origins=[stock(mass[j],tsoil[j])for j in range(2)];soil_cumulative=[d(0),d(0)];global_origin=sum(origins)+surface_stock(surface);global_Morigin=sum(partition(mass[j],tsoil[j])[2]for j in range(2))+sum(surface[:2]);global_ext=d(0);global_Mext=d(0);prior=d(init['time']);rows=[]
 for step,(time,soil,f)in enumerate(zip(old['times'],old['forcing'],extra),1):
  dt=(d(time)-prior)*d(old['time_unit_seconds']);bare=sum(surface[:2])==0 and f['rain']==f['snow']==0
  Hbefore=surface_stock(surface);incoming=d(f['rain'])*d(p['water_cp'])*d(f['rain_T'])+d(f['snow'])*(-d(p['latent'])+d(p['ice_cp'])*d(f['snow_T']))
  mixed_mass=sum(surface[:2])+d(f['rain'])+d(f['snow']);mixed_H=Hbefore+incoming
  if not bare:
   mixed=water_phase(mixed_mass,mixed_H);assert d(f['sublimation'])<=mixed[1];m_after=mixed_mass-d(f['sublimation'])
  def atmosphere(t):return d(f['shortwave'])*(1-d(atmos['albedo']))+d(atmos['emissivity'])*d(f['longwave_down'])-d(atmos['emissivity'])*d(atmos['sigma_W_m2_K4'])*dt*(t+mp.mpf('273.15'))**4+d(atmos['air_contact_J_m2_K'])*(d(f['air_T'])-t)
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
 return rows
