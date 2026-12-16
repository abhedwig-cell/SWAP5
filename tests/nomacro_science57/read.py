"""Independent 100-digit physical law, caloric budgets, refusal words and cold state."""
import argparse,hashlib,io,json,struct,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy13'))
from tests.nomacro_science57.packet import packet_from_bytes
from tests.nomacro_energy13.oracle import observe
from tests.nomacro_energy13.run import parse
from tests.nomacro_science57.driver57 import source as actual_driver
H=lambda b:hashlib.sha256(b).hexdigest();EX=D.from_float;ML=EX(1e-12);EL=EX(1e-5)
SCI='155d4afac84c67c902942543cbbf9b3d68ea31e8';INITIAL='481c2952a33011878f463c5ce47d2262e6e8e67f'
DATA='1ff8e380266986131f9aee761847fece7d0071cb';PATH='integration/nomacro-science57/RAW/SCIENCE57_INITIAL_LOCAL_PRODUCER_OBSERVATIONS_V1.zip';SHA='d2cfac646447c245f2dd288ab6712ddb9826bdf708753ca2a2692fdcf6c1ce0d'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def quad(b):
    bits=int.from_bytes(b,'little');exp=(bits>>112)&32767;mant=bits&((1<<112)-1);assert exp!=32767
    if exp:mant+=1<<112;power=exp-16383-112
    else:power=1-16383-112
    return (-1 if bits>>127 else 1)*D(mant)*(D(2)**power)
def state(b):
    assert len(b)==136
    magic,version,generation,clock,temp=struct.unpack_from('<qqqdd',b);assert magic==0x5335534F494C3537 and version==1
    context=b[72:].decode();assert len(context)==64 and all(v in'0123456789abcdef'for v in context)
    return dict(generation=generation,time=clock,temperature=temp,origin=quad(b[40:56]),exterior=quad(b[56:72]),context=context)
def phase(p,t):
    x=lambda k:EX(float(p[k]))
    tr,ts,alpha,n,m,psi0=map(x,('theta_r','theta_s','alpha_per_m','n','m','psi0_m'))
    theta=lambda psi:tr+(ts-tr)/((D(1)+(alpha*(-psi))**n)**m)
    total=theta(psi0);threshold=x('g_m_s2')*x('Tm_K')*psi0/x('Lf_J_kg');psi=psi0
    if t<threshold:psi-=x('Lf_J_kg')*(threshold-t)/(x('g_m_s2')*(x('Tm_K')+threshold))
    liquid=theta(psi);scale=x('rho_liquid_and_ice_kg_m3')*x('dz_m')
    return scale*liquid,scale*(total-liquid),scale*total,threshold
def energy(p,t):
    liquid,ice,_,_=phase(p,t)
    return EX(p['fixed_background_capacity_J_m2_K'])*t+liquid*EX(p['liquid_cp_J_kg_K'])*t+ice*(EX(p['ice_cp_J_kg_K'])*t-EX(p['Lf_J_kg']))
ROOT_CACHE={}
def physical_root(p,initial,heat):
    key=(json.dumps(p,sort_keys=True),initial,str(heat))
    if key in ROOT_CACHE:return ROOT_CACHE[key]
    target=energy(p,EX(initial))+heat;lo,hi=map(EX,p['temperature_domain_C'])
    assert energy(p,lo)<=target<=energy(p,hi)
    for _ in range(400):
        mid=(lo+hi)/2;residual=energy(p,mid)-target
        if abs(residual)<D('1e-65'):break
        if residual<0:lo=mid
        else:hi=mid
    ROOT_CACHE[key]=mid;return mid
def read_variant(directory,oldzip,mf):
    build=json.loads((directory/'BUILD.json').read_bytes());producer=json.loads((directory/'RESULT.json').read_bytes())
    binding=json.loads((directory/'BINDING.json').read_bytes());forcing=json.loads((directory/'FORCING.json').read_bytes())
    assert build['actual_source']==producer['actual_source']==SCI and build['exit_code']==0
    assert H((directory/'closed-soil57.exe').read_bytes())==producer['executable_sha256']
    assert build['compiler_sha256']==producer['compiler_sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
    assert producer['original_model_periods']==producer['excluded_pair_actual_selections']==0
    assert not producer['actual_soil_phase_state_producer_qualified']and not producer['whole_SWAP_energy_qualified']
    assert(directory/'driver57.f90').read_text()==actual_driver()
    for name,pin in build['source_sha256'].items():
        path=Path(name);assert H(path.read_bytes())==pin
        if path.is_relative_to(ROOT):
            rel=path.relative_to(ROOT).as_posix();b=git('show',SCI+':'+rel)
            assert pin in(H(b),H(b.replace(b'\n',b'\r\n')))
            assert git('show',INITIAL+':'+rel)==b,('Changed physical module',rel)
    p=binding['material'];init=binding['initial'];identity=binding['context'];payload={k:v for k,v in binding.items()if k!='context'}
    assert H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode())==identity==producer['context']
    assert sum(map(EX,forcing['heat_J_m2']))==0
    preserved=0;prefix=build['optimization']+'/'
    for name,pin in mf['files'].items():
        if name.startswith(prefix):
            rel=name[len(prefix):]
            if rel.endswith(('.bin','.txt'))and rel!='witness.txt'and not rel.endswith('/witness.txt'):
                assert(directory/rel).read_bytes()==oldzip.read(pin['member']),rel
                preserved+=1
    assert(directory/'cold/initial.bin').read_bytes()==(directory/'hot/checkpoint.bin').read_bytes()==(directory/'hot/step-2-committed.bin').read_bytes()
    rows=[];grid_rows=[];max_phase=max_energy=max_mass=max_origin=max_root=D(0)
    for mode in('hot','cold'):
        folder=directory/mode;initial_body=(folder/'initial.bin').read_bytes();previous=state(initial_body);origin=previous['origin']
        factories=[];natives=[];refusals=[];steps=[];lines=iter((folder/'witness.txt').read_text().splitlines())
        for line in lines:
            h=line.split()
            if h[0]=='FACTORY_REFUSAL57':factories.append(tuple(map(int,h[1:])))
            elif h[0]=='NATIVE_REFUSAL57':natives.append(tuple(map(int,h[1:])))
            elif h[0]=='TRIAL_REFUSAL57':
                assert h[4:7]==['F','F','F']and int(h[7])==5706
                refusals.append(tuple(map(int,h[1:4])))
            elif h[0]=='STEP57':
                assert len(h)==8;tail=next(lines).split();assert len(tail)==7 and tail[0]=='STATE57'
                steps.append(dict(index=int(h[1]),status=int(h[2]),iterations=int(h[3]),parent=int(h[4]),t0=float(h[5]),t1=float(h[6]),heat=float(h[7]),generation=int(tail[1]),time=float(tail[2]),temperature=float(tail[3]),origin=D(tail[4]),exterior=D(tail[5]),reported_residual=D(tail[6])))
        assert factories==[(i,5701)for i in range(1,12)]and natives==[(i,5707)for i in range(1,13)]
        assert refusals==[(3,i,code)for i,code in enumerate((5701,5701,5702,5702,5702,5702,5701,5703,5703),1)]
        for i in range(1,13):assert(folder/f'native-refusal-{i}-after.bin').read_bytes()==initial_body
        before_three=(folder/'step-3-before.bin').read_bytes()
        for i in range(1,10):
            assert(folder/f'refusal-{i}-after.bin').read_bytes()==before_three
            out=parse(folder/f'refusal-{i}-parent.txt')
            assert not out['evaluated']and not out['admissible']and not out['phase_equilibrium']and not out['whole_swap']
        assert [s['index']for s in steps]==list(range(1 if mode=='hot' else 3,6))
        last_ice=D(0)
        for line in(folder/'partition-grid.txt').read_text().splitlines():
            v=line.split();assert len(v)==6 and int(v[0])==0;t,l,ice,total=map(float,v[1:5]);threshold=D(v[5]);want=phase(p,EX(t))
            error=max(abs(EX(v)-r)for v,r in zip((l,ice,total),want[:3]));assert error<=ML and abs(threshold-want[3])<=D('1e-30')
            assert EX(ice)>=last_ice;last_ice=EX(ice);max_phase=max(max_phase,error)
            grid_rows.append(dict(mode=mode,temperature_C=t,liquid_kg_m2=l,ice_kg_m2=ice,phase_mass_error_kg_m2=str(error)))
        for s in steps:
            i=s['index'];before=(folder/f'step-{i}-before.bin').read_bytes();candidate=(folder/f'step-{i}-candidate.bin').read_bytes();a=state(candidate);b=state(before)
            assert before==(folder/f'step-{i}-after-trial.bin').read_bytes()
            assert candidate==(folder/f'step-{i}-direct.bin').read_bytes()==(folder/f'step-{i}-committed.bin').read_bytes()
            assert b==previous and a['context']==b['context']==identity and a['generation']==i+1==b['generation']+1
            assert a['origin']==b['origin']==origin and candidate[40:56]==before[40:56]
            assert s['status']==s['parent']==0 and s['iterations']in range(1,257)and s['generation']==a['generation']
            assert s['t0']==b['time']and s['t1']==s['time']==a['time']==forcing['times'][i-1]and s['temperature']==a['temperature']
            assert s['heat']==forcing['heat_J_m2'][i-1]
            cumulative=sum(map(EX,forcing['heat_J_m2'][:i]));assert a['exterior']==s['exterior']==cumulative and abs(a['origin']-s['origin'])<=D('1e-28')
            q=packet_from_bytes((folder/f'step-{i}-caloric.txt').read_bytes());parent=parse(folder/f'step-{i}-parent.txt');ref=observe(q)
            assert q['phase']==[1,3]and q['t0']==[b['temperature']]and q['t1']==[a['temperature']]and q['heat']==[s['heat']]
            assert q['cp']==[p['liquid_cp_J_kg_K'],p['ice_cp_J_kg_K']]and q['href']==[0.,-p['Lf_J_kg']]and q['solid']==[p['fixed_background_capacity_J_m2_K']]
            assert q['tref']==0 and q['properties_available']and q['solid_role']==q['conduction_role']==1
            for key,temperature in(('m0',b['temperature']),('m1',a['temperature'])):
                want=phase(p,EX(temperature));error=max(abs(EX(q[key][j][0])-want[j])for j in range(2));assert error<=ML;max_phase=max(max_phase,error)
            assert all(v==0 for key in('face','source_in','source_out')for row in q[key]for v in row)and q['conduction']==[0.,0.]
            assert parent['status']==0 and parent['admissible']and parent['evaluated']and not parent['phase_equilibrium']and not parent['whole_swap']
            for key,vals in ref.items():
                limits=[ML/16,ML/16,EL/16]if key=='columns'else[ML/16 if key in('mass_residual','phase_column')else EL/16]*len(vals)
                assert len(parent[key])==len(vals)and all(abs(EX(v)-D(f))<=limit for v,f,limit in zip(parent[key],vals,limits))
            local_mass=max(abs(D(x))for x in ref['mass_residual']);local_energy=max(abs(D(x))for x in ref['energy_residual']);assert local_mass<=ML and local_energy<=EL
            origin_error=energy(p,EX(a['temperature']))-energy(p,EX(init['temperature']))-cumulative;assert abs(origin_error)<=EL
            root=physical_root(p,init['temperature'],cumulative);temperature_error=abs(EX(a['temperature'])-root);assert temperature_error<=D('1e-10')
            actual_origin_error=EX(parent['u1'][0])-a['origin']-a['exterior'];assert abs(actual_origin_error-s['reported_residual'])<=D('1e-28')and abs(actual_origin_error)<=EL
            water=(folder/f'step-{i}-water.txt').read_text().splitlines()
            assert water[0].split()==['T','T','T','T','1']and water[1]==water[2]==identity
            assert list(map(int,water[5].split()))==[a['generation']]*2 and list(map(float,water[6].split()))==[b['time'],a['time']]*2
            observed=list(map(float,water[7].split()));assert len(observed)==6 and observed[0]==observed[1]and observed[2:]==[0.]*4
            assert abs(EX(observed[0])-phase(p,EX(a['temperature']))[2])<=ML and water[8].split()==['0','0','T']
            binding_error=max(abs(sum(EX(q[key][j][0])for j in range(2))-EX(observed[k]))for k,key in enumerate(('m0','m1')))
            residuals=list(map(D,water[9].split()));assert len(residuals)==3 and abs(residuals[0]-binding_error)<=D('1e-30')and residuals[1:]==[D(0),D(0)]and max(residuals)<=ML
            max_mass=max(max_mass,local_mass);max_energy=max(max_energy,local_energy);max_origin=max(max_origin,abs(origin_error));max_root=max(max_root,temperature_error)
            rows.append(dict(mode=mode,index=i,temperature_C=a['temperature'],liquid_kg_m2=q['m1'][0][0],ice_kg_m2=q['m1'][1][0],maximum_local_mass_residual_kg_m2=str(local_mass),local_caloric_energy_residual_J_m2=str(local_energy),independent_physical_fixed_origin_residual_J_m2=str(origin_error),independent_scalar_temperature_error_C=str(temperature_error),binding_residual_kg_m2=str(binding_error),all_actual_before_refusal_retry_and_commit_words_exact=True))
            previous=a
        assert(folder/'final.bin').read_bytes()==(folder/'step-5-committed.bin').read_bytes()
        assert previous['temperature']==init['temperature']and previous['exterior']==0
    for i in(3,4,5):
        for suffix in('before.bin','after-trial.bin','direct.bin','candidate.bin','committed.bin','caloric.txt','caloric.bin','parent.txt','water.txt'):
            assert(directory/'hot'/f'step-{i}-{suffix}').read_bytes()==(directory/'cold'/f'step-{i}-{suffix}').read_bytes()
    assert any(v['ice_kg_m2']>0 for v in rows)and all(v['ice_kg_m2']==0 for v in rows if v['index']in(1,2,5))
    return dict(optimization=build['optimization'],actual_binary_source=SCI,executable_sha256=producer['executable_sha256'],original_observation_files_exact=preserved,component_processes=2,accepted_closed_thermal_intervals=len(rows),actual_trial_calls=34,actual_factory_refusals=22,actual_native_refusals=24,actual_thermal_refusals=18,maximum_constitutive_phase_mass_error_kg_m2=str(max_phase),maximum_local_mass_residual_kg_m2=str(max_mass),maximum_local_energy_residual_J_m2=str(max_energy),maximum_independent_physical_fixed_origin_residual_J_m2=str(max_origin),maximum_independent_scalar_temperature_error_C=str(max_root),all_raw_native_refusal_targets_exact=True,all_raw_thermal_refusal_targets_and_unpublished_ledgers_exact=True,all_own_cold_state_and_actual_parent_bytes_exact=True,contexts=rows,phase_curve=grid_rows)
def read(O0,O2,output):
    assert not git('status','--porcelain');raw=git('show',DATA+':'+PATH);assert H(raw)==SHA
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
    for name,pin in mf['files'].items():
        b=z.read(pin['member']);assert len(b)==pin['bytes']and H(b)==pin['sha256']
    with localcontext()as ctx:
        ctx.prec=100;variants=[read_variant(O0,z,mf),read_variant(O2,z,mf)]
    report=dict(status='INDEPENDENT_LOCAL_EXPLICIT_CLOSED_SOIL_PHASE_MASS_FULL_ENERGY_REFUSAL_AND_COLD_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),actual_binary_source=SCI,initial_observations_data=DATA,variants=variants,bounded_physical_closed_thermal_step_qualified=True,bounded_selected_constitutive_curve_qualified=True,field_calibration_or_historical_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,model_executions=0,original_model_periods=0,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(report,indent=2));print(report['status']);return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.O0,a.O2,a.output)
