"""Independent 100-digit actual-water internal mass/heat, cell and native audit."""
import argparse,copy,hashlib,json,math,pathlib,struct,sys,time,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check
from tests.nomacro_energy49.native_words import owner,native_body
from tests.nomacro_energy49.cache_fixture import normalize
from tests.nomacro_energy49.read_bare_parents import read as read_bare
from tests.nomacro_energy49.reference import ideal_complete
from tests.nomacro_energy33.reference import Record,inventory,qualify as qualify_phase,near,graph
from tests.nomacro_energy39.reference import exterior,atmosphere,same
from tests.nomacro_energy46.reference import EX,stock,fields,water,full,cells,skin
from app.soil_energy08.protocol import frames,read_request,read_result
H=lambda b:hashlib.sha256(b).hexdigest();LIMIT=D('1e-9');MASS=D('1e-12');TARGET=D('1e-10')
def native(path):
 with zipfile.ZipFile(path)as z:
  assert z.testzip()is None;m=json.loads(z.read('checkpoint.json'))
  for n,pin in m['files'].items():assert H(z.read(n))==pin
  return native_body(z.read('macro.bin'))
def phase_parents(directory,rec,cache):
 roots=directory/'original';soils={};serial=0;phase_serial=0;roles={};proofs=[];finals=[];initial=None
 with (roots/'energy49-phase-parents.txt').open()as lines:
  for line in lines:
   h=line.split();assert h[0]=='PHASE_PARENT49'and len(h)==10;stage,ns,np,si,ss,ps=map(int,h[1:7]);flags=h[7:];assert stage in [0,1,2,3,4]
   f=next(lines).split();assert f[0]=='PHASE_FORCING49'and len(f)==11;snow,rain,snow_t,rain_t,heat,sub,ret,liquid,ice,t=map(float,f[1:]);assert[snow,rain,snow_t,rain_t,ret,liquid,ice,t]==[0,0,-5,15,0,0,.01,-5]
   if stage==0:
    assert initial is None and ns==np==si==0 and flags[0]=='T';raw=(roots/'energy49-initial-phase.bin').read_bytes();r=Record(raw);initial=r.phase();assert r.at==len(raw)and initial['status']==0;near(initial['candidate'],graph(EX(ice),inventory([liquid,ice,t],2100),2100,-50,50));continue
   if stage==1:
    serial+=1;assert ns==serial and np==phase_serial;request=read_request(lines);result=read_result(lines,len(request['dz']));assert result['produced']and ss==0 and flags[1]=='T';cells(request,result['temperature']);soils[serial]=(request,result);continue
   phase_serial+=1;assert np==phase_serial and ns==serial
   raw=(roots/f'energy49-phase-parent-{np}.bin').read_bytes();p=Record(raw).result();assert p['status']==ps and p['candidate_available']==(flags[2]=='T')
   inp=dict(cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=liquid,ice=ice,t=t,tk=1,snow=snow,rain=rain,snow_t=snow_t,rain_t=rain_t,heat=heat,subl=sub,retention=ret,fk=1,fo=1,sk=1,rk=1)
   proof=qualify_phase(dict(name=f'actual-original-water49-parent{np}',status=ps,input=inp),p)
   if stage==3:assert not p['candidate_available']and ps in [3305,3306];role='UNAVAILABLE_CALORIC_OR_SUBLIMATION_RANGE_NO_SOIL_CALL'
   elif stage==4:assert ps==0 and p['candidate_available']and sum(p['candidate'][:2])>0;role='ACTUAL_PRODUCED_PHASE_OUTSIDE_COMPLETE_DRAIN_BRANCH_NO_SOIL_CALL'
   else:
    assert stage==2 and ps==0 and p['candidate']==[0,0,0]and not p['temperature_available'];q,r=soils[serial];ts=EX(p['heated'][2]);assert q['water_boundary_t'][0]==q['contact_t'][0]==float(ts)==p['liquid_export_t'];a=dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],rec['atmos']));qa,_=atmosphere(a,ts);contact=10000*EX(q['contact'][0])*(EX(r['temperature'][0])-ts);closure=EX(heat)-qa-contact
    role='ACTUAL_COMPLETE_LIQUID_SOIL_THERMAL_PARENT';proof['independent_phase_source_closure_J_m2']=str(closure)
    if same(normalize(p),cache['phase'])and r==rec['r']and q==rec['c']:
     assert abs(closure)<=TARGET;assert abs(10*EX(q['water_face'][0])-EX(p['liquid_export']))<=MASS;finals.append((np,raw,p))
   roles[role]=roles.get(role,0)+1;proofs.append(dict(ordinal=np,stage=stage,status=ps,role=role,independent=proof))
 assert initial is not None and len(finals)==1
 assert [cache[k]for k in ['initial_calls','soil_calls','phase_calls']]==[1,serial,phase_serial]
 case=dict(cp=2100.,tmin=-50.,tmax=50.,liquid=0.,ice=.01,t=-5.,k=rec['c']['contact'][0],**dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],rec['atmos'])))
 ideal=ideal_complete(case,rec['c'],finals[0][2]);return dict(actual_initial_parents=1,actual_soil_parents=serial,actual_phase_parents=phase_serial,roles=roles,independent_dense_complete_graph=ideal,parents=proofs,original_final_phase_sha256=H(finals[0][1]))
def inspect(directory,output):
 scope=check();start=time.monotonic();execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['status']=='ACTUAL_NEW_INTERNAL_LIQUID_SOIL_APPLICATION_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING';binding=json.loads((directory/'BINDING.json').read_bytes());assert H(json.dumps(binding,sort_keys=True,separators=(',',':')).encode())==execution['binding_sha256'];records={};days={};maxcell=D(0);maxstep=D(0);maxprefix=D(0);maxmass=D(0)
 with localcontext()as ctx:
  ctx.prec=100;origin=ext=wm=wext=None;previous=None;phase_words=None;phase_stock=inventory([0.,.01,-5.],2100)/10000
  if execution['start_day']:
   initial=native_body((directory/'origin/macro.bin').read_bytes());assert initial['identity']==execution['binding_sha256'];origin,ext,wm,wext=[initial[k]for k in ['origin','exterior','water_origin','water_exterior']];previous=(initial['water'],initial['temperature']);phase_words=initial['phase_words'];phase_stock=D(0)
  with (directory/'original/energy49-steps.txt').open()as rows:
   for clock,dt,c,r in frames(directory/'original/energy08-trace.txt'):
    assert r['produced'];h=next(rows).split();assert h[0]=='STEP49'and len(h)==7;index,kind,calls,day=map(int,h[1:5]);assert index not in records and list(map(float,h[5:]))==[clock,dt]and kind in [1,2]
    ah=next(rows).split();ph=next(rows).split();oh=next(rows).split();assert ah[0]=='ATMOS49'and ph[0]=='PORTS49'and oh[0]=='ORIGIN49';a=list(map(float,ah[1:]));ports=list(map(float,ph[1:]));assert a==[18000000*dt,25920000*dt,86400*dt,.15,.98,5.67e-8,432000*dt,15];qc=read_request(rows);rr=read_result(rows,len(c['dz']));assert c==qc and r==rr
    melt,sub,peva,evap,runoff,ts,planned,planned_vapor=ports;assert runoff==0 and c['contact'][0]==.01*dt and c['contact_t'][0]==c['water_boundary_t'][0]==ts
    if previous is not None:assert(c['water0'],c['temperature0'])==previous
    u0=stock(c,c['water0'],c['temperature0'])+phase_stock;u1=stock(c,c['water1'],r['temperature']);maxcell=max(maxcell,cells(c,r['temperature']));actual_body=(directory/f'original/energy49-step-{index}.bin').read_bytes();state=owner(actual_body);assert state['steps']==index and state['kind']==kind and state['clock']==clock+dt and state['identity']==execution['binding_sha256'];assert state['water']==c['water1']and state['temperature']==r['temperature']and state['phase']==[0,0,0]and not state['available']and state['phase_steps']==1
    if phase_words is None:phase_words=state['phase_words']
    assert phase_words==state['phase_words'];cache=state['phase_cache'];assert cache['produced']and cache['internal_receiver_validated']and cache['empty_phase_after']and cache['status']==0
    wrow=[0.,15.,evap,0.,.01*dt];w=water(dict(atmosphere=a,bare_water=wrow));af=fields(dict(atmosphere=a,bare_water=wrow))
    if kind==1:
     assert index==1 and phase_stock!=0 and evap==0 and abs(EX(planned_vapor)-10*EX(peva)*EX(dt))<D('1e-20');assert abs(10*EX(melt)*EX(dt)-EX(planned))<MASS and abs(10*EX(sub)*EX(dt)-EX(planned_vapor))<MASS
     p=cache['phase'];liquid=p['liquid_export'];vapor=p['vapor_export'];assert abs(EX(liquid)-EX(planned))<=MASS and abs(EX(vapor)-EX(planned_vapor))<=MASS
     atm=dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],a));qa,_=atmosphere(atm,EX(ts));receive=EX(c['water_cp'])*EX(c['water_face'][0])*EX(ts);drain=EX(liquid)*4180*EX(ts);ve=EX(vapor)*(2501000+1819*EX(p['vapor_export_t']));q=exterior(c,r['temperature'])-receive+(qa-ve)/10000
     assert abs(10*EX(c['water_face'][0])-EX(liquid))<=MASS and abs(10000*receive-drain)<=D('1e-5')
     wx=10*(-EX(c['water_face'][-1])+sum((EX(i)-EX(o)for i,o in zip(c['water_in'],c['water_out'])),D(0)))-EX(vapor)
     assert state['bare_cache']['steps']==0 and state['bare_cache']['energy_exterior']==0
    else:
     assert phase_stock==0 and state['bare_cache']['soil']==r and state['bare_cache']['bare'][0]==ts
     delta,q,gap,parts,air=full(c,w,af,r['temperature'],EX(ts));fresh=skin(c,dict(w,radiation=float((sum(parts[:2])-parts[2])/10000)),list(map(EX,r['temperature'])),EX(ts));assert abs(fresh)<=LIMIT
     wx=10*(-EX(c['water_face'][-1])+sum((EX(i)-EX(o)for i,o in zip(c['water_in'],c['water_out'])),D(0))-EX(evap))
    if origin is None:origin=u0;ext=D(0);wm=10*sum((EX(d)*EX(v)for d,v in zip(c['dz'],c['water0'])),D(0))+EX(.01);wext=D(0)
    ext+=q;wext+=wx;prefix=u1-origin-ext;mass=10*sum((EX(d)*EX(v)for d,v in zip(c['dz'],c['water1'])),D(0))-wm-wext;gap=u1-u0-q
    true=[u0,u1,q,gap,origin,ext,prefix,mass,wx];observed=list(map(D,oh[1:]));assert len(observed)==9 and all(abs(x-y)<D('1e-25')for x,y in zip(observed,true)),(index,observed,true);assert abs(gap)<=LIMIT and abs(prefix)<=LIMIT and abs(mass)<=MASS
    for key,value in [('origin',origin),('exterior',ext),('water_origin',wm),('water_exterior',wext)]:assert abs(state[key]-value)<D('1e-25')
    if day not in days:days[day]=dict(start=u0,exterior_start=ext-q,count=0,elapsed=D(0))
    days[day].update(count=days[day]['count']+1,elapsed=days[day]['elapsed']+EX(dt),end=u1,exterior=ext,last=index,clock_end=clock+dt,body=actual_body)
    records[index]=dict(c=c,r=r,clock=clock,dt=dt,calls=calls,day=day,kind=kind,atmos=a,w=w,fields=af,state=state);previous=(c['water1'],r['temperature']);phase_stock=D(0);maxstep=max(maxstep,abs(gap));maxprefix=max(maxprefix,abs(prefix));maxmass=max(maxmass,abs(mass))
   assert next(rows,None)is None
  assert len(days)==execution['accepted_days'];phaseproof=phase_parents(directory,records[1],records[1]['state']['phase_cache'])if 1 in records else None
  bareproof=read_bare(directory,records,execution);maxcell=max(maxcell,D(bareproof['maximum_cell_J_cm2']));daily_reports=[]
  for day,d in days.items():
   calendar=37385.+day;assert abs(d['elapsed']-1)<=D(128)*D(2)**-52 and abs(EX(d['clock_end'])-EX(calendar))<=EX((d['count']+1)*math.ulp(calendar));gap=d['end']-d['start']-d['exterior']+d['exterior_start'];assert abs(gap)<=LIMIT
   ns=native(directory/f'accepted-column-1-day-{day}.zip');assert ns['days']==day and ns['clock']==calendar and ns['steps']==d['last']and ns['identity']==execution['binding_sha256'];expected=bytearray(d['body']);struct.pack_into('<d',expected,17*8,calendar);at=expected.index(b'S5TW4701');struct.pack_into('<d',expected,at+40,calendar);assert bytes(expected)==ns['payload']
   row=(directory/f'original/energy49-day-{day}.txt').read_text().split();assert row[:3]==['DAY49',str(day),str(d['count'])]and float(row[3])==calendar;assert all(abs(x-y)<D('1e-25')for x,y in zip(map(D,row[4:8]),[d['end'],origin,d['exterior'],gap]))
   daily_reports.append(dict(day=day,steps=d['count'],actual_duration_days=str(d['elapsed']),fresh_daily_J_cm2=str(gap),complete_all_native_words_exact_except_explicit_calendar_canonicalization=True,payload_sha256=H(ns['payload'])))
  bareproof.pop('best');bareproof['parent_counts']={str(k):v for k,v in bareproof['parent_counts'].items()}
  result=dict(status='INDEPENDENT_100_DIGIT_ACTUAL_ORIGINAL_WATER_INTERNAL_LIQUID_PHASE_TO_BARE_ALL_CELLS_PARENTS_FULL_ORIGIN_AND_NATIVE_PASS',actual_reader_source=scope['actual_source'],actual_execution_source=execution['actual_runtime_source'],actual_build_source=binding['build']['actual_source'],thermal_steps=len(records),maximum_cell_J_cm2=str(maxcell),maximum_interval_J_cm2=str(maxstep),maximum_combined_full_origin_J_cm2=str(maxprefix),maximum_combined_mass_kg_m2=str(maxmass),phase_proof=phaseproof,bare_proof=bareproof,days=daily_reports,read_seconds=time.monotonic()-start,compiler_calls=0,model_calls=0,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k not in ['phase_proof','bare_proof','days']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();inspect(a.run,a.output)
