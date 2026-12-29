"""Independent actual E08 cells, open phase parents and native origin energy."""
import argparse,hashlib,json,pathlib,struct,sys,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
from tests.nomacro_energy30.read_application import stock,reference
from tests.nomacro_energy33.reference import Record,qualify,inventory
H=lambda b:hashlib.sha256(b).hexdigest();ex=D.from_float
def read_native(body):
 assert body[:8]==b'S5EW3501' and body.count(b'S5SE3501')==1
 offset=body.index(b'S5SE3501');header=struct.Struct('<8s64sii4d');magic,binding,n,days,origin,clock,snow,liquid=header.unpack_from(body,offset)
 assert 0<n<=1000 and days>=0 and origin+days==clock
 def quad(b):
  value=int.from_bytes(b,'little');sign=-1 if value>>127 else 1;e=value>>112&32767;f=value&((1<<112)-1)
  assert e not in (0,32767) or value==0
  return D(0) if value==0 else D(sign)*D((1<<112)+f)*D(2)**(e-16383-112)
 cursor=offset+header.size;ledger=[quad(body[cursor+i*16:cursor+(i+1)*16]) for i in range(4)];cursor+=64
 phase=list(struct.unpack_from('<3d',body,cursor));cursor+=24;known=struct.unpack_from('<i',body,cursor)[0];cursor+=4
 assert known in (0,1) and len(body)==cursor+16*n
 values=struct.unpack_from('<'+str(2*n)+'d',body,cursor)
 return dict(binding=binding.decode(),n=n,days=days,origin=origin,clock=clock,snow=snow,liquid=liquid,phase=phase,phase_temperature_available=bool(known),soil_origin=ledger[0],phase_origin=ledger[1],soil_external=ledger[2],phase_external=ledger[3],water=list(values[:n]),temperature=list(values[n:]))
def native(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  mf=json.loads(z.read('checkpoint.json'))
  for n,pin in mf['files'].items():assert H(z.read(n))==pin
  return read_native(z.read('macro.bin'))
def read(directory,forcing,output):
 cfg=forcing.read_text().splitlines();assert cfg[0]=='ENERGY35_OPEN_PHASE_WARM_SOIL_V1' and cfg[4]=='0'
 cp,tmin,tmax=map(float,cfg[5].split());initial_t,retention=map(float,cfg[7].split());assert int(cfg[8])==2
 prescribed={int(s.split()[0]):list(map(float,s.split()[1:])) for s in cfg[9:]}
 assert prescribed=={day:[708996.25,0.,0.,1.,1.,1.,0.] for day in (1,2)}
 execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['status']=='EXECUTED_INDEPENDENT_QUALIFICATION_PENDING'
 data=list(frames(directory/'original/energy08-trace.txt'));lines=(directory/'original/energy35-days.txt').read_text().splitlines();count_days=execution['end_day']-execution['start_day'];assert len(lines)==2*count_days
 rows=[];cursor=0;previous=None;maximum_cell=D(0)
 with localcontext() as ctx:
  ctx.prec=100;eps=D(2)**-52
  if execution['start_day']:
   origin=read_native((directory/'origin/macro.bin').read_bytes());initial=origin['soil_origin']+origin['phase_origin'];external=origin['soil_external']+origin['phase_external'];previous_phase=origin['phase']
  else:origin=None;initial=None;external=D(0);previous_phase=None
  for day in range(execution['start_day']+1,execution['end_day']+1):
   h=lines[2*len(rows)].split();assert h[:2]==['E35_OBSERVED_DAY',str(day)];count=int(h[2]);clock,s0,l0,s1,l1,reported_water,reported_duration,export,export_t,vapor,vapor_t=map(float,h[3:]);assert count>0
   raw=list(map(float,(directory/f'original/energy35-phase-input-{day}.txt').read_text().split()));assert len(raw)==13
   pcp,plo,phi,liquid0,ice0,phase_t,snowfall,rain,snow_t,rain_t,heat,sub,ratio=raw
   assert [pcp,plo,phi,ratio]==[cp,tmin,tmax,retention]
   assert [snow_t,rain_t,heat]==[prescribed[day][1],prescribed[day][2],prescribed[day][0]]
   assert [snowfall,rain,sub]==[0.,0.,.25]
   demand=list(map(float,(directory/f'original/energy35-original-demand-{day}.txt').read_text().split()))
   assert demand==[.025,.025,.03125,0.,0.,0.]
   assert sub==10*demand[0] and heat==.25*((2501000+1819*(-5))-(-333580+2100*(-5)))
   p0=[liquid0,ice0,phase_t]
   if previous_phase is not None:assert p0==previous_phase
   elif day==1:assert p0==[0.,5.,initial_t]
   assert abs(10*ex(s0)-ex(liquid0)-ex(ice0))<=D('1e-12') and abs(10*ex(l0)-ex(liquid0))<=D('1e-12')
   phase=Record((directory/f'original/energy35-phase-{day}.bin').read_bytes()).result()
   c=dict(cp=cp,tmin=tmin,tmax=tmax,known=1,owner=1,liquid=liquid0,ice=ice0,t=phase_t,tk=int(liquid0+ice0>0),snow=snowfall,rain=rain,snow_t=snow_t,rain_t=rain_t,heat=heat,subl=sub,retention=retention,fk=1,fo=1,sk=1,rk=1)
   phase_report=qualify(dict(name='actual-application-day-'+str(day),status=0,input=c),phase)
   p1=phase['candidate'];assert [export,export_t,vapor,vapor_t]==[phase[k] for k in ['liquid_export','liquid_export_t','vapor_export','vapor_export_t']]
   assert abs(10*ex(s1)-ex(p1[0])-ex(p1[1]))<=D('1e-12') and abs(10*ex(l1)-ex(p1[0]))<=D('1e-12')
   assert p1==[0.,5.-.25*day,-5.] and vapor==.25 and vapor_t==-5. and export==0.
   duration=water=net=join=bottom_energy=D(0);first=last=None;day_cell=D(0)
   for time,dt,q,r in data[cursor:cursor+count]:
    assert clock-1<=time<clock and dt>0 and r['produced']
    if previous is not None:
     assert q['water0']==previous[2]['water1'] and q['temperature0']==previous[3]['temperature']
     assert all(q[k]==previous[2][k] for k in ['dz','porosity','solid','water_cp','gas_cp','reference'])
    if last is not None:assert time==last[0]+last[1]
    assert q['heat_into']==[0.,0.] and q['contact'][0]==0. and q['contact'][1]>0. and q['water_boundary_t'][0]==export_t
    import math
    from datetime import date
    origin_clock=(date(2002,5,1)-date(1899,12,31)).days
    endpoint=time+dt;fraction=min(2.,max(0.,endpoint-origin_clock)) # Original AFGEN endpoint hold, no extrapolation
    wanted=5+5*fraction if fraction<=1 else 10-5*(fraction-1)
    assert abs(ex(q['contact_t'][1])-ex(wanted))<=8*ex(math.ulp(wanted)),(time,dt,q['contact_t'][1],wanted)
    bottom_energy+=ex(q['contact'][1])*(ex(q['contact_t'][1])-ex(r['temperature'][-1]))
    assert not any(q['gas_face']) and q['water_face'][0]>=0
    assert all(not q[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active'])
    ref=reference.solve(q,r['temperature']);res=list(map(D,ref['cell_residual']));local=max(map(abs,res))
    assert local<=D('1e-9') and abs(D(ref['column_residual']))<=D('1e-9')
    for actual,wanted in zip(r['residual'],res):assert abs(ex(actual)-wanted)<=D('1e-9')
    day_cell=max(day_cell,local);maximum_cell=max(maximum_cell,local)
    internal=ex(q['water_cp'])*ex(q['water_face'][0])*ex(export_t)
    duration+=ex(dt);water+=ex(q['water_face'][0]);net+=D(ref['external_energy'])-internal;join+=internal
    if first is None:first=(time,dt,q,r)
    last=(time,dt,q,r);previous=last
   cursor+=count;assert first is not None and last is not None
   assert abs(duration-1)<=128*eps and abs(duration-ex(reported_duration))<=D('1e-14')
   assert abs(water-ex(export)/10)<=D('1e-12') and abs(water-ex(reported_water))<=D('1e-14')
   outgoing=ex(export)*4180*ex(export_t)/10000;assert abs(outgoing-join)<=D('1e-9')
   soil0=stock(first[2],first[2]['water0'],first[2]['temperature0']);soil1=stock(last[2],last[2]['water1'],last[3]['temperature'])
   phase0=inventory(p0,cp)/10000;phase1=inventory(p1,cp)/10000
   incoming=(ex(snowfall)*(-333580+ex(cp)*ex(snow_t))+ex(rain)*4180*ex(rain_t))
   phase_external=(incoming+ex(heat)-ex(vapor)*(2501000+1819*ex(vapor_t)))/10000
   soil_residual=soil1-soil0-net-join;phase_residual=phase1-phase0-phase_external+outgoing
   day_residual=(soil1-soil0)+(phase1-phase0)-net-phase_external
   if initial is None:initial=soil0+phase0
   external+=net+phase_external;period=soil1+phase1-initial-external
   assert max(map(abs,[soil_residual,phase_residual,day_residual,period]))<=D('1e-9')
   n=native(directory/f'accepted-column-1-day-{day}.zip');assert n['clock']==clock and n['days']==day and n['snow']==s1 and n['liquid']==l1
   assert n['binding']==execution['binding_sha256'] and n['water']==last[2]['water1'] and n['temperature']==last[3]['temperature']
   assert n['phase']==p1 and n['phase_temperature_available']==phase['temperature_available']
   assert abs(n['soil_origin']+n['phase_origin']-initial)<=D('1e-9') and abs(n['soil_external']+n['phase_external']-external)<=D('1e-9')
   from_origin=soil1+phase1-n['soil_origin']-n['phase_origin']-n['soil_external']-n['phase_external'];assert abs(from_origin)<=D('1e-9')
   published=list(map(D,lines[2*len(rows)+1].split()[1:]));assert len(published)==12
   for a,b in zip(published,[soil0,soil1,phase0,phase1,net,phase_external,join,outgoing,day_residual,from_origin,n['soil_origin'],n['phase_origin']]):assert abs(a-b)<=D('1e-9')
   assert bottom_energy!=0
   rows.append(dict(day=day,thermal_steps=count,actual_prescribed_bottom_heat_J_cm2=str(bottom_energy),original_sublimation_demand_cm_day=demand[0],phase0=p0,phase1=p1,liquid_export_kg_m2=export,liquid_export_temperature=export_t,independent_soil_residual_J_cm2=str(soil_residual),independent_phase_residual_J_cm2=str(phase_residual),independent_day_residual_J_cm2=str(day_residual),independent_origin_prefix_residual_J_cm2=str(from_origin),maximum_cell_residual_J_cm2=str(day_cell),independent_open_phase=phase_report));previous_phase=p1
  assert cursor==len(data)
  result=dict(status='INDEPENDENT_ACTUAL_SUBLIMATION_PRESCRIBED_BOTTOM_EVERY_CELL_FULL_EXTERNAL_DAY_AND_NATIVE_ORIGIN_PREFIX_PASS',days=rows,thermal_steps=len(data),maximum_cell_J_cm2=str(maximum_cell),maximum_full_origin_prefix_J_cm2=str(max(D(r['independent_origin_prefix_residual_J_cm2']).copy_abs() for r in rows)),forcing_sha256=H(forcing.read_bytes()),soil_trace_sha256=H((directory/'original/energy08-trace.txt').read_bytes()),full_phase_parents_and_actual_outgoing_donors_independently_rebuilt=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='days'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['directory','forcing','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();read(a.directory,a.forcing,a.output)
