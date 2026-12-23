"""Independent actual-water CV, parent, full-origin and complete native audit."""
import argparse,copy,hashlib,json,pathlib,struct,sys,zipfile,time
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames,read_request,read_result
from tests.nomacro_energy46.reference import EX,stock,fields,water,full,cells,fixed,skin,optical
from tests.nomacro_energy45.reference import exterior_without_skin,residual
from tests.nomacro_energy47.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
LIMIT=D('1e-9');MASS=D('1e-12');TARGET=D('1e-10')

def quad(b):
 v=int.from_bytes(b,'little');sign=-1 if v>>127 else 1;e=v>>112&32767;f=v&((1<<112)-1);assert e!=32767
 return D(sign)*D(f if e==0 else (1<<112)+f)*D(2)**((1-16383-112) if e==0 else e-16383-112)

def native_body(body):
 assert body[:8]==b'S5EW4701' and body.count(b'S5TW4701')==1
 offset=body.index(b'S5TW4701');days,origin,count=struct.unpack_from('<idi',body,offset-16);payload=body[offset:];assert len(payload)==8*count;words=list(struct.unpack('<'+'q'*count,payload));assert words[:4]==[struct.unpack('<q',b'S5TW4701')[0],1,34,1]
 n=words[2];steps=words[4];clock=struct.unpack_from('<d',payload,40)[0];identity=payload[48:112].decode();ledger=[quad(payload[112+16*i:128+16*i]) for i in range(5)];assert origin+days==clock;pos=24
 def ints(n):
  nonlocal pos
  a=words[pos:pos+n];assert len(a)==n;pos+=n;return a
 def floats(n):return list(struct.unpack('<'+'d'*n,struct.pack('<'+'q'*n,*ints(n))))
 def array(n):assert ints(2)==[1,n];return floats(n)
 w=array(n);t=array(n);cache_start=pos;outer=ints(6);assert outer[0]==0 and outer[2]==0 and outer[4:]==[1,0];assert ints(4)==[0,1,1,0];assert ints(5)==[0,1,1,0,0];reaction,b0,b1,b2=floats(4);assert reaction==0
 soil=dict(status=0,produced=True,temperature=array(n),conductive=array(n+1),water=array(n+1),gas=array(n+1),storage=array(n),external=array(n),residual=array(n),balance=[b0,b1,b2]);bare=floats(8);atmos=floats(12);assert pos==len(words) and soil['temperature']==t
 return dict(days=days,origin=origin,clock=clock,steps=steps,identity=identity,energy_origin=ledger[0],energy_exterior=ledger[1],water_origin=ledger[2],water_exterior=ledger[3],vapor=ledger[4],water=w,temperature=t,cache_header=outer,soil=soil,bare=bare,atmos=atmos,payload_sha256=H(payload),complete_cache_sha256=H(payload[cache_start*8:]))

def native(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None;m=json.loads(z.read('checkpoint.json'))
  for n,sha in m['files'].items():assert H(z.read(n))==sha
  return native_body(z.read('macro.bin'))

def linear_parent(c,w):
 # Independently identify a nearest-neighbour CV operator in skin,T1,... order.
 # Only exact0/1 basis states are evaluated; no production matrix is imported.
 n=len(c['dz'])+1
 def op(x):
  q=residual(c,w,x[1:],x[0]);return [q[-1],*q[:-1]]
 z=op([D(0)]*n);p=[op([D(int(i%3==j)) for i in range(n)]) for j in range(3)]
 a=[D(0)]*n;b=[D(0)]*n;d=[-x for x in z];u=[D(0)]*n
 for i in range(n):
  b[i]=p[i%3][i]-z[i]
  if i:a[i]=p[(i-1)%3][i]-z[i]
  if i+1<n:u[i]=p[(i+1)%3][i]-z[i]
 for i in range(1,n):f=a[i]/b[i-1];b[i]-=f*u[i-1];d[i]-=f*d[i-1]
 x=[D(0)]*n;x[-1]=d[-1]/b[-1]
 for i in reversed(range(n-1)):x[i]=(d[i]-u[i]*x[i+1])/b[i]
 return x

def inspect(directory,output):
 scope=check();start=time.monotonic();execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['status']=='ACTUAL_NEW_WARM_BARE_APPLICATION_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING';binding=json.loads((directory/'BINDING.json').read_bytes());assert H(json.dumps(binding,sort_keys=True,separators=(',',':')).encode())==execution['binding_sha256'];rows=iter((directory/'original/energy47-steps.txt').read_text().splitlines());records={};reports=[];days={};maxcell=D(0);maxstep=D(0);maxprefix=D(0);maxskin=D(0)
 with localcontext() as ctx:
  ctx.prec=100;origin=None;ext=D(0);wm=None;wext=D(0);vapor=D(0);previous=None
  if execution['start_day']:
   old=native_body((directory/'origin/macro.bin').read_bytes());origin=old['energy_origin'];ext=old['energy_exterior'];wm=old['water_origin'];wext=old['water_exterior'];vapor=old['vapor'];previous=(old['water'],old['temperature']);assert old['identity']==execution['binding_sha256']
  for clock,dt,c,r in frames(directory/'original/energy08-trace.txt'):
   assert r['produced'];h=next(rows).split();assert len(h)==7 and h[0]=='STEP47';index,calls,iterations,day=map(int,h[1:5]);assert list(map(float,h[5:]))==[clock,dt];assert index not in records
   ah=next(rows).split();wh=next(rows).split();oh=next(rows).split();assert ah[0]=='ATMOS46' and wh[0]=='WATER47' and oh[0]=='ORIGIN47';a=list(map(float,ah[1:]));wrow=list(map(float,wh[1:]));assert a==[18000000*dt,25920000*dt,86400*dt,.15,.98,5.67e-8,432000*dt,15];assert wrow[:2]==[0,15] and wrow[2]>=0 and wrow[3]==0 and wrow[4]==.01*dt
   if previous:assert (c['water0'],c['temperature0'])==previous
   t=r['temperature'];assert min(t)>=0 and max(t)<=50;case=dict(atmosphere=a,bare_water=wrow);w=water(case);af=fields(case);ts=EX(c['contact_t'][0]);assert c['contact'][0]==wrow[4] and c['water_boundary_t'][0]==float(ts);maxcell=max(maxcell,cells(c,t));u0=stock(c,c['water0'],c['temperature0']);u1=stock(c,c['water1'],t);delta,q,step,parts,air=full(c,w,af,t,ts)
   true_skin=skin(c,dict(w,radiation=float((sum(parts[:2])-parts[2])/10000)),list(map(EX,t)),ts);assert abs(true_skin)<=LIMIT and abs(step)<=LIMIT
   if origin is None:origin=u0;wm=sum((EX(d)*EX(v) for d,v in zip(c['dz'],c['water0'])),D(0))
   ext+=q;wext+=sum((EX(v)-EX(o) for v,o in zip(c['water_in'],c['water_out'])),D(0))-EX(c['water_face'][-1])+EX(w['rain'])-EX(w['evaporation'])-EX(w['runoff']);vapor+=10*EX(w['evaporation']);prefix=u1-origin-ext;mass=10*(sum((EX(d)*EX(v) for d,v in zip(c['dz'],c['water1'])),D(0))-wm-wext);assert abs(prefix)<=LIMIT and abs(mass)<=MASS and abs(10*(EX(w['rain'])-EX(c['water_face'][0])-EX(w['evaporation'])-EX(w['runoff'])))<=MASS
   observed=list(map(D,oh[1:]));true=[u0,u1,q,step,origin,ext,prefix,mass,vapor];assert len(observed)==9 and all(abs(x-y)<=D('1e-25') for x,y in zip(observed,true))
   if day not in days:days[day]=dict(first=index,count=0,elapsed=D(0),start=u0,exterior_start=ext-q,start_clock=clock)
   daily=days[day];daily.update(last=index,count=daily['count']+1,elapsed=daily['elapsed']+EX(dt),end=u1,exterior=ext-q+q,clock_end=clock+dt,frame=(c,r),ledger=[origin,ext,wm,wext,vapor]);records[index]=dict(c=c,r=r,clock=clock,dt=dt,calls=calls,iterations=iterations,day=day,atmos=a,w=w,fields=af);previous=(c['water1'],t);maxstep=max(maxstep,abs(step));maxprefix=max(maxprefix,abs(prefix));maxskin=max(maxskin,abs(true_skin))
  assert next(rows,None) is None and len(days)==execution['accepted_days'];parent_counts={};serial=0;roles={};best={};refusal=[]
  with (directory/'original/energy47-parents.txt').open() as lines:
   for line in lines:
    h=line.split();assert len(h)==9 and h[0]=='PARENT47';index,stage,number,status=map(int,h[1:5]);produced=h[5]=='T';x=EX(float(h[6]));assert number==serial+1 and stage in [0,1];serial=number;rec=records[index];assert list(map(float,h[7:]))==[rec['clock'],rec['dt']];parent_counts[index,stage]=parent_counts.get((index,stage),0)+1
    at=next(lines).split();expected=rec['atmos'][:]
    if stage:assert execution['probe_step']==index;expected[0]=10000000.
    assert at[0]=='ATMOS46' and list(map(float,at[1:]))==expected;af=fields(dict(atmosphere=expected,bare_water=[0,15,rec['w']['evaporation'],0,rec['w']['soil_contact']]))
    fw=next(lines).split();assert fw[0]=='FORCING' and fw[9:]==['T']*4;w=dict(zip(['radiation','air_contact','air_temperature','soil_contact','rain','rain_temperature','evaporation','runoff'],map(float,fw[1:9])));c=read_request(lines);expected_c=copy.deepcopy(rec['c'])
    for key in ['contact','contact_t','water_boundary_t']:expected_c[key][0]=0.
    for key in ['contact_available','water_boundary_available']:expected_c[key][0]=False
    assert c==expected_c;assert {k:v for k,v in w.items() if k not in ['radiation','air_contact','air_temperature']}=={k:v for k,v in rec['w'].items() if k not in ['radiation','air_contact','air_temperature']};assert w['air_contact']==expected[6]/10000 and w['air_temperature']==15;opt=optical(af,x);qa=sum(opt[:2])-opt[2];assert abs(EX(w['radiation'])-qa/10000)<=LIMIT/16
    if produced:
     assert status==0;b=next(lines).split();assert b[0]=='BARE' and len(b)==9;ts,air,rain,vap,runoff,mass,sk,total=map(EX,map(float,b[1:]));actual=read_request(lines);soil=read_result(lines,len(c['dz']));assert actual==fixed(c,w,ts) and soil['produced'];t=soil['temperature'];maxcell=max(maxcell,cells(actual,t));fresh=skin(c,w,list(map(EX,t)),ts);delta=stock(c,c['water1'],t)-stock(c,c['water0'],c['temperature0']);outer=exterior_without_skin(c,t)+EX(w['radiation'])+EX(w['air_contact'])*(EX(w['air_temperature'])-ts)+EX(c['water_cp'])*EX(w['rain'])*EX(w['rain_temperature'])-EX(w['evaporation'])*(D(2501)+EX(1.819)*ts)-EX(c['water_cp'])*EX(w['runoff'])*ts;assert abs(fresh)<=LIMIT and abs(delta-outer)<=LIMIT and abs(sk-fresh)<=LIMIT/16 and abs(total-(delta-outer))<=LIMIT/16
     actualopt=optical(af,ts);gap=abs(sum(actualopt[:2])-actualopt[2]-qa)
     if stage==0 and (index not in best or gap<best[index]['gap']):best[index]=dict(gap=gap,soil=soil,skin=ts,trial=x)
     if stage:refusal.append(dict(index=index,trial_skin_C=str(x),returned_skin_C=str(ts)))
    else:
     assert status==6 and stage==0 and parent_counts[index,stage]>1;proof=linear_parent(c,w);assert min(proof)<0 and proof[0]-x<0
    role=str(status)+('_produced' if produced else '_unavailable');roles[role]=roles.get(role,0)+1
  for index,rec in records.items():
   assert parent_counts[index,0]==rec['calls'];assert best[index]['soil']==rec['r'] and best[index]['skin']==EX(rec['c']['contact_t'][0]) and best[index]['gap']<=TARGET
  if execution['probe_step']:assert len(refusal)==2 and parent_counts[execution['probe_step'],1]==2 and all(D(q['returned_skin_C'])>D(q['trial_skin_C']) for q in refusal)
  for day,daily in days.items():
   assert abs(daily['elapsed']-1)<=D(128)*D(2)**-52;calendar=37385.+day;assert abs(EX(daily['clock_end'])-EX(calendar))<=EX(float(daily['count']+1)*__import__('math').ulp(calendar));dr=daily['end']-daily['start']-(daily['exterior']-daily['exterior_start']);assert abs(dr)<=LIMIT
   row=(directory/f'original/energy47-day-{day}.txt').read_text().split();assert row[:3]==['DAY47',str(day),str(daily['count'])] and float(row[3])==calendar;assert all(abs(a-b)<=D('1e-25') for a,b in zip(map(D,row[4:]),[daily['end'],origin,daily['exterior'],dr]))
   ns=native(directory/f'accepted-column-1-day-{day}.zip');c,r=daily['frame'];assert ns['days']==day and ns['clock']==calendar and ns['steps']==daily['last'] and ns['identity']==execution['binding_sha256'] and ns['water']==c['water1'] and ns['temperature']==r['temperature'] and ns['soil']==r;assert all(abs(a-b)<=D('1e-25') for a,b in zip([ns['energy_origin'],ns['energy_exterior'],ns['water_origin'],ns['water_exterior'],ns['vapor']],daily['ledger']));lastbest=best[daily['last']];assert EX(ns['atmos'][0])==lastbest['trial'] and ns['cache_header'][1]==records[daily['last']]['calls'] and ns['cache_header'][3]==records[daily['last']]['iterations'];assert abs(EX(ns['atmos'][3]))<=TARGET
   reports.append(dict(day=day,steps=daily['count'],actual_duration_days=str(daily['elapsed']),fresh_daily_J_cm2=str(dr),full_origin_J_cm2=str(daily['end']-origin-daily['exterior']),native_complete_owner_and_E08_cache_exact=True,native_words_payload_sha256=ns['payload_sha256']))
 result=dict(status='INDEPENDENT_100_DIGIT_ACTUAL_WATER_ALL_CELLS_ALL_OBSERVED_PARENTS_TRUE_EXTERIOR_FULL_ORIGIN_AND_NATIVE_PASS',actual_reader_source=scope['actual_source'],actual_execution_source=execution['actual_runtime_source'],actual_build_source=binding['build']['actual_source'],thermal_steps=len(records),actual_observed_parents=serial,parent_roles=roles,maximum_cell_J_cm2=str(maxcell),maximum_interval_J_cm2=str(maxstep),maximum_full_origin_prefix_J_cm2=str(maxprefix),maximum_skin_J_cm2=str(maxskin),days=reports,refusal_parents=refusal,read_seconds=time.monotonic()-start,compiler_executions=0,production_model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['days','refusal_parents']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();inspect(a.run,a.output)
