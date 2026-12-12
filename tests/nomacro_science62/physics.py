"""Independent 100-digit soil water/ice/dry-gas equations, no producer calls."""
import mpmath as mp
def d(x):
 if isinstance(x,float):
  a,b=x.as_integer_ratio();return mp.mpf(a)/b
 return mp.mpf(x)
def text(x):return mp.nstr(x,85)
def parts(p,theta,t):
 tr,ts,a,n,m=map(lambda k:d(p[k]),('theta_r','theta_s','alpha','n','m'));theta=d(theta);assert tr<theta<=ts
 if theta==ts:
  assert p['saturated_reference_known']and p['saturated_reference_psi_m']==0;psi0=d(0)
 else:psi0=d(float(-(((theta-tr)/(ts-tr))**(-1/m)-1)**(1/n)/a))
 ret=lambda psi:tr+(ts-tr)*(1+(-a*psi)**n)**(-m)
 threshold=d(p['g'])*d(p['tm'])*psi0/d(p['latent']);psi=psi0
 if t<threshold:psi+=d(p['latent'])/(d(p['g'])*(d(p['tm'])+threshold))*(t-threshold)
 scale=d(p['rho'])*d(p['dz']);l=scale*ret(psi);total=scale*ret(psi0);ice=total-l;gas=d(p['rho_g'])*d(p['dz'])*(ts-theta);dl=d(0)
 if t<threshold:
  z=-a*psi;dl=scale*(ts-tr)*m*n*a*z**(n-1)*(1+z**n)**(-m-1)*d(p['latent'])/(d(p['g'])*(d(p['tm'])+threshold))
 return l,ice,total,gas,dl,threshold
def stock(p,theta,t):
 l,i,total,gas,dl,threshold=parts(p,theta,t);cw,ci,cg,L,bg=map(lambda k:d(p[k]),('water_cp','ice_cp','gas_cp','latent','background_capacity'))
 u=bg*t+l*cw*t+i*(ci*t-L)+gas*cg*t;du=bg+l*cw+i*ci+gas*cg+dl*((cw-ci)*t+L)
 return u,du,l,i,gas,total
def matrix(case,f):
 n=case['cells'];p=case['material'];diag=[d(0)]*n;lo=[d(0)]*(n-1);hi=[d(0)]*(n-1)
 for species,cpkey in [('water','water_cp'),('gas','gas_cp')]:
  faces=list(map(d,f[species+'_face']));cp=d(p[0][cpkey]);assert all(d(x[cpkey])==cp for x in p)
  for j in range(n):
   diag[j]+=cp*(max(-faces[j],0)+max(faces[j+1],0)+d(f[species+'_out'][j]))
  for j in range(n-1):
   if faces[j+1]>0:lo[j]-=cp*faces[j+1]
   else:hi[j]+=cp*faces[j+1]
 for j,value in enumerate(f['integrated_conductance']):
  k=d(value);assert k>=0;diag[j]+=k;diag[j+1]+=k;lo[j]-=k;hi[j]-=k
 diag[0]+=d(f['boundary_contact'][0]);diag[-1]+=d(f['boundary_contact'][1]);return diag,lo,hi
def packets(case,f,t):
 n=case['cells'];p=case['material'];net=list(map(d,f['heat']));adv={};source={}
 for species,cpkey in [('water','water_cp'),('gas','gas_cp')]:
  cp=d(p[0][cpkey]);aa=[];ss=[]
  for k,value in enumerate(f[species+'_face']):
   q=d(value)
   if k==0:
    if q>0:assert f[species+'_boundary_known'][0];donor=d(f[species+'_boundary_T'][0])
    else:donor=t[0]
   elif k==n:
    if q<0:assert f[species+'_boundary_known'][1];donor=d(f[species+'_boundary_T'][1])
    else:donor=t[-1]
   else:donor=t[k-1]if q>0 else t[k]
   aa.append(q*cp*donor)
  for j in range(n):
   si=d(f[species+'_in'][j]);so=d(f[species+'_out'][j])
   if si>0:assert f[species+'_source_known'][j]
   ss.append(cp*(si*d(f[species+'_source_T'][j])-so*t[j]));net[j]+=aa[j]-aa[j+1]+ss[j]
  adv[species]=aa;source[species]=ss
 k=list(map(d,f['integrated_conductance']));assert len(k)==n-1
 conduction=[d(f['boundary_heat'][0])+d(f['boundary_contact'][0])*(d(f['boundary_contact_T'][0])-t[0]),*[k[j]*(t[j]-t[j+1])for j in range(n-1)],-d(f['boundary_heat'][1])-d(f['boundary_contact'][1])*(d(f['boundary_contact_T'][1])-t[-1])]
 for j in range(n):net[j]+=conduction[j]-conduction[j+1]
 exterior=sum(map(d,f['heat']))+conduction[0]-conduction[-1]+sum(adv[s][0]-adv[s][-1]+sum(source[s])for s in ['water','gas'])
 return net,exterior,adv,source,conduction
def tridiagonal(diag,lo,hi,rhs):
 b=list(diag);r=list(rhs)
 for i in range(1,len(b)):
  factor=lo[i-1]/b[i-1];b[i]-=factor*hi[i-1];r[i]-=factor*r[i-1]
 x=[d(0)]*len(b);x[-1]=r[-1]/b[-1]
 for i in range(len(b)-2,-1,-1):x[i]=(r[i]-hi[i]*x[i+1])/b[i]
 return x
def ideal_sequence(case):
 mp.mp.dps=100;n=case['cells'];p=case['material'];oldtheta=case['initial']['theta'];t=list(map(d,case['initial']['temperature']));initial=[stock(p[j],oldtheta[j],t[j])for j in range(n)];orig=[v[0]for v in initial];waterorigin=sum(v[5]for v in initial);gasorigin=sum(v[4]for v in initial);cum=[d(0)]*n;extcum=d(0);wcum=d(0);gcum=d(0);rows=[];gas_omission=d(0)
 for f in case['forcing']:
  assert f['theta0']==oldtheta;before=[stock(p[j],oldtheta[j],t[j])for j in range(n)];base,lo,hi=matrix(case,f)
  def evaluate(tt):
   v=[stock(p[j],f['theta1'][j],tt[j])for j in range(n)];net,ext,adv,src,cond=packets(case,f,tt);r=[v[j][0]-before[j][0]-net[j]for j in range(n)];return r,v,net,ext,adv,src,cond
  for iteration in range(100):
   r,v,net,ext,adv,src,cond=evaluate(t);norm=max(map(abs,r))
   if norm<mp.mpf('1e-70'):break
   change=tridiagonal([base[j]+v[j][1]for j in range(n)],lo,hi,[-x for x in r]);fraction=d(1)
   for backtrack in range(150):
    prospective=[t[j]+fraction*change[j]for j in range(n)]
    if all(d(p[j]['tmin'])<=prospective[j]<=d(p[j]['tmax'])for j in range(n))and max(map(abs,evaluate(prospective)[0]))<norm:break
    fraction/=2
   else:raise AssertionError('Pure reference damped Newton did not decrease exact residual')
   t=prospective
  else:raise AssertionError('Pure reference root did not converge')
  r,v,net,ext,adv,src,cond=evaluate(t);assert max(map(abs,r))<mp.mpf('1e-60');extcum+=ext;cum=[cum[j]+net[j]for j in range(n)]
  mass={}
  for species,ix in [('water',5),('gas',4)]:
   face=list(map(d,f[species+'_face']));si=list(map(d,f[species+'_in']));so=list(map(d,f[species+'_out']));res=[v[j][ix]-before[j][ix]-face[j]+face[j+1]-si[j]+so[j]for j in range(n)];assert max(map(abs,res))<mp.mpf('1e-12');dm=face[0]-face[-1]+sum(si)-sum(so)
   if species=='water':wcum+=dm;globalmass=sum(x[5]for x in v)-waterorigin-wcum
   else:gcum+=dm;globalmass=sum(x[4]for x in v)-gasorigin-gcum
   assert abs(globalmass)<mp.mpf('1e-12');mass[species]=dict(local=list(map(text,res)),whole=text(globalmass))
  for j in range(n):
   missing=(v[j][4]*d(p[j]['gas_cp'])*t[j]-before[j][4]*d(p[j]['gas_cp'])*d(case['initial']['temperature'][j])if f['step']==1 else d(0))
   if f['step']==1:gas_omission=max(gas_omission,abs(missing-adv['gas'][j]+adv['gas'][j+1]-src['gas'][j]))
   assert abs(v[j][0]-orig[j]-cum[j])<mp.mpf('1e-60')
  whole=sum(x[0]for x in v)-sum(orig)-extcum;assert abs(whole)<mp.mpf('1e-60')
  rows.append(dict(step=f['step'],time=f['time'],temperature_C=list(map(text,t)),ice_kg_m2=[text(x[3])for x in v],gas_kg_m2=[text(x[4])for x in v],local_energy_residual_J_m2=list(map(text,r)),whole_energy_residual_J_m2=text(whole),true_exterior_energy_increment_J_m2=text(ext),actual_internal_conductive_packets_J_m2=list(map(text,cond[1:-1])),water_and_gas_mass_residuals_kg_m2=mass,reference_newton_iterations=iteration+1));oldtheta=f['theta1']
 return dict(cells=n,rows=rows,maximum_first_step_energy_error_if_dry_gas_inventory_and_ports_both_omitted_J_m2=text(gas_omission),role='Prospective pure equations only; no Fortran/host/application qualification')
