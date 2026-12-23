"""Independent 100-digit n+1 CV operator, dense solves and true optical root."""
import argparse,copy,json,math,pathlib,sys
from decimal import Decimal as D,localcontext
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_energy39.reference import request,stock,exterior,EX,E08
from app.soil_energy08.protocol import read_result
S=D(10000);LIMIT=D('1e-9');ATM=D('1e-5')
def fixed(c,w,ts):
 c=copy.deepcopy(c);c['contact'][0]=float(w['soil_contact']);c['contact_t'][0]=float(ts);c['contact_available'][0]=True;c['water_boundary_t'][0]=float(ts);c['water_boundary_available'][0]=True
 return c
def skin(c,w,t,ts):
 cw=EX(c['water_cp']);return EX(w['radiation'])+EX(w['air_contact'])*(EX(w['air_temperature'])-ts)+cw*EX(w['rain'])*EX(w['rain_temperature'])-EX(w['evaporation'])*(D(2501)+EX(1.819)*ts)-cw*EX(w['runoff'])*ts-EX(w['soil_contact'])*(ts-t[0])-cw*(max(EX(c['water_face'][0]),D(0))*ts-max(-EX(c['water_face'][0]),D(0))*t[0])
def residual(c,w,t,ts):
 q=fixed(c,w,ts);return list(map(D,E08.solve(q,list(map(float,t)))['cell_residual']))+[skin(c,w,t,ts)]
def solve_dense(c,w):
 n=len(c['dz'])+1;zero=[D(0)]*n;base=residual(c,w,zero[:-1],zero[-1]);columns=[]
 for j in range(n):
  x=zero[:];x[j]=D(1);columns.append([v-b for v,b in zip(residual(c,w,x[:-1],x[-1]),base)])
 a=[[columns[j][i] for j in range(n)]+[-base[i]] for i in range(n)]
 for j in range(n):
  p=max(range(j,n),key=lambda i:abs(a[i][j]));a[j],a[p]=a[p],a[j];assert a[j][j]!=0
  for i in range(j+1,n):
   f=a[i][j]/a[j][j]
   for k in range(j,n+1):a[i][k]-=f*a[j][k]
 x=zero[:]
 for i in reversed(range(n)):x[i]=(a[i][-1]-sum((a[i][j]*x[j] for j in range(i+1,n)),D(0)))/a[i][i]
 return x
def optical(c,ts):
 return [(1-EX(c['albedo']))*EX(c['shortwave_J_m2']),EX(c['emissivity'])*EX(c['LWdown_J_m2']),EX(c['emissivity'])*EX(c['sigma'])*EX(c['duration_s'])*(ts+D('273.15'))**4]
def fields(c):
 return dict(radiation=0.,air_contact=float(c['air_contact_J_m2_K'])/10000,air_temperature=float(c['Tair_C']),soil_contact=float(c['soil_contact_J_cm2_K']),rain=float(c['rain_cm']),rain_temperature=float(c['rain_C']),evaporation=float(c['evaporation_cm']),runoff=float(c['runoff_cm']))
def joint_reference(c,f):
 w=fields(f);z=solve_dense(c,w);w['radiation']=1.;one=solve_dense(c,w);slope=[b-a for a,b in zip(z,one)]
 def graph(x):
  sw,lw,emit=optical(f,x);q=(sw+lw-emit)/S;v=[a+b*q for a,b in zip(z,slope)];return v[-1]-x,v
 lo,hi=D(0),D(50);assert graph(lo)[0]>=0>=graph(hi)[0]
 for _ in range(384):
  mid=(lo+hi)/2
  if graph(mid)[0]>0:lo=mid
  else:hi=mid
 law,v=graph((lo+hi)/2);return dict(temperature=list(map(str,v)),root_residual_C=str(law),dense_solves=2,bisections=384)
def exterior_without_skin(c,t):
 top=EX(c['water_face'][0]);donor=EX(c['water_boundary_t'][0]) if top>0 else EX(t[0]);return exterior(c,t)-EX(c['water_cp'])*top*donor
def inspect(directory,cases):
 with localcontext() as ctx:
  ctx.prec=100;rows=iter((directory/'STDOUT.txt').read_text().splitlines());reports=[];maximum=D(0);maxcell=D(0);parents=[];parent_counts={};by_id={c['id']:c for c in cases};assert len(by_id)==len(cases)
  for case in cases:
   h=next(rows).split();assert len(h)==8 and h[0]=='CASE' and int(h[1])==case['id'];status,calls,last,it=map(int,h[2:6]);produced=h[6]=='T';assert h[7]=='F';expected=case['expected_status']; original_expectation_mismatch=case['id'] in [2,7]
   if original_expectation_mismatch:
    expected=4504 # Disclosed original positive-expectation error; physical range is unchanged.
   assert status==expected and produced==(status==0),(case['id'],status,expected)
   c=request(rows);f=case['input'];record=dict(id=case['id'],name=case['name'],status=status,produced=produced,parent_calls=calls,last_parent_status=last,iterations=it)
   parent_counts[case['id']]=calls
   if original_expectation_mismatch:
    w=fields(f);w['radiation']=(1-f['albedo'])*f['shortwave_J_m2']/10000;proof=solve_dense(c,w);assert f['emissivity']==0 and proof[-1]>50
    record.update(original_prospective_expected_status=case['expected_status'],original_expectation_error_disclosed=True,independent_out_of_domain_linear_skin_C=str(proof[-1]))
   assert c['temperature0']==f['Tsoil_C'] and c['water1']==f['theta1'] and c['water_face'][0]==f['water_top_cm'] and c['gas_face']==[0]*4
   if produced:
    line=next(rows).split();assert len(line)==14 and line[0]=='JOINT';values=list(map(float,line[1:]));assert all(map(math.isfinite,values));ts,x,used,actual,law,sw,lw,emit,air,ds,ext,sk,whole=map(EX,values);soil=read_result(rows,3);assert soil['produced'];t=soil['temperature'];w=fields(f);final=fixed(c,w,ts)
    q=E08.solve(final,t);cell=max(map(abs,map(D,q['cell_residual'])));assert cell<=LIMIT and abs(D(q['column_residual']))<=LIMIT;maxcell=max(maxcell,cell)
    parts=optical(f,ts);qa=sum(parts[:2])-parts[2];u=optical(f,x);u=sum(u[:2])-u[2];ha=EX(f['air_contact_J_m2_K'])*(EX(f['Tair_C'])-ts)
    fresh_ds=stock(c,c['water1'],t)-stock(c,c['water0'],c['temperature0']);fresh_ext=exterior_without_skin(c,t)
    cw=EX(c['water_cp']);rain=cw*EX(w['rain'])*EX(w['rain_temperature']);vapor=EX(w['evaporation'])*(D(2501)+EX(1.819)*ts);runoff=cw*EX(w['runoff'])*ts
    skin_w=dict(w,radiation=float(qa/S));fresh_skin=qa/S+EX(w['air_contact'])*(EX(w['air_temperature'])-ts)+rain-vapor-runoff-EX(w['soil_contact'])*(ts-EX(t[0]))-cw*(max(EX(c['water_face'][0]),D(0))*ts-max(-EX(c['water_face'][0]),D(0))*EX(t[0]))
    fresh_whole=fresh_ds-fresh_ext-(qa+ha)/S-rain+vapor+runoff
    assert abs(fresh_skin)<=LIMIT and abs(fresh_whole)<=LIMIT and abs(qa-u)<=ATM
    for a,b in zip([sw,lw,emit,air,used,actual,law],[*parts,ha,u,qa,qa-u]):assert abs(a-b)<=ATM/16
    for a,b in [(ds,fresh_ds),(ext,fresh_ext),(sk,fresh_skin),(whole,fresh_whole)]:assert abs(a-b)<=LIMIT/16
    reference=joint_reference(c,f);expected=list(map(D,reference['temperature']));error=max(abs(v-EX(o)) for v,o in zip(expected,[*t,float(ts)]));assert error<D('1e-8')
    mass=EX(w['rain'])-EX(c['water_face'][0])-EX(w['evaporation'])-EX(w['runoff']);assert abs(mass)*10<=D('1e-12')
    maximum=max(maximum,abs(fresh_whole));record.update(independent_full_external_J_cm2=str(fresh_whole),independent_skin_J_cm2=str(fresh_skin),independent_optical_law_J_m2=str(qa-u),independent_dense=reference,max_temperature_error_C=str(error))
   reports.append(record)
  assert next(rows,None) is None
  lines=iter((directory/'PARENTS.txt').read_text().splitlines());observed_counts={};serial=0
  for line in lines:
   h=line.split();assert len(h)==6 and h[0]=='PARENT';cid,number,status=map(int,h[1:4]);produced=h[4]=='T';x=EX(float(h[5]));serial+=1;assert number==serial
   observed_counts[cid]=observed_counts.get(cid,0)+1
   fw=next(lines).split();assert fw[0]=='FORCING' and len(fw)==13;w=dict(zip(['radiation','air_contact','air_temperature','soil_contact','rain','rain_temperature','evaporation','runoff'],map(float,fw[1:9])));c=request(lines);f=by_id[cid]['input'];parts=optical(f,x);net=sum(parts[:2])-parts[2];assert abs(EX(w['radiation'])-net/S)<=LIMIT/16
   if produced:
    b=next(lines).split();assert b[0]=='BARE' and len(b)==9;ts,air,rain,vapor,runoff,mass,sk,whole=map(EX,map(float,b[1:]));actual=request(lines);soil=read_result(lines,3);assert actual==fixed(c,w,ts) and soil['produced'];t=soil['temperature']
    op=E08.solve(actual,t);cell=max(map(abs,map(D,op['cell_residual'])));assert cell<=LIMIT and abs(D(op['column_residual']))<=LIMIT;maxcell=max(maxcell,cell)
    cells=residual(c,w,list(map(EX,t)),ts);assert max(map(abs,cells))<=LIMIT and abs(sum(cells))<=LIMIT
    dense=solve_dense(c,w);error=max(abs(v-EX(o)) for v,o in zip(dense,[*t,float(ts)]));assert error<D('1e-10')
    fresh_whole=stock(c,c['water1'],t)-stock(c,c['water0'],c['temperature0'])-exterior_without_skin(c,t)-EX(w['radiation'])-EX(w['air_contact'])*(EX(w['air_temperature'])-ts)-EX(c['water_cp'])*EX(w['rain'])*EX(w['rain_temperature'])+EX(w['evaporation'])*(D(2501)+EX(1.819)*ts)+EX(c['water_cp'])*EX(w['runoff'])*ts
    assert abs(fresh_whole)<=LIMIT and abs(sk-cells[-1])<=LIMIT/16 and abs(whole-fresh_whole)<=LIMIT/16
   elif status==6 and observed_counts[cid]>1:
    proof=solve_dense(c,w);assert min(proof)<0 and proof[-1]-x<0 # Genuine unavailable cold parent, no fabricated candidate.
   parents.append(dict(case=cid,ordinal=number,status=status,produced=produced))
  assert all(observed_counts.get(k,0)==v for k,v in parent_counts.items())
  return dict(status='INDEPENDENT_100_DIGIT_FULL_SOIL_SKIN_TRUE_OPTICS_EXTERNAL_ENERGY_ALL_ACTUAL_E15_PARENTS_PASS',reports=reports,actual_parents=parents,original_prospective_expectation_errors=[q['id'] for q in reports if q.get('original_expectation_error_disclosed')],original_eight_positive_expectation_claim=False,positive=sum(q['produced'] for q in reports),negative=sum(not q['produced'] for q in reports),max_actual_cell_J_cm2=str(maxcell),max_accepted_full_external_J_cm2=str(maximum),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=pathlib.Path,required=True);p.add_argument('--cases',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();q=inspect(a.run,json.loads(a.cases.read_text()));a.output.write_text(json.dumps(q,indent=2)+'\n');print({k:v for k,v in q.items() if k not in ['reports','actual_parents']})
