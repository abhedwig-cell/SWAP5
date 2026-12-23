"""Independent 100-digit cells, daily phase/energy and whole-period endpoints."""
import argparse,hashlib,importlib.util,json,math,pathlib,struct,sys,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
spec=importlib.util.spec_from_file_location('literal_energy08_residual_reference',ROOT/'reference/soil-energy08/oracle.py')
reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
H=lambda b:hashlib.sha256(b).hexdigest()
def stock(c,w,t):
    ex=D.from_float
    return sum((ex(dz)*(ex(solid)+ex(c['water_cp'])*ex(wi)+ex(c['gas_cp'])*(ex(por)-ex(wi)))*(ex(ti)-ex(c['reference']))
      for dz,solid,por,wi,ti in zip(c['dz'],c['solid'],c['porosity'],w,t)),D(0))
def read_native(body):
    assert body[:8]==b'S5EW3001' and body.count(b'S5SE3001')==1
    offset=body.index(b'S5SE3001');header=struct.Struct('<8s64sii4d')
    magic,binding,n,days,origin,clock,snow,liquid=header.unpack_from(body,offset)
    assert 0<n<=1000 and days>=0 and origin+days==clock
    def quad(b):
        value=int.from_bytes(b,'little');sign=-1 if value>>127 else 1;e=value>>112&32767;f=value&((1<<112)-1)
        assert e not in (0,32767) or value==0
        return D(0) if value==0 else D(sign)*D((1<<112)+f)*D(2)**(e-16383-112)
    cursor=offset+header.size;ledger=[quad(body[cursor+i*16:cursor+(i+1)*16]) for i in range(4)];cursor+=64
    assert len(body)==cursor+16*n
    values=struct.unpack_from('<'+str(2*n)+'d',body,cursor);assert all(map(math.isfinite,values))
    return dict(binding=binding.decode(),nodes=n,days=days,origin=origin,clock=clock,snow=snow,liquid=liquid,
      soil_origin=ledger[0],snow_origin=ledger[1],soil_external=ledger[2],snow_external=ledger[3],water=list(values[:n]),temperature=list(values[n:]))
def native(path):
    with zipfile.ZipFile(path) as z:return read_native(z.read('macro.bin'))
def read(directory,forcing,output):
    execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['status']=='EXECUTED_INDEPENDENT_QUALIFICATION_PENDING'
    data=list(frames(directory/'original/energy08-trace.txt'));lines=(directory/'original/energy30-days.txt').read_text().splitlines()
    assert len(lines)==2*execution['accepted_days'] and data
    cfg=forcing.read_text().splitlines();assert cfg[0]=='ENERGY30_ORIGINAL_DAY_SNOW_SOIL_V1' and cfg[4]=='0'
    prescribed={int(s.split()[0]):list(map(float,s.split()[1:])) for s in cfg[8:]}
    rows=[];cursor=0;previous=None;maximum_cell=D(0);initial=final=external=None;sum_external=D(0);sum_heat=D(0)
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float;eps=D(2)**-52
        for day in range(execution['start_day']+1,execution['end_day']+1):
            h=lines[2*len(rows)].split();assert h[:2]==['E30_OBSERVED_DAY',str(day)]
            count=int(h[2]);clock,s0,l0,s1,l1,melt,export,reported_water,reported_duration,heat,snowfall,rain,subl=map(float,h[3:]);assert count>0
            independent_input=prescribed[day]
            expected={1:[42000,-2,0,1,1,1,0],2:([0,0,2,1,1,1,20] if independent_input[-1]>0 else [2001480,0,2,1,1,1,0]),3:[2001480,0,0,1,1,1,0],4:[2834580,0,0,1,1,1,0]}
            assert independent_input==expected[day] and heat==independent_input[0]
            assert s0>l0>=0 and s1>l1>=0
            # Actual observed operations, not a phase amount inferred from stocks.
            assert (snowfall,rain,subl)=={1:(1.,0.,0.),2:(0.,.2,0.),3:(0.,0.,0.),4:(0.,0.,.1)}[day]
            assert abs(10*(ex(s1-l1)-ex(s0-l0)-ex(snowfall)+ex(melt)+ex(subl)))<=D('1e-12')
            assert abs(10*(ex(l1)-ex(l0)-ex(rain)-ex(melt)+ex(export)))<=D('1e-12')
            if day in (2,3):assert melt>0 and melt==export
            else:assert melt==export==0
            if day>=2:assert l1==.2
            duration=water=net=contact_sum=D(0);first=last=None;day_cell=D(0)
            for time,dt,c,r in data[cursor:cursor+count]:
                assert clock-1<=time<clock and dt>0 and r['produced']
                if last is not None:
                    assert c['water0']==last[2]['water1'] and c['temperature0']==last[3]['temperature']
                    assert time==last[0]+last[1] # Actual literal B1 real64 clock addition.
                if previous is not None:
                    assert c['water0']==previous[2]['water1'] and c['temperature0']==previous[3]['temperature']
                    assert all(c[k]==previous[2][k] for k in ('dz','porosity','solid','water_cp','gas_cp','reference'))
                assert c['heat_into']==[0,0] and c['contact']==[independent_input[-1]*dt,0] and c['contact_t'][0]==0 and c['water_boundary_t'][0]==0
                assert not any(c['gas_face']) and c['water_face'][0]>=0
                q=reference.solve(c,r['temperature'])
                local_max=max(map(abs,map(D,q['cell_residual'])))
                assert local_max<=D('1e-9') and abs(D(q['column_residual']))<=D('1e-9')
                assert all(abs(ex(p)-D(a))<=D('1e-9') for p,a in zip(r['residual'],q['cell_residual']))
                maximum_cell=max(maximum_cell,local_max);day_cell=max(day_cell,local_max)
                contact=-ex(c['contact'][0])*ex(r['temperature'][0])
                duration+=ex(dt);water+=ex(c['water_face'][0]);net+=D(q['external_energy'])-contact;contact_sum+=contact
                if first is None:first=(time,dt,c,r)
                last=(time,dt,c,r);previous=last
            cursor+=count;assert first is not None and last is not None
            assert abs(duration-1)<=128*eps and abs(duration-ex(reported_duration))<=D('1e-14')
            assert abs(water-ex(export))<=D('1e-12') and abs(water-ex(reported_water))<=D('1e-14')
            soil0=stock(first[2],first[2]['water0'],first[2]['temperature0']);soil1=stock(last[2],last[2]['water1'],last[3]['temperature'])
            snow0=-D(333580)*10*ex(s0-l0)/10000;snow1=-D(333580)*10*ex(s1-l1)/10000
            snow_atmospheric_heat=ex(heat)/10000
            snow_phase_external=(10*ex(snowfall)*(-D(333580)+D(2100)*ex(independent_input[1]))+10*ex(rain)*D(4180)*ex(independent_input[2])-10*ex(subl)*D(2501000))/10000
            snow_heat=snow_atmospheric_heat+snow_phase_external
            soil_residual=soil1-soil0-net-contact_sum;snow_residual=snow1-snow0-snow_heat+contact_sum
            day_residual=soil_residual+snow_residual
            if initial is None:initial=soil0+snow0
            final=soil1+snow1;sum_external+=net;sum_heat+=snow_heat
            period=final-initial-sum_external-sum_heat
            assert max(map(abs,[soil_residual,snow_residual,day_residual,period]))<=D('1e-9')
            published=list(map(D,lines[2*len(rows)+1].split()[1:]));assert len(published)==10
            for actual,expected in zip(published[:7],[soil0,soil1,snow0,snow1,net,snow_heat,day_residual]):assert abs(actual-expected)<=D('1e-9')
            n=native(directory/f'accepted-column-1-day-{day}.zip')
            assert n['clock']==clock and n['days']==day and n['snow']==s1 and n['liquid']==l1
            assert n['binding']==execution['binding_sha256'] and n['water']==last[2]['water1'] and n['temperature']==last[3]['temperature']
            full_period=(soil1-n['soil_origin'])+(snow1-n['snow_origin'])-n['soil_external']-n['snow_external']
            assert abs(full_period)<=D('1e-9') and abs(published[7]-full_period)<=D('1e-9')
            if day==2 and independent_input[-1]>0:assert contact_sum<D('-200')
            else:assert contact_sum==0
            rows.append(dict(day=day,thermal_steps=count,actual_melt_cm=melt,snowfall_cm=snowfall,rain_cm=rain,sublimation_cm=subl,retained_liquid_cm=l1,independent_atmospheric_heat_J_cm2=str(snow_atmospheric_heat),independent_atmospheric_phase_enthalpy_J_cm2=str(snow_phase_external),signed_contact_into_soil_J_cm2=str(contact_sum),independent_soil_residual_J_cm2=str(soil_residual),
                independent_snow_residual_J_cm2=str(snow_residual),independent_day_residual_J_cm2=str(day_residual),
                independent_period_including_native_origin_J_cm2=str(full_period),maximum_cell_residual_J_cm2=str(day_cell)))
        assert cursor==len(data)
        result=dict(status='INDEPENDENT_100_DIGIT_CELL_DAY_AND_NATIVE_PERIOD_BALANCES_PASS',days=rows,thermal_steps=len(data),
          maximum_cell_J_cm2=str(maximum_cell),maximum_full_period_J_cm2=str(max(abs(D(r['independent_period_including_native_origin_J_cm2'])) for r in rows)),
          forcing_sha256=H(forcing.read_bytes()),soil_trace_sha256=H((directory/'original/energy08-trace.txt').read_bytes()),
          actual_nonzero_melt_mass_heat_capacity_and_gas_displacement=True,atmospheric_phase_scope='SOURCE_OBSERVED_SNOW_RAIN_SUBLIMATION_AND_RETAINED_LIQUID',
          whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    a=p.parse_args();read(a.directory,a.forcing,a.output)
