"""Independent exact inventory, upwind transport and prescribed original heat amounts."""
import math,struct
from fractions import Fraction as F
from tests.nomacro_science96.read_actual96 import packet as closed_packet,result as base_result,EL,ML,TL,CW,CG

def packet(raw):
 assert len(raw)>=72,'HEAT101_REQUEST_TRUNCATED';magic,n,index,kind=struct.unpack_from('<4q',raw);assert magic==10101 and n>=2 and kind in [0,1,2] and len(raw)==32+8*(9*n+1)+40,'HEAT101_REQUEST_SHAPE'
 base=struct.pack('<4q',9601,n,index,min(kind,1))+raw[32:-40];_,_,_,v,loc=closed_packet(base)
 heat0,heat1,rate,a,b=struct.unpack_from('<3d2q',raw,len(raw)-40);assert all(math.isfinite(x) for x in [heat0,heat1,rate]) and a in [0,1] and b in [0,1]
 v.update(heat=[F(heat0),F(heat1)],raw_rate=F(rate),heat_available=[bool(a),bool(b)]);loc.update(heat=len(raw)-40,raw_rate=len(raw)-24,heat_available=len(raw)-16)
 return n,index,kind,v,loc

def result(raw,n,index,kind):
 if kind!=2:return base_result(raw,n,index,kind)
 assert len(raw)==64 and struct.unpack('<8q',raw)==(9602,n,index,2,5,0,0,0),'MISSING_HEAT_REFUSAL_PROMOTED';return struct.unpack('<8q',raw),None,{}

def capacity(v,k):return [s+CW*w+CG*(p-w) for s,p,w in zip(v['solid'],v['porosity'],v[k])]
def fluxes(v,temp):
 n=len(v['dz']);qc=[v['heat'][0]]+[v['g'][i]*(temp[i]-temp[i+1]) for i in range(n-1)]+[-v['heat'][1]]
 def carried(volume,cp):return [F(0)]+[cp*volume[i]*(temp[i-1] if volume[i]>=0 else temp[i]) for i in range(1,n)]+[F(0)]
 return qc,carried(v['water'],CW),carried(v['gas'],CG)
def reference(v):
 n=len(v['dz']);c0,c1=capacity(v,'water0'),capacity(v,'water1');a=[F(0)]*n;b=[v['dz'][i]*c1[i] for i in range(n)];c=[F(0)]*n;rhs=[v['dz'][i]*c0[i]*v['T0'][i] for i in range(n)]
 rhs[0]+=v['heat'][0];rhs[-1]+=v['heat'][1]
 for i,g in enumerate(v['g']):b[i]+=g;b[i+1]+=g;c[i]-=g;a[i+1]-=g
 for cp,face in [(CW,v['water']),(CG,v['gas'])]:
  for j in range(1,n):
   amount=cp*face[j]
   if amount>=0:b[j-1]+=amount;a[j]-=amount
   else:c[j-1]+=amount;b[j]-=amount
 for i in range(1,n):assert b[i-1]>0,'REFERENCE_PIVOT';f=a[i]/b[i-1];b[i]-=f*c[i-1];rhs[i]-=f*rhs[i-1]
 assert b[-1]>0;temp=[F(0)]*n;temp[-1]=rhs[-1]/b[-1]
 for i in range(n-2,-1,-1):assert b[i]>0;temp[i]=(rhs[i]-c[i]*temp[i+1])/b[i]
 return temp
def audit(request,raw):
 n,index,kind,v,_=packet(request);header,r,_=result(raw,n,index,kind);assert all(x>0 for x in v['dz']) and all(x>=0 for x in v['g']+v['solid']),'MATERIAL_DOMAIN'
 assert all(F(0)<=w<=p<=1 for name in ['water0','water1'] for w,p in zip(v[name],v['porosity'])),'WATER_DOMAIN'
 assert v['water'][0]==v['water'][-1]==v['gas'][0]==v['gas'][-1]==0 and v['gas']==[-x for x in v['water']],'DECLARED_FIXED_PORE_GAS_AND_CLOSED_PORTS'
 mass=[v['dz'][i]*(v['water1'][i]-v['water0'][i])-(v['water'][i]-v['water'][i+1]) for i in range(n)];maximum_mass=max(map(abs,mass))*10
 if kind==1:assert maximum_mass>ML,'NOT_A_REAL_STRICT_WATER_NEGATIVE';return dict(id=index,kind=kind,status='ORIGINAL_E08_WATER_GUARD_REFUSAL_PRESERVED',actual_E08_status=header[4],maximum_water_residual_kg_m2=float(maximum_mass),produced=False,complete_soil_energy=False)
 assert maximum_mass<=ML,'STRICT_LOCAL_WATER'
 if kind==2:
  assert not all(v['heat_available']),'NOT_REAL_MISSING_HEAT_INPUT';return dict(id=index,kind=kind,status='ORIGINAL_E08_REAL_MISSING_HEAT_REFUSAL_PRESERVED',actual_E08_status=5,produced=False,complete_soil_energy=False)
 assert all(v['heat_available']),'UNAVAILABLE_PRESCRIBED_HEAT_PROMOTED'
 temp=r['T1'];assert all(x>=0 for x in temp),'WARM_DOMAIN';c0,c1=capacity(v,'water0'),capacity(v,'water1');du=[v['dz'][i]*(c1[i]*temp[i]-c0[i]*v['T0'][i]) for i in range(n)];qc,qw,qg=fluxes(v,temp)
 ext=[sum(q[i]-q[i+1] for q in [qc,qw,qg]) for i in range(n)];res=[x-y for x,y in zip(du,ext)];assert max(map(abs,res))<=EL and abs(sum(du)-sum(v['heat']))<=EL,'INDEPENDENT_EVERY_CELL_OR_COLUMN_ENERGY'
 exact=reference(v);temp_error=max(abs(x-y) for x,y in zip(temp,exact));assert temp_error<=TL,'RATIONAL_REFERENCE_TEMPERATURE'
 assert max(abs(x-y) for name,expected in [('storage',du),('external',ext),('residual',res),('conductive',qc),('water',qw),('gas',qg)] for x,y in zip(r[name],expected))<=EL,'FORGED_PRODUCER_BOOK_OR_FLUX'
 assert max(abs(r['global'][0]-sum(du)),abs(r['global'][1]-sum(v['heat'])),abs(r['global'][2]-sum(res)))<=EL,'FALSE_EXTERIOR_OR_GLOBAL_BOOK'
 midpoint=[v['dz'][i]*(c0[i]+c1[i])/2*(temp[i]-v['T0'][i]) for i in range(n)]
 return dict(id=index,kind=kind,status='UNCHANGED_E08_ACTUAL_WATER_AND_PRESCRIBED_HEAT_FULL_DECLARED_SENSIBLE_ENERGY_PASS',nodes=n,actual_E08_status=0,produced=True,complete_soil_energy=True,full_SWAP_energy_complete=False,maximum_water_residual_kg_m2=float(maximum_mass),maximum_independent_cell_energy_residual_J_cm2=float(max(map(abs,res))),independent_column_inventory_change_J_cm2=float(sum(du)),actual_exterior_energy_J_cm2=float(sum(v['heat'])),maximum_rational_temperature_difference_C=float(temp_error),missing_liquid_transport_residual_J_cm2=float(max(abs(du[i]-(qc[i]-qc[i+1]+qg[i]-qg[i+1])) for i in range(n))),missing_gas_transport_residual_J_cm2=float(max(abs(du[i]-(qc[i]-qc[i+1]+qw[i]-qw[i+1])) for i in range(n))),wrong_midpoint_storage_residual_J_cm2=float(max(abs(midpoint[i]-ext[i]) for i in range(n))),cells=[dict(cell=i+1,true_inventory_change_J_cm2=float(du[i]),actual_net_port_energy_J_cm2=float(ext[i]),residual_J_cm2=float(res[i])) for i in range(n)])
