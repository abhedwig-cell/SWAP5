"""Independent actual E08 cells, open phase parents and native origin energy."""
import argparse,hashlib,json,pathlib,struct,sys,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
from tests.nomacro_energy30.read_application import stock,reference
from tests.nomacro_energy33.reference import Record,qualify,inventory
H=lambda b:hashlib.sha256(b).hexdigest();ex=D.from_float
def read_native(body):
 assert body[:8]==b'S5EW4301' and body.count(b'S5SE4301')==1
 offset=body.index(b'S5SE4301');header=struct.Struct('<8s64sii4d');magic,binding,n,days,origin,clock,snow,liquid=header.unpack_from(body,offset)
 assert 0<n<=1000 and days>=0 and origin+days==clock
 def quad(b):
  value=int.from_bytes(b,'little');sign=-1 if value>>127 else 1;e=value>>112&32767;f=value&((1<<112)-1)
  assert e not in (0,32767) or value==0
  return D(0) if value==0 else D(sign)*D((1<<112)+f)*D(2)**(e-16383-112)
 cursor=offset+header.size;ledger=[quad(body[cursor+i*16:cursor+(i+1)*16]) for i in range(7)];cursor+=112
 phase=list(struct.unpack_from('<3d',body,cursor));cursor+=24;known=struct.unpack_from('<i',body,cursor)[0];cursor+=4
 assert known in (0,1) and len(body)==cursor+16*n
 values=struct.unpack_from('<'+str(2*n)+'d',body,cursor)
 return dict(binding=binding.decode(),n=n,days=days,origin=origin,clock=clock,snow=snow,liquid=liquid,phase=phase,phase_temperature_available=bool(known),soil_origin=ledger[0],phase_origin=ledger[1],soil_external=ledger[2],phase_external=ledger[3],phase_mass_origin=ledger[4],phase_mass_external=ledger[5],vapor_cumulative=ledger[6],water=list(values[:n]),temperature=list(values[n:]))
def native(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  mf=json.loads(z.read('checkpoint.json'))
  for n,pin in mf['files'].items():assert H(z.read(n))==pin
  return read_native(z.read('macro.bin'))

class OpenStream(Record):
 def result(self):
  from tests.nomacro_energy33.reference import RFIELDS,LFIELDS
  r={k:self.one(t) for k,t in [('status','i'),('parent_status','i'),('completed_stages','i'),('candidate_available','l'),('export_available','l')]}
  r['candidate']=[self.one('d') for _ in range(3)];r['temperature_available']=self.one('l')
  for k in ['mixed','after_sublimation','heated']:r[k]=[self.one('d') for _ in range(3)]
  for k in ['liquid_export','liquid_export_t','vapor_export','vapor_export_t','full_mass_residual','full_energy_residual','allocated_sublimation_heat','remaining_heat','mix_reference_mass','mix_reference_heat']:r[k]=self.one('d')
  for k in ['mix','sublimation','drain']:r[k+'_request']=self.request()
  for k in ['mix','sublimation','drain']:r[k+'_ledger']=self.ledger()
  for k in ['mix_inverse','thermal_inverse']:r[k]=self.phase()
  return r

def read(directory,forcing,output):
 cfg=forcing.read_text().splitlines();assert cfg[0]=='ENERGY43_RADIATIVE_OPEN_PHASE_SOIL_V1' and cfg[4]=='0.01'
 cp,tmin,tmax=map(float,cfg[5].split());initial_t,retention=map(float,cfg[7].split());assert int(cfg[8])==3
 prescribed={int(s.split()[0]):list(map(float,s.split()[1:])) for s in cfg[9:12]}
 assert prescribed=={d:[0.,0.,0.,1.,1.,1.,0.] for d in [1,2,3]}
 optical=list(map(float,cfg[12].split()));assert optical==[14000000.,25920000.,.8,.98,5.67e-8,432000.]
 phase_packets=OpenStream((directory/'original/energy43-phase-intervals.bin').read_bytes())
 execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['status']=='EXECUTED_INDEPENDENT_QUALIFICATION_PENDING'
 data=list(frames(directory/'original/energy08-trace.txt'));contacts=(directory/'original/energy43-contact-steps.txt').read_text().splitlines();assert len(contacts)==len(data);lines=(directory/'original/energy43-days.txt').read_text().splitlines();count_days=execution['end_day']-execution['start_day'];assert len(lines)==3*count_days
 rows=[];cursor=0;previous=None;maximum_cell=D(0)
 with localcontext() as ctx:
  ctx.prec=100;eps=D(2)**-52
  if execution['start_day']:
   origin=read_native((directory/'origin/macro.bin').read_bytes());initial=origin['soil_origin']+origin['phase_origin'];external=origin['soil_external']+origin['phase_external'];previous_phase=origin['phase']
  else:origin=None;initial=None;external=D(0);previous_phase=None
  for day in range(execution['start_day']+1,execution['end_day']+1):
   h=lines[3*len(rows)].split();assert h[:2]==['E43_OBSERVED_DAY',str(day)];count=int(h[2]);clock,s0,l0,s1,l1,reported_water,reported_duration,export,export_t,vapor,vapor_t=map(float,h[3:]);assert count>0
   raw=list(map(float,(directory/f'original/energy43-phase-input-{day}.txt').read_text().split()));assert len(raw)==13
   pcp,plo,phi,liquid0,ice0,phase_t,snowfall,rain,snow_t,rain_t,heat,sub,ratio=raw
   assert [pcp,plo,phi,ratio]==[cp,tmin,tmax,retention]
   assert [snow_t,rain_t,heat]==[prescribed[day][1],prescribed[day][2],prescribed[day][0]]
   assert [snowfall,rain,sub]==[0.,0.,0.]
   demand=list(map(float,(directory/f'original/energy43-original-demand-{day}.txt').read_text().split()))
   assert len(demand)==6 and demand[0]==.025 and min(demand[:3])>=0 and demand[3:]==[0.,0.,0.]
   assert sub==0. and heat==prescribed[day][0]
   p0=[liquid0,ice0,phase_t]
   if previous_phase is not None:assert p0==previous_phase
   elif day==1:assert p0==[0.,30.,initial_t]
   assert abs(10*ex(s0)-ex(liquid0)-ex(ice0))<=D('1e-12') and abs(10*ex(l0)-ex(liquid0))<=D('1e-12')
   phase=Record((directory/f'original/energy43-phase-{day}.bin').read_bytes()).result()
   c=dict(cp=cp,tmin=tmin,tmax=tmax,known=1,owner=1,liquid=liquid0,ice=ice0,t=phase_t,tk=int(liquid0+ice0>0),snow=snowfall,rain=rain,snow_t=snow_t,rain_t=rain_t,heat=heat,subl=sub,retention=retention,fk=1,fo=1,sk=1,rk=1)
   phase_report=qualify(dict(name='actual-application-day-'+str(day),status=0,input=c),phase)
   p1=phase['candidate'];assert [export,export_t,vapor,vapor_t]==[phase[k] for k in ['liquid_export','liquid_export_t','vapor_export','vapor_export_t']]
   assert vapor==0.
   assert p1[1]>0 and p1[0]>=0
   if day==1:assert p1==[0.,30.,-5.] and export==0
   if day==3:assert export>0 and export_t==0
   contact_phase=p1[:];contact_into_phase=D(0);maximum_contact_phase_residual=D(0)
   duration=water=net=join=bottom_energy=atmosphere_net=actual_vapor_mass=actual_vapor_energy=D(0);atmospheric_parts=[D(0)]*4;first=last=None;day_cell=D(0)
   for ordinal,(time,dt,q,r) in enumerate(data[cursor:cursor+count],1):
    assert clock-1<=time<clock and dt>0 and r['produced']
    if previous is not None:
     assert q['water0']==previous[2]['water1'] and q['temperature0']==previous[3]['temperature']
     assert all(q[k]==previous[2][k] for k in ['dz','porosity','solid','water_cp','gas_cp','reference'])
    if last is not None:assert time==last[0]+last[1]
    assert q['heat_into']==[0.,0.] and q['contact'][0]>=0. and q['contact'][1]>0. and q['water_boundary_t'][0]==export_t
    import math
    from datetime import date
    origin_clock=(date(2002,5,10)-date(1899,12,31)).days
    endpoint=time+dt;fraction=min(3.,max(0.,endpoint-origin_clock)) # Original AFGEN endpoint hold, no extrapolation
    segment=min(2,int(fraction));part=fraction-segment;wanted=[5,10,5,10][segment]+(5 if segment%2==0 else -5)*part
    assert abs(ex(q['contact_t'][1])-ex(wanted))<=8*ex(math.ulp(wanted)),(time,dt,q['contact_t'][1],wanted)
    bottom_energy+=ex(q['contact'][1])*(ex(q['contact_t'][1])-ex(r['temperature'][-1]))
    h=contacts[cursor+ordinal-1].split();assert len(h)==28 and h[:2]==['E43_CONTACT_STEP',str(ordinal)]
    active=int(h[2]);assert active in (0,1)
    ct,cdt,l0c,i0c,t0c,l1c,i1c,t1c,k,contact_t,into_phase,rounding,law,qa_report,s_report,l_report,o_report,h_report,atmos_law,vm,vt,ld,ve_report,mass_report,energy_report=map(float,h[3:])
    assert [ct,cdt]==[time,dt] and [l0c,i0c,t0c]==contact_phase
    assert min(l0c,i0c,l1c,i1c)>=0 and abs(ex(l0c)+ex(i0c)-ex(l1c)-ex(i1c)-ex(vm))<=D('1e-12')
    assert bool(active)==bool(l0c+i0c)
    for liquid,ice,temperature in [(l0c,i0c,t0c),(l1c,i1c,t1c)]:
     if liquid>0 and ice>0:assert temperature==0
     elif ice>0:assert temperature<=0
     elif liquid>0:assert temperature>=0
     else:assert temperature==0
    assert k==q['contact'][0]==(dt*.01 if active else 0.) and contact_t==q['contact_t'][0]
    assert active==1 and i0c>0 and i1c>0
    contact_soil=ex(k)*(ex(contact_t)-ex(r['temperature'][0]))
    physical_contact=-contact_soil*10000
    assert abs(ex(into_phase)-physical_contact)<=4*ex(math.ulp(into_phase))
    from tests.nomacro_energy39.reference import atmosphere
    f=dict(shortwave=optical[0]*dt,longwave=optical[1]*dt,albedo=optical[2],emissivity=optical[3],sigma=optical[4],air_contact=optical[5]*dt,seconds=86400.*dt,air_t=0.)
    qa,parts=atmosphere(f,ex(t1c));used,used_parts=atmosphere(f,ex(contact_t))
    assert max(abs(ex(a)-b) for a,b in zip([s_report,l_report,o_report,h_report],parts))<=D('1e-5')/16
    assert abs(ex(qa_report)-qa)<=D('1e-5')/16 and abs(ex(atmos_law)-(qa-used))<=D('1e-5')/16
    ve=ex(vm)*(2501000+1819*ex(vt));assert vm==(10*demand[0])*dt and vm>0 and ld==0
    assert abs(ex(ve_report)-ve)<=D('1e-5')/16
    phase_closed=(inventory([l1c,i1c,t1c],cp)-inventory([l0c,i0c,t0c],cp))-physical_contact-qa+ve
    law_fresh=ex(k)*10000*(ex(t1c)-ex(contact_t))-(qa-used)
    assert abs(phase_closed)<=D('1e-5') and abs(law_fresh)<=D('1e-5') and abs(ex(rounding))<=D('1e-5')
    assert abs(ex(law)-law_fresh)<=D('1e-5')
    packet=phase_packets.result();assert packet['status']==0 and packet['candidate_available'] and packet['candidate']==[l1c,i1c,t1c]
    assert packet['vapor_export']==vm and packet['vapor_export_t']==vt and packet['liquid_export']==0
    actual_heat=ex(packet['thermal_inverse']['ledger']['net_energy'][0])+ex(packet['allocated_sublimation_heat'])
    assert abs(actual_heat-ex(float(used+physical_contact)))<=D('1e-5')/16
    control=dict(cp=cp,tmin=tmin,tmax=tmax,known=1,owner=1,liquid=l0c,ice=i0c,t=t0c,tk=1,snow=0.,rain=0.,snow_t=0.,rain_t=0.,heat=float(used+physical_contact),subl=vm,retention=1.,fk=1,fo=1,sk=0,rk=0)
    semantic=qualify(dict(name='actual-application-interval-'+str(cursor+ordinal),status=0,input=control),packet)
    from tests.nomacro_energy42.reference import joint
    jc=dict(cp=cp,tmin=tmin,tmax=tmax,k=k,retention=1.,shortwave=f['shortwave'],longwave=f['longwave'],seconds=f['seconds'],albedo=f['albedo'],emissivity=f['emissivity'],sigma=f['sigma'],air_contact=f['air_contact'],air_t=f['air_t'])
    joint(jc,q,packet)
    actual_vapor_mass+=ex(vm);actual_vapor_energy+=ve
    atmosphere_net+=qa
    atmospheric_parts=[a+b for a,b in zip(atmospheric_parts,parts)]
    contact_phase=[l1c,i1c,t1c];contact_into_phase+=physical_contact;maximum_contact_phase_residual=max(maximum_contact_phase_residual,abs(phase_closed))

    assert not any(q['gas_face']) and q['water_face'][0]>=0
    assert all(not q[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active'])
    ref=reference.solve(q,r['temperature']);res=list(map(D,ref['cell_residual']));local=max(map(abs,res))
    assert local<=D('1e-9') and abs(D(ref['column_residual']))<=D('1e-9')
    for actual,wanted in zip(r['residual'],res):assert abs(ex(actual)-wanted)<=D('1e-9')
    day_cell=max(day_cell,local);maximum_cell=max(maximum_cell,local)
    internal=ex(q['water_cp'])*ex(q['water_face'][0])*ex(export_t)
    duration+=ex(dt);water+=ex(q['water_face'][0]);net+=D(ref['external_energy'])-internal-contact_soil;join+=internal
    if first is None:first=(time,dt,q,r)
    last=(time,dt,q,r);previous=last
   cursor+=count;assert first is not None and last is not None
   assert abs(duration-1)<=128*eps and abs(duration-ex(reported_duration))<=D('1e-14')
   assert abs(water-ex(export)/10)<=D('1e-12') and abs(water-ex(reported_water))<=D('1e-14')
   outgoing=ex(export)*4180*ex(export_t)/10000;assert abs(outgoing-join)<=D('1e-9')
   soil0=stock(first[2],first[2]['water0'],first[2]['temperature0']);soil1=stock(last[2],last[2]['water1'],last[3]['temperature'])
   p1=contact_phase
   assert abs(10*ex(s1)-ex(p1[0])-ex(p1[1]))<=D('1e-12') and abs(10*ex(l1)-ex(p1[0]))<=D('1e-12')
   phase0=inventory(p0,cp)/10000;phase1=inventory(p1,cp)/10000
   incoming=(ex(snowfall)*(-333580+ex(cp)*ex(snow_t))+ex(rain)*4180*ex(rain_t))
   phase_external=(incoming+ex(heat)-ex(vapor)*(2501000+1819*ex(vapor_t))+atmosphere_net-actual_vapor_energy)/10000
   soil_residual=soil1-soil0-net-join+contact_into_phase/10000;phase_residual=phase1-phase0-phase_external+outgoing-contact_into_phase/10000
   day_residual=(soil1-soil0)+(phase1-phase0)-net-phase_external
   if initial is None:initial=soil0+phase0
   external+=net+phase_external;period=soil1+phase1-initial-external
   assert max(map(abs,[soil_residual,phase_residual,day_residual,period]))<=D('1e-9')
   n=native(directory/f'accepted-column-1-day-{day}.zip');assert n['clock']==clock and n['days']==day and n['snow']==s1 and n['liquid']==l1 and abs(10*ex(n['snow'])-ex(p1[0])-ex(p1[1]))<=D('1e-12') and abs(10*ex(n['liquid'])-ex(p1[0]))<=D('1e-12')
   assert n['binding']==execution['binding_sha256'] and n['water']==last[2]['water1'] and n['temperature']==last[3]['temperature']
   mass_external=ex(snowfall)+ex(rain)-ex(export)-actual_vapor_mass
   day_mass=ex(p1[0])+ex(p1[1])-ex(p0[0])-ex(p0[1])-mass_external
   period_mass=ex(p1[0])+ex(p1[1])-n['phase_mass_origin']-n['phase_mass_external']
   assert abs(day_mass)<=D('1e-12') and abs(period_mass)<=D('1e-12') and n['phase_mass_origin']==30
   prior_vapor=origin['vapor_cumulative'] if origin else (D(0) if not rows else D(rows[-1]['cumulative_vapor_kg_m2']))
   assert abs(n['vapor_cumulative']-prior_vapor-actual_vapor_mass)<=D('1e-12')
   assert abs(actual_vapor_mass-10*ex(demand[0])*duration)<=D('1e-12')
   mass_line=list(map(D,lines[3*len(rows)+2].split()[1:]));assert len(mass_line)==9
   previous_mass_external=n['phase_mass_external']-mass_external
   for a,b in zip(mass_line,[actual_vapor_mass,actual_vapor_energy/10000,mass_external,day_mass,period_mass,n['phase_mass_origin'],previous_mass_external,prior_vapor,ex(demand[0])]):assert abs(a-b)<=D('1e-9')
   assert n['phase']==p1 and n['phase_temperature_available']==bool(p1[0]+p1[1])
   assert abs(n['soil_origin']+n['phase_origin']-initial)<=D('1e-9') and abs(n['soil_external']+n['phase_external']-external)<=D('1e-9')
   from_origin=soil1+phase1-n['soil_origin']-n['phase_origin']-n['soil_external']-n['phase_external'];assert abs(from_origin)<=D('1e-9')
   published=list(map(D,lines[3*len(rows)+1].split()[1:]));assert len(published)==12
   for a,b in zip(published,[soil0,soil1,phase0,phase1,net,phase_external,join,outgoing,day_residual,from_origin,n['soil_origin'],n['phase_origin']]):assert abs(a-b)<=D('1e-9')
   assert bottom_energy!=0
   rows.append(dict(day=day,thermal_steps=count,actual_atmosphere_J_m2=str(atmosphere_net),actual_atmospheric_parts_J_m2=list(map(str,atmospheric_parts)),actual_prescribed_bottom_heat_J_cm2=str(bottom_energy),internal_contact_into_phase_J_m2=str(contact_into_phase),maximum_per_step_phase_energy_residual_J_m2=str(maximum_contact_phase_residual),actual_interval_vapor_kg_m2=str(actual_vapor_mass),actual_interval_vapor_energy_J_m2=str(actual_vapor_energy),cumulative_vapor_kg_m2=str(n['vapor_cumulative']),full_phase_mass_residual_kg_m2=str(period_mass),original_sublimation_demand_cm_day=demand[0],phase0=p0,phase1=p1,liquid_export_kg_m2=export,liquid_export_temperature=export_t,independent_soil_residual_J_cm2=str(soil_residual),independent_phase_residual_J_cm2=str(phase_residual),independent_day_residual_J_cm2=str(day_residual),independent_origin_prefix_residual_J_cm2=str(from_origin),maximum_cell_residual_J_cm2=str(day_cell),independent_open_phase=phase_report));previous_phase=p1
  assert cursor==len(data) and phase_packets.at==len(phase_packets.body)
  from tests.nomacro_energy43.read_parents import read as read_parents
  parents=read_parents(directory,forcing)
  result=dict(actual_all_parent_report=parents,status='INDEPENDENT_ACTUAL_RADIATIVE_OPEN_PHASE_ORIGINAL_WATER_EVERY_CELL_CALORIC_GRAPH_SIGNED_ATMOSPHERE_FULL_DAY_AND_NATIVE_ORIGIN_PASS',days=rows,thermal_steps=len(data),maximum_cell_J_cm2=str(maximum_cell),maximum_full_origin_prefix_J_cm2=str(max(D(r['independent_origin_prefix_residual_J_cm2']).copy_abs() for r in rows)),forcing_sha256=H(forcing.read_bytes()),soil_trace_sha256=H((directory/'original/energy08-trace.txt').read_bytes()),full_phase_parents_and_actual_outgoing_donors_independently_rebuilt=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 result['actual_reader_source']=__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='days'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['directory','forcing','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();read(a.directory,a.forcing,a.output)
