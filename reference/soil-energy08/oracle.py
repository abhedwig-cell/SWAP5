"""Independent 100-digit residual-operator reference for the E08 model.

This is a new physical-model reference, not a silently changed SWAP4 B1.
No production solver, assembled production matrix or production result is used.
"""
from decimal import Decimal,localcontext
import math
D=Decimal
def exact(value):return D.from_float(float(value))

def solve(case,observed_temperature=None):
 with localcontext() as context:
  context.prec=100
  if any(case.get(k,False) for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']):raise ValueError('unsupported physical domain')
  dz=list(map(exact,case['dz']));n=len(dz);ref=exact(case['reference']);cw=exact(case['water_cp']);cg=exact(case['gas_cp'])
  vectors={k:list(map(exact,case[k])) for k in ['porosity','solid','water0','water1','temperature0','conductance','water_face','gas_face','water_in','water_out','gas_in','gas_out','water_source_t','gas_source_t','water_boundary_t','gas_boundary_t','heat_into','contact','contact_t']}
  for k in ['porosity','solid','water0','water1','temperature0','water_in','water_out','gas_in','gas_out','water_source_t','gas_source_t']:assert len(vectors[k])==n
  assert len(vectors['conductance'])==n-1 and len(vectors['water_face'])==len(vectors['gas_face'])==n+1
  for k in ['water_boundary_t','gas_boundary_t','heat_into','contact','contact_t']:assert len(vectors[k])==2
  if not all(case['heat_available']):raise ValueError('unknown boundary energy')
  for i in range(2):
   if vectors['contact'][i]>0 and not case['contact_available'][i]:raise ValueError('unknown thermal reservoir')
  eps=D(2)**-52
  for i in range(n):
   assert dz[i]>0 and 0<=vectors['water0'][i]<=vectors['porosity'][i] and 0<=vectors['water1'][i]<=vectors['porosity'][i]
   assert vectors['temperature0'][i]>=0
   change=dz[i]*(vectors['water1'][i]-vectors['water0'][i]);amount=[]
   for phase in ['water','gas']:
    face=vectors[phase+'_face'];incoming=vectors[phase+'_in'];outgoing=vectors[phase+'_out']
    assert incoming[i]>=0 and outgoing[i]>=0
    observed=face[i]-face[i+1]+incoming[i]-outgoing[i];target=change if phase=='water' else -change
    scale=max(D('1e-300'),dz[i]*(vectors['water0'][i]+vectors['water1'][i]),abs(face[i])+abs(face[i+1])+incoming[i]+outgoing[i])
    if abs(target-observed)>min(D('1e-10'),D(128)*eps*scale):raise ValueError(phase+' volume imbalance')
    if incoming[i]>0 and not case[phase+'_source_available'][i]:raise ValueError('unknown '+phase+' source donor')
   for phase in ['water','gas']:
    face=vectors[phase+'_face']
    if face[0]>0 and not case[phase+'_boundary_available'][0]:raise ValueError('unknown top donor')
    if face[-1]<0 and not case[phase+'_boundary_available'][1]:raise ValueError('unknown bottom donor')
  c0=[vectors['solid'][i]+cw*vectors['water0'][i]+cg*(vectors['porosity'][i]-vectors['water0'][i]) for i in range(n)]
  c1=[vectors['solid'][i]+cw*vectors['water1'][i]+cg*(vectors['porosity'][i]-vectors['water1'][i]) for i in range(n)]
  def residual(x,ledger=False):
   r=[dz[i]*(c1[i]*x[i]-c0[i]*(vectors['temperature0'][i]-ref)) for i in range(n)]
   storage=r.copy();phase_energy={}
   conduction=[vectors['heat_into'][0],*[k*(x[i]-x[i+1]) for i,k in enumerate(vectors['conductance'])],-vectors['heat_into'][1]]
   for side,node in [(0,0),(1,n-1)]:
    k=vectors['contact'][side]
    if k:
     addition=k*(vectors['contact_t'][side]-ref-x[node]);conduction[0 if side==0 else n]+=addition if side==0 else -addition
   for i in range(n):r[i]-=conduction[i]-conduction[i+1]
   for phase,cp in [('water',cw),('gas',cg)]:
    face=vectors[phase+'_face'];boundary=vectors[phase+'_boundary_t'];energy=[]
    for j,volume in enumerate(face):
     if not volume:energy.append(D(0));continue
     if j==0:donor=boundary[0]-ref if volume>0 else x[0]
     elif j==n:donor=boundary[1]-ref if volume<0 else x[-1]
     else:donor=x[j-1] if volume>0 else x[j]
     energy.append(cp*volume*donor)
    for i in range(n):
     incoming=vectors[phase+'_in'][i];outgoing=vectors[phase+'_out'][i]
     added=cp*incoming*(vectors[phase+'_source_t'][i]-ref) if incoming else D(0)
     r[i]-=energy[i]-energy[i+1]+added-cp*outgoing*x[i]
    phase_energy[phase]=energy
   if ledger:return dict(residual=r,storage=storage,external=[u-v for u,v in zip(storage,r)],conductive=conduction,**phase_energy)
   return r
  if observed_temperature is not None:
   assert len(observed_temperature)==n
   physical=list(map(exact,observed_temperature));assert all(t>=0 for t in physical)
   detail=residual([v-ref for v in physical],True);values=detail['residual']
   stock=sum((dz[i]*(c1[i]*(physical[i]-ref)-c0[i]*(vectors['temperature0'][i]-ref)) for i in range(n)),D(0))
   return dict(cell_residual=[str(v) for v in values],column_residual=str(sum(values,D(0))),storage_change=str(stock),external_energy=str(stock-sum(values,D(0))),precision_digits=100,ledger={k:[str(v) for v in row] for k,row in detail.items()})
  # Three graph colours identify each local derivative independently by
  # residual evaluation; no production tridiagonal coefficients are imported.
  base=residual([D(0)]*n);probes=[residual([D(int(i%3==colour)) for i in range(n)]) for colour in range(3)]
  lower=[D(0)]*n;diag=[D(0)]*n;upper=[D(0)]*n
  for i in range(n):
   diag[i]=probes[i%3][i]-base[i]
   if i:lower[i]=probes[(i-1)%3][i]-base[i]
   if i+1<n:upper[i]=probes[(i+1)%3][i]-base[i]
  rhs=[-x for x in base]
  for i in range(1,n):
   factor=lower[i]/diag[i-1];diag[i]-=factor*upper[i-1];rhs[i]-=factor*rhs[i-1]
  x=[D(0)]*n;x[-1]=rhs[-1]/diag[-1]
  for i in reversed(range(n-1)):x[i]=(rhs[i]-upper[i]*x[i+1])/diag[i]
  answer=[v+ref for v in x]
  if any(v<0 for v in answer):raise ValueError('candidate outside liquid-only domain')
  cell=residual(x);assert max(map(abs,cell))<D('1e-75')
  return dict(temperature=[str(v) for v in answer],cell_residual=[str(v) for v in cell],column_residual=str(sum(cell,D(0))),precision_digits=100,reference='E08-REF-v1; original B1 unchanged')
