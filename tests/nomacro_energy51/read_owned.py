"""Read all actual E51 parent packets and independently decode every physical word."""
import argparse,hashlib,json,math,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check,git
from tests.nomacro_energy49.native_words import Words
from tests.nomacro_energy48.generate_phase_codec import declared
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify
from tests.nomacro_energy39.reference import stock,exterior,same
from tests.nomacro_energy48.reference import cell
from app.soil_energy08.protocol import frames
EX=lambda v:D.from_float(float(v));H=lambda b:hashlib.sha256(b).hexdigest();EL=D('1e-9');ML=D('1e-12')
FIELDS=['ready','identity','steps','clock','liquid','phase_mass','energy_origin','energy_exterior','mass_origin','mass_exterior','water','temperature']
def state(body,identity):
    r=Words(body);assert r.raw(1)==b'S5PD5101' and r.i()==1;n=r.i();assert 1<=n<=1000 and len(body)==8*(29+2*n)
    s=dict(ready=r.l(),identity=r.raw(8).decode('ascii'),steps=r.i(),clock=r.d(),liquid=r.d())
    for k in ['phase_mass','energy_origin','energy_exterior','mass_origin','mass_exterior']:s[k]=r.q()
    s['water']=r.array('d',1,[n]);s['temperature']=r.array('d',1,[n]);r.done()
    assert s['ready']and s['identity']==identity and 0<=s['steps']<=3
    assert all(map(math.isfinite,[s['clock'],s['liquid'],*s['water'],*s['temperature']]))
    assert s['clock']>=0 and s['liquid']>0 and s['phase_mass']>EX(s['liquid'])
    assert all(v.is_finite()for k,v in s.items()if isinstance(v,D))
    assert all(0<=v<=.45 for v in s['water']) and all(0<=v<=50 for v in s['temperature'])
    return s
def energy(q,s):return stock(q,s['water'],s['temperature'])-D('33.358')*(s['phase_mass']-EX(s['liquid']))
def mass(q,s):return s['phase_mass']+10*sum((EX(dz)*EX(w)for dz,w in zip(q['dz'],s['water'])),D(0))
def read(directory,output):
    scope=check();execution=json.loads((directory/'EXECUTION.json').read_bytes());binding=json.loads((directory/'CONTEXT_BINDING.json').read_bytes());identity=binding['context_identity']
    assert execution['actual_build_source']==binding['actual_build_source'] and execution['context_identity']==identity
    expected=declared('app/soil_energy51/owner.f90','partial51_state_t');assert set(expected)==set(FIELDS) and len(expected)==len(FIELDS)
    for path in ['app/soil_energy51/owner.f90','app/soil_energy51/codec.f90','src/process/mod_partial_phase_soil51.f90','tests/nomacro_energy51/owner_driver.f90']:
        assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',execution['actual_build_source']+':'+path)
    reports=[];maxcell=D(0);maxorigin=D(0);maxmass=D(0);allparents=0
    with localcontext()as ctx:
        ctx.prec=100
        for role in ['hot','cold']:
            path=directory/role;assert json.loads((path/'EXECUTION.json').read_bytes())['returncode']==0
            native={int(p.stem.split('-')[1]):state(p.read_bytes(),identity)for p in path.glob('STATE-*.bin')}
            assert sorted(native)==([0,1,2,3]if role=='hot'else[1,2,3])
            soils={int(n):(q,r)for n,dt,q,r in frames(path/'SOIL_PARENT.txt')};assert all(r['produced']for q,r in soils.values())
            for q,r in soils.values():maxcell=max(maxcell,cell(q,r))
            qshape=next(iter(soils.values()))[0]
            for s in native.values():
                assert abs(energy(qshape,s)-s['energy_origin']-s['energy_exterior'])<=EL
                assert abs(mass(qshape,s)-s['mass_origin']-s['mass_exterior'])<=ML
            phases={};lines=iter((path/'PHASE_INPUT.txt').read_text().splitlines());phase_reports=[]
            for line in lines:
                h=line.split();assert h[0]=='PHASE51_OWNER'and len(h)==6;i,stage,serial,calls,status=map(int,h[1:]);v=list(map(float,next(lines).split()));flags=next(lines).split();assert len(v)==13 and len(flags)==5
                cp,tmin,tmax,l,ice,t,snow,rain,st,rt,heat,sub,retention=v
                p=Record((path/f'PHASE-{serial}.bin').read_bytes()).result();assert p['status']==status
                prior=native[i-1];assert [l,ice,t]==[prior['liquid'],float(prior['phase_mass']-EX(prior['liquid'])),0.]
                if not calls:
                    assert stage==4 and not p['candidate_available']and status==3301 and flags[2:] == ['F','F','F'];phase_reports.append(dict(step=i,stage=stage,calls=0,status=status,role='NONFINITE_SECOND_HEAT_OWNER_REFUSED_BEFORE_PARENT'));continue
                assert calls==1 and cp==2100 and tmin==-50 and tmax==50 and flags==['T']*5
                dt=.002 if i==2 else .001;qa=EX(5e6*dt)if stage!=2 else EX(1e9);contact=10000*EX(dt)*EX(prior['temperature'][0])
                assert abs(EX(heat)-qa-contact)<=D('1e-5')/16
                assert [snow,rain,st,rt,sub,retention]==[0.,.01 if i==2 else 0.,0.,10.,.001 if i==2 else 0.,7/93]
                c=dict(cp=cp,tmin=tmin,tmax=tmax,known=1,owner=1,liquid=l,ice=ice,t=t,tk=1,snow=snow,rain=rain,snow_t=st,rain_t=rt,heat=heat,subl=sub,retention=retention,fk=1,fo=1,sk=1,rk=1)
                semantic=phase_qualify(dict(name=f'{role}-step{i}-stage{stage}',status=status,input=c),p)
                if stage==2:assert status==3306 and not p['candidate_available']
                else:assert status==0 and p['candidate_available']and min(p['candidate'][:2])>0 and p['liquid_export']>0 and p['candidate'][2]==0
                phases[i,stage]=(p,c,qa,contact);phase_reports.append(dict(step=i,stage=stage,calls=1,status=status,actual_serial=serial,independent=semantic));allparents+=1
            accepted={};roles=[];negatives=[]
            for line in (path/'STDOUT.txt').read_text().splitlines():
                w=line.split()
                if w[0]=='SOIL51_OWNER':roles.append(tuple(map(int,w[1:])))
                elif w[0]=='OWNER51_ACCEPT':accepted[int(w[1])]=list(map(D,w[3:]));assert w[2]=='0'and len(w)==9
                elif w[0]=='NATIVE51_REFUSAL':negatives.append(tuple(map(int,w[1:])))
                else:assert w==['OWNER51_PRIMARY_MASS_REFUSAL_RETRY_AND_TYPED_IMPORT_CONTROLS_EXECUTED_NOT_INDEPENDENTLY_QUALIFIED']
            assert len(roles)==len(soils)==(4 if role=='hot'else 3) and len(negatives)==15
            for i,stage,serial in roles:
                q,r=soils[serial];p,c,qa,contact=phases[i,stage];prior=native[i-1]
                assert q['water0']==prior['water']and q['temperature0']==prior['temperature']
                assert abs(10*EX(q['water_face'][0])-EX(p['liquid_export']))<=ML and q['water_boundary_t'][0]==p['liquid_export_t']==0.
                assert q['water_boundary_available'][0]and q['contact'][0]==0.
                assert q['heat_into'][0]==float(-contact/10000)
                assert q['water_face'][1:]==[0.,0.]and q['water_in']==q['water_out']==[0.,0.]
                assert r['temperature']==native[i]['temperature']and q['water1']==native[i]['water']
                incoming=EX(c['rain'])*4180*EX(c['rain_t']);vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']))
                all_soil=10000*exterior(q,r['temperature']);external_soil=all_soil-10000*EX(q['heat_into'][0])
                qe=(external_soil+qa+incoming-vapor)/10000;qm=EX(c['rain'])-EX(p['vapor_export'])
                after=native[i];assert after['liquid']==p['candidate'][0]
                wanted_mass=prior['phase_mass']+EX(c['rain'])-EX(p['vapor_export'])-EX(p['liquid_export'])
                assert abs(after['phase_mass']-wanted_mass)<D('1e-28')
                assert after['energy_origin']==prior['energy_origin']and after['mass_origin']==prior['mass_origin']
                assert abs(after['energy_exterior']-prior['energy_exterior']-qe)<D('1e-25')
                assert abs(after['mass_exterior']-prior['mass_exterior']-qm)<D('1e-28')
                interval=energy(q,after)-energy(q,prior)-qe;origin=energy(q,after)-prior['energy_origin']-prior['energy_exterior']-qe;wm=mass(q,after)-prior['mass_origin']-prior['mass_exterior']-qm
                assert abs(interval)<=EL and abs(origin)<=EL and abs(wm)<=ML
                assert max(abs(a-b)for a,b in zip(accepted[i],[interval,origin,wm,qe,qm,after['phase_mass']]))<D('1e-25')
                maxorigin=max(maxorigin,abs(origin));maxmass=max(maxmass,abs(wm))
            assert (path/'DIRECT-STEP2.bin').read_bytes()==(path/'RETRY-STEP2.bin').read_bytes()==(path/'STATE-2.bin').read_bytes()
            assert (path/'REFUSAL-BEFORE.bin').read_bytes()==(path/'REFUSAL-AFTER.bin').read_bytes()==(path/'STATE-1.bin').read_bytes()
            assert phases[2,1][0]==phases[2,3][0]
            for i,status in negatives:
                assert status in [5151,5152,5153]
                try:
                    malformed=state((path/f'NEGATIVE-{i}.bin').read_bytes(),identity)
                    assert abs(energy(qshape,malformed)-malformed['energy_origin']-malformed['energy_exterior'])<=EL
                    assert abs(mass(qshape,malformed)-malformed['mass_origin']-malformed['mass_exterior'])<=ML
                except (AssertionError,UnicodeDecodeError,ValueError,TypeError):pass
                else:raise AssertionError(('Malformed native accepted by independent reader',i))
            reports.append(dict(role=role,actual_phase_parents=sum(r['calls']for r in phase_reports),actual_soil_parents=len(soils),phase_reports=phase_reports,native_negative_imports=15,full_state_components=FIELDS,full_state_bytes=len((path/'STATE-3.bin').read_bytes())))
        for i in [1,2,3]:assert (directory/'hot'/f'STATE-{i}.bin').read_bytes()==(directory/'cold'/f'STATE-{i}.bin').read_bytes()
    result=dict(status='E51_PRIMARY_MASS_FULL_ORIGIN_ENERGY_LOCAL_CELLS_REAL_REFUSAL_DIRECT_RETRY_AND_FRESH_COLD_TYPED_STATE_PASS',actual_reader_source=scope['actual_source'],actual_build_source=execution['actual_build_source'],actual_execution_source=execution['actual_execution_source'],all_state_components_serialized=FIELDS,manufactured_intervals=3,fresh_cold_intervals=2,maximum_cell_J_cm2=str(maxcell),maximum_origin_J_cm2=str(maxorigin),maximum_origin_mass_kg_m2=str(maxmass),actual_phase_parents=allparents,actual_soil_parents=sum(r['actual_soil_parents']for r in reports),full_accepted_state_refusal_and_retry_bytes_exact=True,all_cold_physical_state_bytes_exact=True,native_negative_imports_per_process=15,original_B1_default_unchanged=True,original_water_hydraulic_coupling_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',reports=reports,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+chr(10));print({k:v for k,v in result.items()if k!='reports'});return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
