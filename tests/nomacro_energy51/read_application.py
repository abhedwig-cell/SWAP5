"""All actual water intervals, phase proposals, true exterior and complete cold bytes."""
import argparse,copy,hashlib,json,pathlib,struct,sys,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check,git
from tests.nomacro_energy51.native_words import owner,native,coverage,original_end
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify
from tests.nomacro_energy39.reference import stock,exterior,atmosphere,same
from tests.nomacro_energy48.reference import cell
from app.soil_energy08.protocol import read_request,read_result
H=lambda b:hashlib.sha256(b).hexdigest();EX=lambda v:D.from_float(float(v));EL=D('1e-9');ML=D('1e-12')
def energy(q,s):return stock(q,s['water'],s['temperature'])-D('33.358')*(s['phase_mass']-EX(s['liquid']))
def mass(q,s):return s['phase_mass']+10*sum((EX(dz)*EX(w)for dz,w in zip(q['dz'],s['water'])),D(0))
def steps(root,identity):
    lines=iter((root/'energy51-steps.txt').read_text().splitlines());rows={}
    for line in lines:
        h=line.split();assert h[0]=='STEP51'and len(h)==7;i,kind,calls,day=map(int,h[1:5]);clock,dt=map(float,h[5:]);assert kind==calls==1 and dt>0
        def values(tag,n):
            v=next(lines).split();assert v[0]==tag and len(v)==n+1;return v[1:]
        a=list(map(float,values('ATMOS51',8)));ports=list(map(float,values('PORTS51',8)));origin=list(map(D,values('ORIGIN51',9)));primary=list(map(D,values('PRIMARY51',4)))
        q=read_request(lines);r=read_result(lines,len(q['dz']));assert r['produced']
        body=(root/f'energy51-step-{i}.bin').read_bytes();s=owner(body,identity);assert s['steps']==i and s['clock']==clock+dt
        rows[i]=dict(step=i,day=day,clock=clock,dt=dt,a=a,ports=ports,origin=origin,primary=primary,q=q,r=r,state=s,body=body)
    return rows
def phases(root):
    rows=[];lines=iter((root/'energy51-phase-parents.txt').read_text().splitlines())
    for line in lines:
        h=line.split();assert h[0]=='PHASE_PARENT51'and len(h)==6;serial,step,stage,calls,status=map(int,h[1:])
        v=next(lines).split();assert v[0]=='PHASE_CONTEXT51'and len(v)==12;context=list(map(float,v[1:]))
        v=next(lines).split();assert v[0]=='PHASE_FORCING51'and len(v)==14;values=list(map(float,v[1:]));flags=next(lines).split();assert flags==['T']*5 and calls==1
        body=(root/f'energy51-phase-parent-{serial}.bin').read_bytes();p=Record(body).result();assert p['status']==status
        rows.append(dict(serial=serial,step=step,stage=stage,calls=calls,status=status,context=context,values=values,body=body,phase=p))
    return rows
def soils(root):
    rows=[];lines=iter((root/'energy51-soil-parents.txt').read_text().splitlines())
    for line in lines:
        h=line.split();assert h[0]=='SOIL_PARENT51'and len(h)==5;serial,step,stage,status=map(int,h[1:]);q=read_request(lines);r=read_result(lines,len(q['dz']));assert r['produced']and r['status']==status==0
        rows.append(dict(serial=serial,step=step,stage=stage,q=q,r=r))
    return rows
def checkpoint(path,identity,binding):
    with zipfile.ZipFile(path)as z:
        members={n:z.read(n)for n in z.namelist()};assert set(members)=={'result.end','macro.bin','checkpoint.json'}
    m=json.loads(members['checkpoint.json']);assert m['schema']=='swap5-hybrid-water-checkpoint-3'and m['binding']==binding
    for name in ['result.end','macro.bin']:assert H(members[name])==m['files'][name]
    assert m['receipt']['committed'];v=native(members['macro.bin'],identity);assert m['receipt']['day']==v['days']
    end=original_end(members['result.end'],len(v['state']['water']));s=v['state']
    assert end['temperature']==s['temperature']and abs(10*EX(end['ssnow'])-s['phase_mass'])<=ML and abs(10*EX(end['slw'])-EX(s['liquid']))<=ML
    v['original_end']=end;return members,v,m
def read(bundle,hot,cold,output):
    scope=check();meta=json.loads((bundle/'BUILD.json').read_bytes());execution=json.loads((hot/'EXECUTION.json').read_bytes());cold_ex=json.loads((cold/'EXECUTION.json').read_bytes())
    assert execution['accepted_days']==2 and cold_ex['accepted_days']==cold_ex['start_day']==1 and execution['binding_sha256']==cold_ex['binding_sha256']
    identity=execution['binding_sha256'];binding=json.loads((hot/'BINDING.json').read_bytes());assert binding==json.loads((cold/'BINDING.json').read_bytes())
    assert meta['actual_source']==binding['build']['actual_source']==execution['actual_runtime_source']==cold_ex['actual_runtime_source']
    assert H((bundle/'BUILD.json').read_bytes())==binding['build']['original_BUILD_sha256']
    for name,sha in meta['objects'].items():assert H((bundle/name).read_bytes())==sha
    for name,sha in meta['generated'].items():assert H((bundle/name).read_bytes())==sha
    for name,sha in meta['sources'].items():
        b=git('cat-file','blob',meta['actual_source']+':'+name);assert sha in[H(b),H(b.replace(b'\n',b'\r\n'))]
        if name.endswith('.f90'):assert git('cat-file','blob','HEAD:'+name)==b
    config=json.loads((ROOT/'tests/nomacro_energy51/ORIGINAL_WATER_PROSPECTIVE_V1.json').read_bytes());amend=json.loads((ROOT/'tests/nomacro_energy51/ORIGINAL_WATER_REFUSAL_AMENDMENT_V2.json').read_bytes());assert amend['new_bad_shortwave_J_m2']==2000000000
    hr,cr=hot/'original',cold/'original';witness=[];phase_witness=[];maxcell=D(0);maxwhole=D(0);maxmass=D(0);maxinterval=D(0)
    with localcontext()as ctx:
        ctx.prec=100;rows=steps(hr,identity);cold_rows=steps(cr,identity);assert list(rows)==list(range(1,len(rows)+1))
        pp=phases(hr);sp=soils(hr);qshape=rows[1]['q'];first=rows[1]
        # Preserve the actual stored binary128 origin. Its 100-digit physical
        # evaluation is independently checked, not substituted for native words.
        snapshot=(hr/'energy51-probe-before.bin').read_bytes();offset=snapshot.index(b'S5PD5101');count=struct.unpack_from('<i',snapshot,offset-4)[0]
        seed=owner(snapshot[offset:offset+8*count],identity)
        assert seed['steps']==0 and seed['clock']==first['clock']and seed['liquid']==140. and seed['phase_mass']==2000
        assert seed['water']==qshape['water0']and seed['temperature']==qshape['temperature0']and seed['energy_exterior']==seed['mass_exterior']==0
        assert abs(energy(qshape,seed)-seed['energy_origin'])<D('1e-25')and abs(mass(qshape,seed)-seed['mass_origin'])<D('1e-28')
        prior={1:seed}
        for i,row in rows.items():
            if i==1:continue
            before=copy.deepcopy(rows[i-1]['state'])
            if row['day']!=rows[i-1]['day']:
                assert abs(EX(before['clock'])-EX(row['clock']))<=EX((i+1)*__import__('math').ulp(row['clock']))
                before['clock']=row['clock'] # Declared daily calendar canonicalization only.
            prior[i]=before
        good={};phase_fingerprints={}
        for v in pp:
            i=v['step'];s=prior[i];clock,dt,k,*av=v['context'];cp,tmin,tmax,l,ice,t,snow,rain,st,rt,heat,sub,retention=v['values'];p=v['phase'];stage=v['stage']
            assert s['clock']==clock and 0<dt<=config['maximum_phase_interval_day']and k==config['soil_contact_J_cm2_K_day']*dt
            assert [cp,tmin,tmax,l,ice,t]==[2100.,-50.,50.,s['liquid'],float(s['phase_mass']-EX(s['liquid'])),0.]
            assert [snow,rain,st,rt,sub,retention]==[0.,0.,0.,15.,10*.025*dt,7/93]
            expected=[config[k]*dt for k in ['shortwave_J_m2_day','longwave_J_m2_day']]+[86400*dt]+[config[k]for k in ['albedo','emissivity','sigma']]+[config['air_contact_J_m2_K_day']*dt,15.]
            if stage==2:expected[0]=amend['new_bad_shortwave_J_m2']
            assert av==expected
            a=dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],av));qa,_=atmosphere(a,D(0));contact=10000*EX(k)*EX(s['temperature'][0]);assert abs(EX(heat)-qa-contact)<=D('1e-5')/16
            c=dict(cp=cp,tmin=tmin,tmax=tmax,known=1,owner=1,liquid=l,ice=ice,t=t,tk=1,snow=snow,rain=rain,snow_t=st,rain_t=rt,heat=heat,subl=sub,retention=retention,fk=1,fo=1,sk=1,rk=1)
            semantic=phase_qualify(dict(name=f'actual-step{i}-stage{stage}-phase{v["serial"]}',status=v['status'],input=c),p)
            if stage==2:assert i==2 and v['status']==3306 and not p['candidate_available']
            else:
                assert v['status']==0 and min(p['candidate'][:2])>0 and p['liquid_export']>0 and p['candidate'][2]==p['liquid_export_t']==0.
                if stage in [0,3]:assert i not in good;good[i]=v
            fingerprint=(i,stage,tuple(v['context']),tuple(v['values']),H(v['body']));phase_fingerprints[fingerprint]=True
            phase_witness.append(dict(serial=v['serial'],step=i,stage=stage,dt=dt,actual_status=v['status'],raw_sha256=H(v['body']),independent=semantic))
        assert set(good)==set(rows)
        for v in sp:
            i,stage=v['step'],v['stage'];assert stage in[0,1,3];q,r=v['q'],v['r'];maxcell=max(maxcell,cell(q,r));row=rows[i]
            assert same(q,row['q'])and same(r,row['r'])
        assert len(sp)==len(rows)+1
        for i,row in rows.items():
            q,r,s=row['q'],row['r'],row['state'];b=prior[i];v=good[i];p=v['phase'];av=v['context'][3:];dt=row['dt'];ports=row['ports']
            assert q['water0']==b['water']and q['temperature0']==b['temperature']and q['water1']==s['water']and r['temperature']==s['temperature']
            assert row['clock']==b['clock']and dt==v['context'][1]and row['a']==av
            assert q['contact'][0]==0 and q['water_boundary_t'][0]==p['liquid_export_t']==0 and q['water_boundary_available'][0]
            assert abs(10*EX(q['water_face'][0])-EX(p['liquid_export']))<=ML
            contact=10000*EX(v['context'][2])*EX(b['temperature'][0]);assert q['heat_into'][0]==float(-contact/10000)
            assert ports[0]==p['liquid_export']/(10*dt)and ports[1]==p['vapor_export']/(10*dt)and ports[2]==.025 and ports[3:6]==[0.,0.,0.]and ports[6:]==[p['liquid_export'],p['vapor_export']]
            assert abs(s['phase_mass']-b['phase_mass']+EX(p['vapor_export'])+EX(p['liquid_export']))<D('1e-27')and s['liquid']==p['candidate'][0]
            a=dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],av));qa,_=atmosphere(a,D(0));vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']))
            # Internal top liquid has the explicit coexistence enthalpy zero.
            exterior_soil=10000*exterior(q,r['temperature'])-10000*EX(q['heat_into'][0]);qe=(exterior_soil+qa-vapor)/10000
            qm=10*(-EX(q['water_face'][-1])+sum((EX(a)-EX(z)for a,z in zip(q['water_in'],q['water_out'])),D(0)))-EX(p['vapor_export'])
            u0,u1=energy(q,b),energy(q,s);interval=u1-u0-qe;origin=u1-b['energy_origin']-b['energy_exterior']-qe;wm=mass(q,s)-b['mass_origin']-b['mass_exterior']-qm
            assert s['energy_origin']==b['energy_origin']and s['mass_origin']==b['mass_origin']
            assert abs(s['energy_exterior']-b['energy_exterior']-qe)<D('1e-23')and abs(s['mass_exterior']-b['mass_exterior']-qm)<D('1e-25')
            assert abs(interval)<=EL and abs(origin)<=EL and abs(wm)<=ML
            wanted=[u0,u1,qe,interval,s['energy_origin'],s['energy_exterior'],origin,wm,qm]
            assert max(abs(a-z)for a,z in zip(row['origin'],wanted))<D('1e-23')
            assert max(abs(a-z)for a,z in zip(row['primary'],[b['phase_mass'],s['phase_mass'],EX(b['liquid']),EX(s['liquid'])]))<D('1e-27')
            maxwhole=max(maxwhole,abs(origin));maxinterval=max(maxinterval,abs(interval));maxmass=max(maxmass,abs(wm))
            witness.append(dict(step=i,day=row['day'],dt=dt,origin_energy_J_cm2=str(origin),interval_energy_J_cm2=str(interval),origin_mass_kg_m2=str(wm),actual_liquid_export_kg_m2=p['liquid_export'],retained_ice_kg_m2=str(s['phase_mass']-EX(s['liquid'])),state_sha256=H(row['body'])))
        # Both genuine native files are read completely, rather than selected fields.
        hot1,n1,m1=checkpoint(hot/'accepted-column-1-day-1.zip',identity,binding);hot2,n2,m2=checkpoint(hot/'accepted-column-1-day-2.zip',identity,binding);cold2,nc,mc=checkpoint(cold/'accepted-column-1-day-2.zip',identity,binding)
        for name in ['result.end','macro.bin']:assert hot2[name]==cold2[name]
        for native_packet in[n1,n2,nc]:
            ns=native_packet['state'];last=copy.deepcopy(rows[ns['steps']]['state']);assert abs(EX(last['clock'])-EX(ns['clock']))<=EX((ns['steps']+1)*__import__('math').ulp(ns['clock']));last['clock']=ns['clock'];assert same(last,ns)
        assert list(cold_rows)==list(range(n1['state']['steps']+1,len(rows)+1))
        for i,row in cold_rows.items():assert row['body']==rows[i]['body']and same(row,rows[i])
        cold_phases=phases(cr)
        for v in cold_phases:assert(v['step'],v['stage'],tuple(v['context']),tuple(v['values']),H(v['body']))in phase_fingerprints
        for v in soils(cr):assert any(z['step']==v['step']and z['stage']==v['stage']and same(z['q'],v['q'])and same(z['r'],v['r'])for z in sp)
        before=(hr/'energy51-probe-before.bin').read_bytes();assert before==(hr/'energy51-probe-after.bin').read_bytes()
        at=[i for i in range(len(before))if before.startswith(b'S5PD5101',i)];assert len(at)==2;embedded=[]
        for offset in at:
            count=struct.unpack_from('<i',before,offset-4)[0];embedded.append(owner(before[offset:offset+8*count],identity))
        assert embedded[0]['steps']==0 and embedded[1]['steps']==1 and same(embedded[1],rows[1]['state'])
        assert (hr/'energy51-probe-result.txt').read_text().split()==['REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT','2','5124','5103','3306']
    result=dict(status='E51_ACTUAL_ORIGINAL_WATER_PARTIAL_DRAIN_FULL_ENERGY_PRIMARY_MASS_ALL_PARENTS_REFUSAL_AND_COMPLETE_NATIVE_COLD_PASS',actual_reader_source=scope['actual_source'],actual_build_and_execution_source=meta['actual_source'],compiler_sha256=meta['compiler_sha256'],actual_intervals=len(rows),actual_cold_intervals=len(cold_rows),actual_hot_phase_parents=len(pp),actual_hot_soil_parents=len(sp),actual_cold_phase_parents=len(cold_phases),maximum_cell_J_cm2=str(maxcell),maximum_interval_J_cm2=str(maxinterval),maximum_full_origin_J_cm2=str(maxwhole),maximum_origin_mass_kg_m2=str(maxmass),native_state_coverage=coverage(),full_original_native_files={n:dict(bytes=len(hot2[n]),sha256=H(hot2[n]))for n in['result.end','macro.bin']},refusal_snapshot=dict(bytes=len(before),sha256=H(before),full_accepted_pending_and_declared_original_public_thermal_bytes_exact=True),all_cold_state_and_actual_parent_bytes_exact=True,cold_parent_arithmetic_inherited_only_after_actual_full_byte_identity=True,manufactured_scope_not_historical_or_field_parameters=True,original_B1_default_unchanged=True,original_B1_numerical_defect_established=False,universal_private_water_crop_rollback_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',witness=witness,phase_witness=phase_witness,old_original_periods_reexecuted=0,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+chr(10));print({k:v for k,v in result.items()if k not in['witness','phase_witness']});return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in['bundle','hot','cold','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
    a=p.parse_args();read(a.bundle,a.hot,a.cold,a.output)
