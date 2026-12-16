"""Read explicit GNU semantic records and independently rebuild every energy owner.

No model/compiler execution. Monotone equilibrium graph is solved with 384
100-digit bisections, not the production piecewise caloric inverse.
"""
import copy, math, struct
from decimal import Decimal as D, localcontext
from tests.nomacro_energy13.oracle import observe

RFIELDS=dict(phase=('i',1),cp=('d',1),href=('d',1),t0=('d',1),t1=('d',1),solid=('d',1),
 m0=('d',2),m1=('d',2),face=('d',2),source_in=('d',2),source_out=('d',2),
 source_t=('d',2),boundary_t=('d',2),transfer=('d',3),conduction=('d',1),heat=('d',1),
 inventory_known=('l',2),source_t_known=('l',2),boundary_t_known=('l',2),
 solid_known=('l',1),conduction_known=('l',1),heat_known=('l',1),transfer_known=('l',1))
LFIELDS=dict(mass_residual=('d',2),phase_column=('d',1),energy_residual=('d',1),u0=('d',1),
 u1=('d',1),phase_energy_face=('d',2),net_energy=('d',1))

class Record:
 def __init__(self,body):self.body=body;self.at=0
 def one(self,kind):
  if kind=='s':
   b=self.body[self.at:self.at+128];assert len(b)==128;self.at+=128;return b.decode('ascii').rstrip()
  fmt={'d':'d','i':'i','l':'i'}[kind];size=struct.calcsize('<'+fmt)
  v=struct.unpack_from('<'+fmt,self.body,self.at)[0];self.at+=size
  if kind=='l':assert v in (0,1);return bool(v)
  if kind=='d':assert math.isfinite(v)
  return v
 def array(self,kind,rank):
  if not self.one('l'):return None
  shape=[self.one('i') for _ in range(rank)];assert all(0<=n<=1000 for n in shape)
  flat=[self.one(kind) for _ in range(math.prod(shape))]
  def nested(indices):
   if len(indices)==rank:return flat[sum(n*math.prod(shape[:j]) for j,n in enumerate(indices))]
   return [nested(indices+[n]) for n in range(shape[len(indices)])]
  return nested([])
 def ledger(self):
  r={k:self.one(t) for k,t in [('status','i'),('evaluated','l'),('admissible','l'),('phase_equilibrium_qualified','l'),('whole_swap_energy_qualified','l'),('water_column','d'),('dry_gas_column','d'),('energy_column','d')]}
  r.update({k:self.array(*t) for k,t in LFIELDS.items()});return r
 def request(self):
  r={k:self.one(t) for k,t in [('tref','d'),('tmin','d'),('tmax','d'),('properties_available','l'),('conduction_role','i'),('solid_role','i'),('phase_owner','s'),('conduction_owner','s')]}
  r.update({k:self.array(*t) for k,t in RFIELDS.items()});return r
 def phase(self):
  r={k:self.one(t) for k,t in [('status','i'),('evaluated','l'),('candidate_available','l'),('soil_freezing_curve_qualified','l'),('whole_swap_energy_qualified','l')]}
  r['candidate']=[self.one('d') for _ in range(3)];r['ledger']=self.ledger();return r
 def result(self):
  r={k:self.one(t) for k,t in [('status','i'),('parent_status','i'),('completed_stages','i'),('candidate_available','l'),('export_available','l')]}
  r['candidate']=[self.one('d') for _ in range(3)];r['temperature_available']=self.one('l')
  for k in ['mixed','after_sublimation','heated']:r[k]=[self.one('d') for _ in range(3)]
  for k in ['liquid_export','liquid_export_t','vapor_export','vapor_export_t','full_mass_residual','full_energy_residual','allocated_sublimation_heat','remaining_heat','mix_reference_mass','mix_reference_heat']:r[k]=self.one('d')
  for k in ['mix','sublimation','drain']:r[k+'_request']=self.request()
  for k in ['mix','sublimation','drain']:r[k+'_ledger']=self.ledger()
  for k in ['mix_inverse','thermal_inverse']:r[k]=self.phase()
  assert self.at==len(self.body);return r

def ex(v):return D.from_float(float(v))
def inventory(s,cp):
 l,i,t=map(ex,s);return l*4180*t+i*(-333580+ex(cp)*t)
def graph(mass,energy,cp,tmin,tmax):
 def point(x):
  l=mass*min(D(1),max(D(0),x));i=mass-l
  t=-x*ex(tmin) if x<0 else (x-1)*ex(tmax) if x>1 else D(0)
  return [l,i,t],l*4180*t+i*(-333580+ex(cp)*t)
 lo,hi=D(-1),D(2);assert point(lo)[1]<=energy<=point(hi)[1]
 for _ in range(384):
  mid=(lo+hi)/2
  if point(mid)[1]<energy:lo=mid
  else:hi=mid
 return point((lo+hi)/2)[0]
def near(actual,wanted):
 # Publication is binary64; a few ulps for rounded input/stage ownership.
 for a,b in zip(actual,wanted):
  if abs(b)<D('1e-85'):b=D(0)
  assert abs(ex(a)-b)<=ex(8*math.ulp(float(b)))+D('1e-85'),(a,str(b))
def flatten(x):
 if not isinstance(x,list):return [x]
 if not x:return []
 if not isinstance(x[0],list):return x
 return [x[i][j] for j in range(len(x[0])) for i in range(len(x))]

def qualify(case,r):
 c=case['input'];assert r['status']==case['status'],(case['name'],r['status'],case['status'])
 assert r['candidate_available']==r['export_available']==(r['status']==0)
 if r['status']:
  assert r['candidate']==[0.,0.,0.] and not r['temperature_available']
  assert all(r[k]==0 for k in ['liquid_export','liquid_export_t','vapor_export','vapor_export_t','full_mass_residual','full_energy_residual'])
 parent=[]
 with localcontext() as ctx:
  ctx.prec=100
  # Every actually evaluated parent, including one preceding a later refusal.
  for name in ['mix','sublimation','drain']:
   ledger=r[name+'_ledger']
   assert not ledger['phase_equilibrium_qualified'] and not ledger['whole_swap_energy_qualified']
   if not ledger['evaluated']:continue
   q=r[name+'_request'];assert q['phase']==[1,2,3] and q['cp']==[4180.,1819.,float(c['cp'])] and q['href']==[0.,2501000.,-333580.]
   observed=observe(q)
   for k in LFIELDS:
    actual=flatten(ledger[k]);wanted=list(map(D,observed[k]));assert len(actual)==len(wanted)
    for a,b in zip(actual,wanted):assert abs(ex(a)-b)<=ex(math.ulp(a))/2+D('1e-20'),(case['name'],name,k,a,str(b))
   assert abs(ex(ledger['water_column'])-D(observed['columns'][0]))<D('1e-20')
   assert abs(ex(ledger['energy_column'])-D(observed['columns'][2]))<D('1e-20')
   if ledger['admissible']:
    assert max(map(abs,map(D,observed['mass_residual'])))<=D('1e-12')
    assert max(map(abs,map(D,observed['energy_residual'])))<=D('1e-5')
   parent.append(dict(stage=name,independent=observed,admissible=ledger['admissible']))
  if r['status']:return dict(name=case['name'],status=r['status'],completed_stages=r['completed_stages'],parents=parent)
  assert r['completed_stages']==4
  cp=c['cp'];prior=[c['liquid'],c['ice'],c['t']];mass=ex(c['liquid'])+ex(c['ice'])+ex(c['snow'])+ex(c['rain'])
  incoming=(ex(c['snow'])*(-333580+ex(cp)*ex(c['snow_t'])) if float(c['snow']) else D(0))+(ex(c['rain'])*4180*ex(c['rain_t']) if float(c['rain']) else D(0))
  target=inventory(prior,cp)+incoming
  if mass:
   assert r['mix_inverse']['status']==0 and r['mix_inverse']['candidate_available']
   assert abs(ex(r['mix_reference_mass'])-mass)<=D('1e-12') and abs(ex(r['mix_reference_heat'])-target)<=D('1e-5')
   near(r['mixed'],graph(ex(r['mix_reference_mass']),ex(r['mix_reference_heat']),cp,c['tmin'],c['tmax']))
   assert r['mix_inverse']['candidate']==r['mixed']
  else:assert r['mixed']==[0.,0.,0.] and not r['mix_inverse']['candidate_available']
  mix=r['mixed'];sub=r['after_sublimation'];near(sub,[ex(mix[0]),ex(mix[1])-ex(c['subl']),ex(mix[2])])
  vaporh=2501000+1819*ex(mix[2]);needed=ex(c['subl'])*(vaporh+333580-ex(cp)*ex(mix[2]))
  assert abs(ex(r['allocated_sublimation_heat'])-needed)<=D('1e-5')
  assert abs(ex(r['remaining_heat'])+ex(r['allocated_sublimation_heat'])-ex(c['heat']))<=D('1e-5')
  mleft=ex(sub[0])+ex(sub[1])
  if mleft:
   near(r['heated'],graph(mleft,inventory(sub,cp)+ex(r['remaining_heat']),cp,c['tmin'],c['tmax']))
   assert r['thermal_inverse']['status']==0 and r['thermal_inverse']['candidate']==r['heated']
  else:assert r['heated']==[0.,0.,0.] and r['remaining_heat']==0 and not r['thermal_inverse']['candidate_available']
  hot=r['heated'];drain=max(D(0),ex(hot[0])-ex(c['retention'])*ex(hot[1]));assert abs(ex(r['liquid_export'])-drain)<=D('1e-12')
  candidate=r['candidate'];near(candidate[:2],[ex(hot[0])-ex(r['liquid_export']),ex(hot[1])])
  assert r['temperature_available']==(candidate[0]>0 or candidate[1]>0)
  assert candidate[2]==(hot[2] if r['temperature_available'] else 0)
  assert r['vapor_export']==float(c['subl']) and r['vapor_export_t']==mix[2] and r['liquid_export_t']==hot[2]
  fullmass=ex(candidate[0])+ex(candidate[1])+ex(r['vapor_export'])+ex(r['liquid_export'])-mass
  fullenergy=inventory(candidate,cp)-inventory(prior,cp)-incoming-ex(c['heat'])+ex(r['vapor_export'])*vaporh+ex(r['liquid_export'])*4180*ex(hot[2])
  assert abs(fullmass)<=D('1e-12') and abs(fullenergy)<=D('1e-5')
  assert abs(ex(r['full_mass_residual'])-fullmass)<D('1e-20') and abs(ex(r['full_energy_residual'])-fullenergy)<D('1e-20')
  # Parent virtual/thermal ledgers also reconstruct their actual rounded inputs.
  for name,start,q in [('mix_inverse',[r['mix_reference_mass'],0.,0.],r['mix_reference_heat']),('thermal_inverse',sub,r['remaining_heat'])]:
   v=r[name]
   if not v['candidate_available']:continue
   pe=inventory(v['candidate'],cp)-inventory(start,cp)-ex(q)
   assert abs(pe)<=D('1e-5') and abs(ex(v['ledger']['energy_column'])-pe)<D('1e-20')
  return dict(name=case['name'],status=0,actual_candidate=candidate,actual_liquid_export=r['liquid_export'],actual_liquid_export_temperature=hot[2],actual_vapor_export_temperature=mix[2],independent_full_mass_residual_kg_m2=str(fullmass),independent_full_energy_residual_J_m2=str(fullenergy),parents=parent,monotone_graph_bisections_per_inverse=384)
