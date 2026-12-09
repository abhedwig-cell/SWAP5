"""Independent 100-digit residual/dense-matrix and monotone joint graph checks."""
import copy,importlib.util,math,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import read_result
spec=importlib.util.spec_from_file_location('literal_E08_reference',ROOT/'reference/soil-energy08/oracle.py')
E08=importlib.util.module_from_spec(spec);spec.loader.exec_module(E08)
EX=lambda v:D.from_float(float(v));SCALE=D(10000);MASS=D('1e-12');LIMIT=D('1e-5')

def request(lines):
 h=next(lines).split();assert len(h)==4;n=int(h[0]);assert n==3
 c=dict(reference=float(h[1]),water_cp=float(h[2]),gas_cp=float(h[3]))
 def values(size):
  v=list(map(float,next(lines).split()));assert len(v)==size and not any(math.isinf(x) for x in v);return v
 for key in ['dz','porosity','solid','water0','water1','temperature0']:c[key]=values(n)
 c['conductance']=values(n-1)
 for key in ['water_face','gas_face']:c[key]=values(n+1)
 for key in ['water_in','water_out','gas_in','gas_out','water_source_t','gas_source_t']:c[key]=values(n)
 c['water_source_available']=[];c['gas_source_available']=[]
 for _ in range(n):
  f=next(lines).split();assert len(f)==2 and all(x in ['0','1'] for x in f)
  c['water_source_available'].append(f[0]=='1');c['gas_source_available'].append(f[1]=='1')
 for key in ['water_boundary_t','gas_boundary_t']:c[key]=values(2)
 def flags():
  f=next(lines).split();assert len(f)==2 and all(x in ['0','1'] for x in f);return [x=='1' for x in f]
 for key in ['water_boundary_available','gas_boundary_available']:c[key]=flags()
 for key in ['heat_into','contact','contact_t']:c[key]=values(2)
 for key in ['heat_available','contact_available']:c[key]=flags()
 f=next(lines).split();assert len(f)==5 and all(x in ['0','1'] for x in f)
 c.update(dict(zip(['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active'],[x=='1' for x in f])))
 return c

def same(a,b):
 if isinstance(a,dict):return set(a)==set(b) and all(same(v,b[k]) for k,v in a.items())
 if isinstance(a,list):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
 return a==b or isinstance(a,float) and isinstance(b,float) and math.isnan(a) and math.isnan(b)

def stock(c,w,t):
 return sum((EX(dz)*(EX(s)+EX(c['water_cp'])*EX(wi)+EX(c['gas_cp'])*(EX(p)-EX(wi)))*(EX(ti)-EX(c['reference']))
  for dz,s,p,wi,ti in zip(c['dz'],c['solid'],c['porosity'],w,t)),D(0))

def phase_stock(liquid,ice,t,cp):return liquid*D(4180)*t+ice*(-D(333580)+cp*t)

def exterior(c,t):
 ref=EX(c['reference']);q=sum(map(EX,c['heat_into']),D(0))
 if c['contact'][1]>0:q+=EX(c['contact'][1])*(EX(c['contact_t'][1])-EX(t[-1]))
 for phase,cp in [('water',EX(c['water_cp'])),('gas',EX(c['gas_cp']))]:
  f=c[phase+'_face'];bt=c[phase+'_boundary_t'];top=EX(bt[0] if f[0]>0 else t[0]);bottom=EX(bt[1] if f[-1]<0 else t[-1])
  q+=cp*EX(f[0])*(top-ref)-cp*EX(f[-1])*(bottom-ref)
  for i,ti in enumerate(t):
   if c[phase+'_in'][i]>0:q+=cp*EX(c[phase+'_in'][i])*(EX(c[phase+'_source_t'][i])-ref)
   q-=cp*EX(c[phase+'_out'][i])*(EX(ti)-ref)
 return q

def dense(c):
 # Probe the independently specified CV residual, then full Gaussian pivoting.
 # No assembled production matrix, Thomas coefficients or production solution.
 n=len(c['dz']);base=list(map(D,E08.solve(c,[0.]*n)['cell_residual']));columns=[]
 for j in range(n):
  probe=[0.]*n;probe[j]=1.;columns.append([v-b for v,b in zip(map(D,E08.solve(c,probe)['cell_residual']),base)])
 a=[[columns[j][i] for j in range(n)]+[-base[i]] for i in range(n)]
 for j in range(n):
  pivot=max(range(j,n),key=lambda i:abs(a[i][j]));a[j],a[pivot]=a[pivot],a[j];assert a[j][j]!=0
  for i in range(j+1,n):
   factor=a[i][j]/a[j][j]
   for k in range(j,n+1):a[i][k]-=factor*a[j][k]
 x=[D(0)]*n
 for i in reversed(range(n)):x[i]=(a[i][-1]-sum((a[i][j]*x[j] for j in range(i+1,n)),D(0)))/a[i][i]
 return x

def atmosphere(f,t):
 if not isinstance(t,D):t=EX(t)
 parts=[(1-EX(f['albedo']))*EX(f['shortwave']),EX(f['emissivity'])*EX(f['longwave']),EX(f['emissivity'])*EX(f['sigma'])*EX(f['seconds'])*(t+D('273.15'))**4,EX(f['air_contact'])*(EX(f['air_t'])-t)]
 return parts[0]+parts[1]-parts[2]+parts[3],parts

def joint_reference(c,p,f):
 # Independent dense affine soil response and full caloric graph, with
 # actual nonlinear atmospheric law. No production scalar iteration/solution.
 a=copy.deepcopy(c);a['contact_t'][0]=0.;zero=dense(a);a['contact_t'][0]=1.;one=dense(a);slope=[b-a for a,b in zip(zero,one)]
 mass=EX(p['liquid'])+EX(p['ice']);u0=phase_stock(EX(p['liquid']),EX(p['ice']),EX(p['t']),EX(p['cp']))
 def graph(y):
  if y<0:l=D(0);i=mass;t=-y*EX(p['tmin'])
  elif y<=1:l=mass*y;i=mass-l;t=D(0)
  else:l=mass;i=D(0);t=(y-1)*EX(p['tmax'])
  soil=[a+b*t for a,b in zip(zero,slope)];contact=SCALE*EX(p['k'])*(soil[0]-t);qa,parts=atmosphere(f,t)
  value=phase_stock(l,i,t,EX(p['cp']))-u0-qa-contact
  return value,l,i,t,soil,parts
 lo,hi=D(-1),D(2);assert graph(lo)[0]<=0<=graph(hi)[0]
 for _ in range(384):
  mid=(lo+hi)/2
  if graph(mid)[0]<0:lo=mid
  else:hi=mid
 value,l,i,t,soil,parts=graph((lo+hi)/2)
 return dict(liquid=str(l),ice=str(i),temperature=str(t),soil_temperature=list(map(str,soil)),actual_atmospheric_parts_J_m2=list(map(str,parts)),residual_J_m2=str(value),dense_reference_solves=2,bisection_iterations=384)

def observe(directory,cases):
 with localcontext() as ctx:
  ctx.prec=100;rows=iter((directory/'STDOUT.txt').read_text().splitlines());results=[];maximum=D(0)
  by_id={case.get('record_id',index):case for index,case in enumerate(cases,1)};assert len(by_id)==len(cases)
  for index,case in enumerate(cases,1):
   record_id=case.get('record_id',index)
   h=next(rows).split();assert len(h)==11 and h[:3]==['CASE',str(record_id),str(case['input']['mode'])]
   status,soil_calls,phase_calls,iterations,last_soil,last_phase=map(int,h[3:9]);produced=h[9]=='T';assert h[10]=='F'
   assert status==case['expected_status'] and produced==(status==0),(case['name'],status)
   line=next(rows).split();assert len(line)==10 and line[0]=='PHASE_INPUT'
   assert list(map(int,line[1:3]))==[case['input'][k] for k in ['phase_known','phase_owner']]
   values=list(map(float,line[3:]));p=dict(zip(['cp','tmin','tmax','liquid','ice','t','k'],values));assert same([float(case['input'][k]) for k in p],values)
   line=next(rows).split();assert len(line)==12 and line[0]=='FORCING';assert list(map(int,line[1:4]))==[case['input'][k] for k in ['forcing_known','optics_known','owner']]
   values=list(map(float,line[4:]));f=dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],values));assert same([float(case['input'][k]) for k in f],values)
   original=request(rows);record=dict(name=case['name'],status=status,produced=produced,actual_soil_calls=soil_calls,actual_phase_calls=phase_calls,scalar_iterations=iterations,last_soil_status=last_soil,last_phase_status=last_phase)
   if produced:
    line=next(rows).split();assert line[0]=='JOINT' and len(line)==19;actual=list(map(float,line[1:]));assert all(map(math.isfinite,actual))
    l,i,t,x,contact,law,rounding,ds,dp,ext,q,residual,sw,lw,emit,hair,atmos_law,combined_law=map(EX,actual);final=request(rows);soil=read_result(rows,3);assert soil['produced']
    expected=copy.deepcopy(original);expected['contact'][0]=p['k'];expected['contact_t'][0]=float(x);expected['contact_available'][0]=True;assert same(final,expected)
    check=E08.solve(final,soil['temperature']);assert max(map(abs,map(D,check['cell_residual'])))<=D('1e-9') and abs(D(check['column_residual']))<=D('1e-9')
    independent_ds=SCALE*(stock(final,final['water1'],soil['temperature'])-stock(final,final['water0'],final['temperature0']))
    independent_dp=phase_stock(l,i,t,EX(p['cp']))-phase_stock(EX(p['liquid']),EX(p['ice']),EX(p['t']),EX(p['cp']))
    independent_ext=SCALE*exterior(final,soil['temperature']);independent_contact=SCALE*EX(p['k'])*(EX(soil['temperature'][0])-x)
    independent_law=SCALE*EX(p['k'])*(t-x);qa,parts=atmosphere(f,t);used,_=atmosphere(f,x);whole=independent_ds+independent_dp-independent_ext-qa
    assert max(abs(atmos_law-(qa-used)),abs(combined_law-(independent_law-(qa-used))),abs(q-qa))<=LIMIT/16
    assert abs(qa-used)<=LIMIT and abs(independent_law-(qa-used))<=LIMIT
    for observed,fresh in zip([sw,lw,emit,hair],parts):assert abs(observed-fresh)<=LIMIT/16
    assert abs(l+i-EX(p['liquid'])-EX(p['ice']))<=MASS and (t>=0 or l==0) and (t<=0 or i==0)
    assert abs(independent_law)<=LIMIT and abs(whole)<=LIMIT and abs(independent_dp-qa-independent_contact)<=LIMIT
    for observed,fresh in [(ds,independent_ds),(dp,independent_dp),(ext,independent_ext),(contact,independent_contact),(law,independent_law),(residual,whole)]:
     assert abs(observed-fresh)<=LIMIT/16
    predicted=joint_reference(final,p,f);reference_energy=phase_stock(D(predicted['liquid']),D(predicted['ice']),D(predicted['temperature']),EX(p['cp']))
    assert abs(reference_energy-phase_stock(l,i,t,EX(p['cp'])))<=LIMIT
    maximum=max(maximum,abs(whole));record.update(independent_actual_atmosphere_parts_J_m2=list(map(str,parts)),independent_actual_atmosphere_net_J_m2=str(qa),independent_atmosphere_temperature_law_J_m2=str(qa-used),independent_joint=predicted,independent_full_external_residual_J_m2=str(whole),independent_contact_law_residual_J_m2=str(independent_law),actual_phase_liquid_ice_temperature=actual[:3],actual_soil_temperature=soil['temperature'],active_water=any(final['water_face']) or any(final['water_in']) or any(final['water_out']),active_gas=any(final['gas_in']) or any(final['gas_out']))
   results.append(record)
  assert next(rows,None) is None
  frames={};lines=iter((directory/'SOIL_PARENT.txt').read_text().splitlines());maxcell=D(0)
  for line in lines:
   h=line.split();assert h[0]=='ENERGY08_STEP' and h[2]=='1';serial=int(h[1]);assert serial==len(frames)+1
   c=request(lines);r=read_result(lines,3);frames[serial]=(c,r)
   if r['produced']:
    check=E08.solve(c,r['temperature']);value=max(map(abs,map(D,check['cell_residual'])));assert value<=D('1e-9') and abs(D(check['column_residual']))<=D('1e-9');maxcell=max(maxcell,value)
  roles=[line.split() for line in (directory/'PARENT_ROLES.txt').read_text().splitlines()];phase_rows=iter((directory/'PHASE_PARENT.txt').read_text().splitlines());phase_observations=[];maxphase=D(0)
  for line in phase_rows:
   h=line.split();assert h[0]=='PHASE' and len(h)==19;index,stage,serial,status=map(int,h[1:5]);assert stage in [0,2] and h[8]=='F'
   source=by_id[index]['input'];assert same(list(map(float,h[9:15])),[float(source[k]) for k in ['cp','tmin','tmax','liquid','ice','t']])
   assert (h[5]=='T')==(source['phase_known']==1)
   cp,lo,hi,l0,i0,t0,amount,l,i,t=map(EX,map(float,h[9:]));ledger=next(phase_rows).split();assert len(ledger)==8 and ledger[0]=='LEDGER'
   if stage==0:assert serial==0 and amount==0
   else:
    actual_request,actual_soil=frames[serial];assert actual_soil['produced']
    actual_qa,_=atmosphere(source,EX(actual_request['contact_t'][0]));total=actual_qa+SCALE*EX(source['k'])*(EX(actual_soil['temperature'][0])-EX(actual_request['contact_t'][0]))
    assert amount==EX(float(total)) and actual_request['contact'][0]==float(source['k'])
    if h[7]=='T':assert abs(amount-total)<=LIMIT
   if ledger[4]=='T':inventory=list(map(EX,map(float,next(phase_rows).split())));assert len(inventory)==2
   if h[7]=='T':
    assert status==0 and h[6]=='T' and ledger[1:5]==['0','T','T','T']
    mass=l+i-l0-i0;u0=phase_stock(l0,i0,t0,cp);u1=phase_stock(l,i,t,cp);energy=u1-u0-amount
    assert abs(mass)<=MASS and abs(energy)<=LIMIT and lo<=t<=hi and (t>=0 or l==0) and (t<=0 or i==0)
    assert max(abs(inventory[0]-u0),abs(inventory[1]-u1))<=LIMIT/16 and abs(EX(float(ledger[7]))-energy)<D('1e-20');maxphase=max(maxphase,abs(energy))
   else:
    assert [l,i,t]==[0,0,0]
    if status==3105:
     target=phase_stock(l0,i0,t0,cp)+amount;mass=l0+i0
     assert target<mass*(-D(333580)+cp*lo) or target>mass*D(4180)*hi
   phase_observations.append(dict(case=index,stage=stage,soil_ordinal=serial,status=status,produced=h[7]=='T'))
  assert phase_observations==[dict(case=int(r[0]),stage=int(r[1]),soil_ordinal=int(r[2]),status=int(r[4]),produced=r[6]=='T') for r in roles if r[1] in ['0','2']]
  assert [int(r[2]) for r in roles if r[1]=='1']==list(range(1,len(frames)+1))
  for index,record in enumerate(results,1):
   record_id=cases[index-1].get('record_id',index)
   subset=[r for r in roles if int(r[0])==record_id];actual_soil=[r for r in subset if r[1]=='1'];actual_phase=[r for r in subset if r[1] in ['0','2']]
   assert len(actual_soil)==record['actual_soil_calls'] and len(actual_phase)==record['actual_phase_calls']
   if cases[index-1].get('requires_actual_produced_soil_before_refusal'):
    assert not record['produced'] and any(frames[int(r[2])][1]['produced'] for r in actual_soil)
   for r in actual_soil:
    c,observed=frames[int(r[2])];assert observed['status']==int(r[3]) and observed['produced']==(r[5]=='T')
   record['observed_actual_produced_soil_attempts']=sum(frames[int(r[2])][1]['produced'] for r in actual_soil)
  return dict(status='INDEPENDENT_100_DIGIT_NONLINEAR_ATMOSPHERE_DENSE_SOIL_CALORIC_GRAPH_ALL_REAL_PARENTS_FULL_EXTERNAL_ENERGY_PASS',reports=results,positive_cases=sum(r['produced'] for r in results),negative_cases=sum(not r['produced'] for r in results),actual_soil_parent_frames=len(frames),actual_phase_parent_frames=len(phase_observations),maximum_soil_cell_J_cm2=str(maxcell),maximum_phase_energy_J_m2=str(maxphase),maximum_whole_external_energy_J_m2=str(maximum),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
