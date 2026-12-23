"""Independent 100-digit CV, optical, full-origin and observed-parent audit.

Reads new thermal outputs and immutable original water inputs. No production
solver call, original period execution or balancing correction is performed.
"""
import argparse,copy,hashlib,json,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import read_request,read_result
from tests.nomacro_energy45.reference import EX,E08,stock,fixed,skin,optical,joint_reference,exterior_without_skin,solve_dense
H=lambda b:hashlib.sha256(b).hexdigest()
LIMIT=D('1e-9');MASS=D('1e-12');OPTICAL=D('1e-5')

def fields(case,atmos=None):
 a=case['atmosphere'] if atmos is None else atmos;r,tr,e,o,g=case['bare_water']
 return dict(shortwave_J_m2=a[0],LWdown_J_m2=a[1],duration_s=a[2],albedo=a[3],emissivity=a[4],sigma=a[5],air_contact_J_m2_K=a[6],Tair_C=a[7],soil_contact_J_cm2_K=g,rain_cm=r,rain_C=tr,evaporation_cm=e,runoff_cm=o)

def water(case):
 r,tr,e,o,g=case['bare_water'];a=case['atmosphere']
 return dict(radiation=0.,air_contact=a[6]/10000,air_temperature=a[7],soil_contact=g,rain=r,rain_temperature=tr,evaporation=e,runoff=o)

def incoming(case,t):
 c=copy.deepcopy(case['original_request']);c['temperature0']=t[:]
 assert c['reference']==0 and c['heat_into'][0]==0 and c['gas_face'][0]==0
 for k in ['contact','contact_t','water_boundary_t']:c[k][0]=0.
 for k in ['contact_available','water_boundary_available']:c[k][0]=False
 return c

def full(c,w,a,t,ts):
 p=optical(a,ts);q=sum(p[:2])-p[2];air=EX(a['air_contact_J_m2_K'])*(EX(a['Tair_C'])-ts)
 vapor=EX(w['evaporation'])*(D(2501)+EX(1.819)*ts)
 outer=exterior_without_skin(c,t)+(q+air)/10000+EX(c['water_cp'])*EX(w['rain'])*EX(w['rain_temperature'])-vapor-EX(c['water_cp'])*EX(w['runoff'])*ts
 delta=stock(c,c['water1'],t)-stock(c,c['water0'],c['temperature0'])
 return delta,outer,delta-outer,p,air

def cells(c,t):
 q=E08.solve(c,t);res=list(map(D,q['cell_residual']));mx=max(map(abs,res));assert mx<=LIMIT and abs(D(q['column_residual']))<=LIMIT
 return mx

def inspect(directory,cases,first=1):
 with localcontext() as ctx:
  ctx.prec=100;rows=iter((directory/'STDOUT.txt').read_text().splitlines());reports=[];requests={};counts={};initial_t=cases[0]['original_request']['temperature0'];previous=initial_t;origin=None;exterior=D(0);water_origin=None;water_external=D(0);maximum=D(0);maxcell=D(0);maxprefix=D(0);accepted_indices=[]
  # Cold/refusal readers obtain the authentic prefix from original new-full
  # outputs, rather than inventing a new energy origin at the cut.
  if first!=1:
   prefix=inspect_frames_only(directory.parent/'full',cases,first-1)
   previous=prefix['temperature'];origin=D(prefix['origin']);exterior=D(prefix['exterior']);water_origin=D(prefix['water_origin']);water_external=D(prefix['water_external'])
  pending=next(rows,None);refusal_seen=False
  while pending is not None:
   h=pending.split()
   if h[0]=='REFUSAL46':
    assert h==['REFUSAL46','30','4504','2','0'];refusal_seen=True;h=next(rows).split()
   assert len(h)==10 and h[0]=='FRAME46';i,status,calls,last,it=map(int,h[1:6]);assert status==0 and last==0 and h[6:8]==['T','F'];assert i==first+len(reports);case=cases[i-1];assert list(map(float,h[8:]))==[case['clock'],case['dt']]
   c=read_request(rows);assert c==incoming(case,previous);requests[i]=c;counts[i]=calls
   j=next(rows).split();assert len(j)==14 and j[0]=='JOINT';ts,x,used,actual,law,sw,lw,emit,air,ds,ext,sk,total=map(EX,map(float,j[1:]));assert 0<=ts<=50
   soil=read_result(rows,34);assert soil['produced'];t=soil['temperature'];w=water(case);a=fields(case);maxcell=max(maxcell,cells(fixed(c,w,ts),t))
   delta,outer,res,parts,hair=full(c,w,a,t,ts);actual_qa=sum(parts[:2])-parts[2];trial=optical(a,x);trial_qa=sum(trial[:2])-trial[2]
   fresh_skin=skin(c,dict(w,radiation=float(actual_qa/10000)),list(map(EX,t)),ts)
   assert abs(res)<=LIMIT and abs(fresh_skin)<=LIMIT and abs(actual_qa-trial_qa)<=OPTICAL
   for reported,true in zip([sw,lw,emit,air,used,actual,law],[*parts,hair,trial_qa,actual_qa,actual_qa-trial_qa]):assert abs(reported-true)<=OPTICAL/16
   for reported,true in [(ds,delta),(ext,exterior_without_skin(c,t)),(sk,fresh_skin),(total,res)]:assert abs(reported-true)<=LIMIT/16
   reference=joint_reference(c,a);error=max(abs(v-EX(o)) for v,o in zip(map(D,reference['temperature']),[*t,float(ts)]));assert error<D('1e-8')
   if origin is None:
    origin=stock(c,c['water0'],c['temperature0']);water_origin=sum((EX(d)*EX(v) for d,v in zip(c['dz'],c['water0'])),D(0))
   exterior+=outer;water_external+=sum((EX(v)-EX(o) for v,o in zip(c['water_in'],c['water_out'])),D(0))-EX(c['water_face'][-1])+EX(w['rain'])-EX(w['evaporation'])-EX(w['runoff'])
   final=stock(c,c['water1'],t);prefix=final-origin-exterior;mass=10*(sum((EX(d)*EX(v) for d,v in zip(c['dz'],c['water1'])),D(0))-water_origin-water_external)
   assert abs(prefix)<=LIMIT and abs(mass)<=MASS
   assert abs(10*(EX(w['rain'])-EX(c['water_face'][0])-EX(w['evaporation'])-EX(w['runoff'])))<=MASS
   q=next(rows).split();assert q[0]=='ORIGIN46' and len(q)==9;observed=list(map(D,q[1:]));true=[stock(c,c['water0'],c['temperature0']),final,outer,res,origin,exterior,prefix,mass]
   assert all(abs(a-b)<=D('1e-25') for a,b in zip(observed,true)),(i,observed,true)
   maximum=max(maximum,abs(res));maxprefix=max(maxprefix,abs(prefix));reports.append(dict(index=i,parent_calls=calls,full_external_J_cm2=str(res),skin_J_cm2=str(fresh_skin),full_origin_J_cm2=str(prefix),water_origin_kg_m2=str(mass),dense_temperature_error_C=str(error),independent_dense=reference));previous=t;accepted_indices.append(i);pending=next(rows,None)
  lines=iter((directory/'PARENTS.txt').open());serial=0;observed_counts={};parent_roles={};refusal_parents=[]
  for line in lines:
   h=line.split();assert len(h)==7 and h[0]=='PARENT46';i,stage,number,status=map(int,h[1:5]);produced=h[5]=='T';x=EX(float(h[6]));serial+=1;assert number==serial and stage in [0,1] and i in requests
   observed_counts[i,stage]=observed_counts.get((i,stage),0)+1
   arow=next(lines).split();assert arow[0]=='ATMOS46' and len(arow)==9;atmos=list(map(float,arow[1:]));expected=cases[i-1]['atmosphere'][:]
   if stage:assert i==30 and refusal_seen;expected[0]=10000000.
   assert atmos==expected;a=fields(cases[i-1],atmos)
   fw=next(lines).split();assert fw[0]=='FORCING' and len(fw)==13 and fw[9:]==['T']*4;w=dict(zip(['radiation','air_contact','air_temperature','soil_contact','rain','rain_temperature','evaporation','runoff'],map(float,fw[1:9])));c=read_request(lines);assert c==requests[i]
   expected_w=water(cases[i-1]);expected_w['radiation']=w['radiation'];assert w==expected_w;parts=optical(a,x);assert abs(EX(w['radiation'])-(sum(parts[:2])-parts[2])/10000)<=LIMIT/16
   if produced:
    assert status==0;b=next(lines).split();assert b[0]=='BARE' and len(b)==9;ts,air,rain,vapor,runoff,mass,sk,total=map(EX,map(float,b[1:]));actual=read_request(lines);soil=read_result(lines,34);assert actual==fixed(c,w,ts) and soil['produced'];t=soil['temperature'];maxcell=max(maxcell,cells(actual,t));fresh=skin(c,w,list(map(EX,t)),ts);assert abs(fresh)<=LIMIT and abs(sk-fresh)<=LIMIT/16
    delta=stock(c,c['water1'],t)-stock(c,c['water0'],c['temperature0']);outer=exterior_without_skin(c,t)+EX(w['radiation'])+EX(w['air_contact'])*(EX(w['air_temperature'])-ts)+EX(c['water_cp'])*EX(w['rain'])*EX(w['rain_temperature'])-EX(w['evaporation'])*(D(2501)+EX(1.819)*ts)-EX(c['water_cp'])*EX(w['runoff'])*ts
    assert abs(delta-outer)<=LIMIT and abs(total-(delta-outer))<=LIMIT/16
   else:
    assert status==6 and observed_counts[i,stage]>1;proof=solve_dense(c,w);assert min(proof)<0 and proof[-1]-x<0
   key=str(status)+('_produced' if produced else '_unavailable');parent_roles[key]=parent_roles.get(key,0)+1
   if stage:assert produced;refusal_parents.append(dict(trial_skin_C=str(x),returned_skin_C=str(ts)))
  assert all(observed_counts.get((i,0),0)==v for i,v in counts.items())
  if refusal_seen:assert len(refusal_parents)==2 and all(D(q['returned_skin_C'])>D(q['trial_skin_C']) for q in refusal_parents)
  return dict(status='INDEPENDENT_100_DIGIT_34_CELL_ALL_ACTUAL_PARENTS_TRUE_EXTERIOR_FULL_ORIGIN_PASS',frames=len(reports),actual_parents=serial,parent_roles=parent_roles,max_cell_J_cm2=str(maxcell),max_interval_J_cm2=str(maximum),max_full_origin_J_cm2=str(maxprefix),reports=reports,refusal_seen=refusal_seen,refusal_parents=refusal_parents,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_original_periods_executed=0,excluded_pair_actual_selections=0)

def inspect_frames_only(directory,cases,end):
 """Recover a cut's previously reported prefix; caller separately audits full."""
 rows=iter((directory/'STDOUT.txt').read_text().splitlines());water_external=D(0)
 for i in range(1,end+1):
  h=next(rows).split();assert h[0]=='FRAME46' and int(h[1])==i;c=read_request(rows);j=next(rows).split();assert j[0]=='JOINT';soil=read_result(rows,34);o=next(rows).split();assert o[0]=='ORIGIN46';w=water(cases[i-1]);water_external+=sum((EX(v)-EX(q) for v,q in zip(c['water_in'],c['water_out'])),D(0))-EX(c['water_face'][-1])+EX(w['rain'])-EX(w['evaporation'])-EX(w['runoff'])
 return dict(temperature=soil['temperature'],origin=o[5],exterior=o[6],water_origin=str(sum((EX(d)*EX(v) for d,v in zip(cases[0]['original_request']['dz'],cases[0]['original_request']['water0'])),D(0))),water_external=str(water_external))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=pathlib.Path,required=True);p.add_argument('--cases',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--first',type=int,default=1);a=p.parse_args();q=inspect(a.run,json.loads(a.cases.read_bytes()),a.first);a.output.write_text(json.dumps(q,indent=2)+'\n');print({k:v for k,v in q.items() if k!='reports'})
