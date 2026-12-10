"""Independent 100-digit inventories, actual caloric parents and cell equations."""
import argparse,copy,hashlib,json,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
from tests.nomacro_energy52.make_cases import matrix
from app.soil_energy08.protocol import frames,read_request,read_result
from tests.nomacro_energy39.reference import stock,exterior,atmosphere,dense,same,E08
from tests.nomacro_energy42.reference import phase_input,atmosphere_input
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify,inventory
from tests.nomacro_energy48.reference import cell
H=lambda b:hashlib.sha256(b).hexdigest();EX=lambda v:D.from_float(float(v))
S=D(10000);EL=D('1e-5');ML=D('1e-12')
def result_packet(path):
    lines=iter(path.read_text().splitlines());head=next(lines).split();assert len(head)==3 and head[2]=='F'
    status=int(head[0]);produced=head[1]=='T';v=list(map(D,next(lines).split()));assert len(v)==11
    q=soil=None
    if produced:q=read_request(lines);soil=read_result(lines,len(q['dz']))
    else:assert not any(v)
    assert next(lines,None) is None
    return status,produced,v,q,soil
def read(directory,output):
    scope=check();execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['returncode']==0
    suite=json.loads((directory/'SCENARIOS.json').read_bytes());assert suite==matrix() and H((directory/'SCENARIOS.json').read_bytes())==execution['scenario_sha256']
    cases=suite['cases'];assert execution['actual_reported_cases']==len(cases)==19
    # Actual leaf mathematics is unchanged; no old owner or old HEAD is executed.
    for path in ['reference/soil-energy08/oracle.py','tests/nomacro_energy33/reference.py','tests/nomacro_energy39/reference.py','tests/nomacro_energy42/reference.py','tests/nomacro_energy48/reference.py']:
        assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',execution['actual_build_source']+':'+path)
    parent_rows={int(n):(q,r)for n,dt,q,r in frames(directory/'SOIL_PARENT.txt')}
    roles=[];observations={};forcing={}
    for line in (directory/'STDOUT.txt').read_text().splitlines():
        row=line.split()
        if row[0]=='SOIL52':roles.append(tuple(map(int,row[1:5]))+(row[5]=='T',))
        elif row[0]=='CASE52':
            i,mode,ps,status,calls,phase_status=map(int,row[1:7]);assert len(row)==9
            observations[i]=(mode,ps,status,calls,phase_status,row[7]=='T');assert row[8]=='F'
        else:assert row[0]=='FORCING52' and len(row)==10;forcing[i]=list(map(D,row[1:]))
    assert list(parent_rows)==list(range(1,len(roles)+1))
    reports=[];maxcell=D(0);maxwhole=D(0);maxmass=D(0);phase_calls=0
    with localcontext() as ctx:
        ctx.prec=100
        for i,role,n,status,produced in roles:
            q,r=parent_rows[n];assert r['status']==status and r['produced']==produced
            if produced:maxcell=max(maxcell,cell(q,r))
            else:
                assert i in [14,18] and role==0 and status==4
                if i==14:assert q['water_face'][-1]<0 and not q['water_boundary_available'][1]
                else:assert q['gas_in'][1]>0 and not q['gas_source_available'][1]
        direct=(directory/'DIRECT.txt').read_bytes();baseline=result_packet(directory/'DIRECT.txt');assert baseline[1]
        direct_phase=Record((directory/'DIRECT_PHASE.bin').read_bytes()).result()
        for i,case in enumerate(cases,1):
            c=case['input'];mode,ps,status,calls,parent_status,produced=observations[i]
            assert mode==case['mode'] and status==case['expected_status'] and produced==case['expected_produced'] and calls==case['expected_phase_calls']
            raw=(directory/f'PHASE-{i}.bin').read_bytes();assert raw==(directory/f'PHASE-AFTER-{i}.bin').read_bytes();p=Record(raw).result();assert p['status']==parent_status
            assert (directory/f'BEFORE-{i}.txt').read_bytes()==(directory/f'AFTER-{i}.txt').read_bytes()
            assert (directory/f'RESULT-{i}.txt').read_bytes()==(directory/f'PLAIN-{i}.txt').read_bytes()
            assert (directory/f'RETRY-{i}.txt').read_bytes()==direct
            q0=read_request(iter((directory/f'BEFORE-{i}.txt').read_text().splitlines()))
            assert q0['dz']==[5.,10.] and q0['water0']==[.20,.25] and q0['conductance']==[.01]
            assert q0['temperature0']==([15.,-1.]if mode==12 else[16.,15.]if mode==15 else[15.,15.])
            st,ok,v,q,r=result_packet(directory/f'RESULT-{i}.txt');assert (st,ok)==(status,produced)
            phase_semantic=None
            contact,qa,snow,rain,snow_t,rain_t,heat,sub,retention=forcing[i]
            if calls:
                phase_calls+=1
                fresh_qa,_=atmosphere(atmosphere_input(c),D(0));fresh_contact=S*EX(c['k'])*EX(15)
                assert abs(qa-fresh_qa)<D('1e-24') and abs(contact-fresh_contact)<D('1e-24')
                assert abs(EX(float(heat))-qa-contact)<EL/16
                assert list(map(float,[snow,rain,snow_t,rain_t,sub,retention]))==[c[k]for k in ['snow','rain','snow_t','rain_t','sublimation','retention']]
                phase_semantic=phase_qualify(dict(name=case['name'],status=parent_status,input=phase_input(c,float(heat))),p)
            else:assert not p['candidate_available'] and ps!=0
            current=[n for ci,role,n,ss,sp in roles if ci==i and role==0]
            if not produced:
                assert current==([next(n for ci,role,n,ss,sp in roles if ci==i and role==0)]if mode in [13,17]else[])
                reports.append(dict(case=i,name=case['name'],status=status,produced=False,phase_calls=calls,phase_parent=phase_semantic));continue
            assert ps==0 and current and len(current)==1 and same(parent_rows[current[0]][0],q) and same(parent_rows[current[0]][1],r)
            assert p['candidate_available'] and p['export_available'] and not p['temperature_available'] and p['candidate']==[0.,0.,0.]
            assert p['liquid_export']>0 and 0.<p['liquid_export_t']<=50.
            # Reconstruct the binary64 rounding from exact input values. The
            # printed real128 contact can lie on the other side of a binary64
            # midpoint after decimal rendering; it is an observation, not input.
            wanted=copy.deepcopy(q0);wanted['water_boundary_t'][0]=p['liquid_export_t'];wanted['water_boundary_available'][0]=True;wanted['heat_into'][0]=float(-fresh_contact/S);wanted['heat_available'][0]=True
            assert same(q,wanted)
            assert abs(10*EX(q['water_face'][0])-EX(p['liquid_export']))<=ML
            assert q['water_boundary_t'][0]==p['liquid_export_t']
            independent_temperature=dense(q)
            assert max(abs(EX(t)-z)for t,z in zip(r['temperature'],independent_temperature))<D('1e-11')
            sd=S*(stock(q,q['water1'],r['temperature'])-stock(q,q['water0'],q['temperature0']))
            pd=inventory(p['candidate'],c['cp'])-inventory([c['liquid'],c['ice'],c['t']],c['cp'])
            soil_all=S*exterior(q,r['temperature'])
            receive=S*EX(q['water_cp'])*EX(q['water_face'][0])*(EX(q['water_boundary_t'][0])-EX(q['reference']))
            drain=EX(p['liquid_export'])*4180*EX(p['liquid_export_t'])
            # Remove actual internal soil ports, rather than adding a second phase drain.
            external_soil=soil_all-S*EX(q['heat_into'][0])-receive
            incoming=EX(c['snow'])*(-333580+EX(c['cp'])*EX(c['snow_t']))+EX(c['rain'])*4180*EX(c['rain_t'])
            vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']))
            total_exterior=external_soil+qa+incoming-vapor
            whole=sd+pd-total_exterior
            mass=10*sum((EX(dz)*(EX(b)-EX(a))for dz,a,b in zip(q['dz'],q['water0'],q['water1'])),D(0))-10*(-EX(q['water_face'][-1])+sum((EX(a)-EX(b)for a,b in zip(q['water_in'],q['water_out'])),D(0)))+sum(map(EX,p['candidate'][:2]),D(0))-EX(c['liquid'])-EX(c['ice'])-EX(c['snow'])-EX(c['rain'])+EX(p['vapor_export'])
            transfer=10*EX(q['water_face'][0])-EX(p['liquid_export']);rounding=S*EX(q['heat_into'][0])+contact
            assert abs(whole)<=EL and abs(mass)<=ML and abs(receive-drain)<=EL
            assert abs(pd-qa-contact-incoming+vapor+drain)<=EL
            assert abs(sd-soil_all)<=EL
            fresh=[sd,pd,total_exterior,whole,mass,contact,qa,transfer,receive-drain,rounding,D(0)]
            assert max(abs(a-b)for a,b in zip(v,fresh))<D('1e-22')
            maxwhole=max(maxwhole,abs(whole));maxmass=max(maxmass,abs(mass))
            if i==1:
                # A changed shared conductive face hides in the column sum, not in cells.
                bad=copy.deepcopy(q);bad['conductance'][0]+=1.
                counter=E08.solve(bad,r['temperature']);assert abs(D(counter['column_residual']))<=D('1e-9') and max(map(lambda x:abs(D(x)),counter['cell_residual']))>D('1e-9')
                try:cell(bad,r)
                except AssertionError:local_control='EQUAL_OPPOSITE_LOCAL_ERRORS_WITH_COLUMN_CANCELLATION_REFUSED'
                else:raise AssertionError('Local failure hidden by column sum')
                assert abs(whole-contact)>EL;double_control='DOUBLE_COUNTED_INTERNAL_CONTACT_REFUSED'
            reports.append(dict(case=i,name=case['name'],status=status,produced=True,phase_calls=calls,actual_liquid_export_kg_m2=p['liquid_export'],actual_retained_ice_kg_m2=p['candidate'][1],actual_export_temperature_c=p['liquid_export_t'],full_energy_J_m2=str(whole),combined_mass_kg_m2=str(mass),internal_mass_kg_m2=str(transfer),internal_enthalpy_J_m2=str(receive-drain),phase_parent=phase_semantic))
        # Direct and every valid retry are actual produced parents, all accounted for.
        assert len([r for r in roles if r[0]==0])==1
        assert len([r for r in roles if r[1]==1])==19
        for ci,role,n,status,produced in roles:
            if ci==0 or role==1:assert same(parent_rows[n][0],baseline[3])and same(parent_rows[n][1],baseline[4])
        assert direct_phase==Record((directory/'PHASE-1.bin').read_bytes()).result()
    result=dict(status='E52_INDEPENDENT_100_DIGIT_TERMINAL_EXPLICIT_EMPTY_PHASE_COMPONENT_CELLS_FULL_ENERGY_AND_REAL_REFUSAL_RETRY_PASS',actual_reader_source=scope['actual_source'],original_actual_build_source=execution['actual_build_source'],original_actual_execution_source=execution['actual_execution_source'],positive_cases=4,negative_cases=15,actual_phase_parents=phase_calls+1,actual_soil_parents=len(roles),all_actual_parents_read=True,maximum_cell_J_cm2=str(maxcell),maximum_combined_interval_J_m2=str(maxwhole),maximum_combined_mass_kg_m2=str(maxmass),local_negative_control=local_control,internal_contact_negative_control=double_control,input_and_proposal_and_observer_and_direct_retry_bytes_exact=True,reports=reports,whole_transition_owner_qualified=False,actual_original_water_coupling_qualified=False,native_four_contexts_qualified=False,original_B1_default_unchanged=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+chr(10));print({k:v for k,v in result.items()if k!='reports'});return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
