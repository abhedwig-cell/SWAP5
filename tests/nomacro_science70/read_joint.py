"""Independent actual-water / full warm exterior / complete own native read."""
import argparse,copy,hashlib,json,math,struct,subprocess,sys
from decimal import Decimal as D,localcontext
from pathlib import Path
from fractions import Fraction
import mpmath as mp
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science58.read import quad
from tests.nomacro_science63.read import state as thermal_state
from tests.nomacro_science62.read import packet
from tests.nomacro_energy13.oracle import observe as oracle
from tests.nomacro_science60.read import hv
H=lambda b:hashlib.sha256(b).hexdigest();EX=lambda v:D.from_float(float(v));EL=D('1e-5');ML=D('1e-12')

def state(raw):
    magic,version,n,childwords=struct.unpack_from('<qqqq',raw)
    assert 1<=n<=256 and len(raw)==8*(80+11*n)
    assert (magic,version,childwords)==(0x53354A5745303636,1,52+9*n)
    identity=raw[32:96].decode();generation,time=struct.unpack_from('<qd',raw,96)
    v=struct.unpack_from('<'+str(2*n+2)+'d',raw,112);head=list(v[:n]);theta=list(v[n:2*n]);pond,gwl=v[-2:]
    assert generation>=0 and all(map(math.isfinite,[time,*v])) and pond==0
    o=128+16*n;e=o+48;childstart=e+48
    origin=[quad(raw[o+16*j:o+16*(j+1)]) for j in range(3)]
    exterior=[quad(raw[e+16*j:e+16*(j+1)]) for j in range(3)]
    child=thermal_state(raw[childstart:]);assert child['generation']==generation and child['time']==time and child['surface']==[0.,0.,0.]
    assert child['cells']==n
    return dict(identity=identity,generation=generation,time=time,head=head,theta=theta,origin=origin,exterior=exterior,thermal=child)

def stocks(material,s):
    total=[D(0)]*3;coherence=[];caloric=D(0)
    for j,m in enumerate(material):
        dz,bg,tr,phi,rho,cw,rhog,cg=m;cell=s['thermal']['soil']['cell'][j];t=EX(cell['temperature']);theta=EX(s['theta'][j])
        assert t>0 and tr<theta<=phi
        water=rho*(dz/100)*theta;gas=rhog*(dz/100)*(phi-theta)
        energy=(bg+water*cw+gas*cg)*t
        total=[a+b for a,b in zip(total,[energy,water,gas])]
        coherence.append(water-EX(cell['water']))
        thermal_gas=rhog*EX(float(dz)/100)*(phi-EX(cell['theta']))
        caloric+=energy-(bg+EX(cell['water'])*cw+thermal_gas*cg)*t
    assert max(map(abs,coherence))<=ML and abs(caloric)<=EL/64
    residual=[a-b-c for a,b,c in zip(total,s['origin'],s['exterior'])]
    assert abs(residual[0])<=EL and max(map(abs,residual[1:]))<=ML
    return total,coherence,caloric

def exact_quad(raw):
    bits=int.from_bytes(raw,'little');exp=(bits>>112)&0x7fff;fraction=bits&((1<<112)-1)
    if exp==0 and fraction==0:return Fraction(0)
    assert 0<exp<0x7fff
    power=exp-16383-112;value=Fraction((1<<112)+fraction)
    value=value*(1<<power) if power>=0 else value/Fraction(1<<(-power))
    return -value if bits>>127 else value

def native_history_controls(folder,before,physical,counts,images):
    n=struct.unpack_from('<q',before,16)[0];o=128+16*n;e=o+48;child=e+48
    old_origin=[exact_quad(before[o+16*j:o+16+16*j]) for j in range(3)]
    old_ext=[exact_quad(before[e+16*j:e+16+16*j]) for j in range(3)]
    for j in range(1,15):
        stem='native-refusal-'+str(j)
        attempted=(folder/(stem+'-attempt.bin')).read_bytes();after=(folder/(stem+'-after.bin')).read_bytes()
        assert len(attempted)==len(after)==len(before)==8*(80+11*n) and after==before
        if j==1:assert attempted[:8]==bytes(8) and attempted[8:]==before[8:]
        elif j==2:assert attempted[32:40]==bytes(8) and attempted[:32]==before[:32] and attempted[40:]==before[40:]
        elif j==3:assert struct.unpack_from('<q',attempted,96)[0]==struct.unpack_from('<q',before,96)[0]+1
        elif j==4:assert exact_quad(attempted[o:o+16])==10**9
        elif j==5:assert struct.unpack_from('<d',attempted,112+8*n)[0]==.9
        elif j==6:assert attempted[child:child+8]==bytes(8) and attempted[:child]==before[:child] and attempted[child+8:]==before[child+8:]
        elif j==13:assert struct.unpack_from('<d',attempted,112+8*(2*n-1))[0]==.9
        elif j==14:assert struct.unpack_from('<q',attempted,16)[0]==n+1
        else:
            component=(j-7)%3;delta=[Fraction(1),Fraction(1,1<<10),Fraction(1,1<<20)][component] if j<=9 else [Fraction(1,1<<24),Fraction(1,1<<44),Fraction(1,1<<44)][component]
            allowed=set(range(e+16*component,e+16+16*component))
            if j<=9:allowed.update(range(o+16*component,o+16+16*component))
            changed={at for at,(a,b) in enumerate(zip(attempted,before)) if a!=b};assert changed and changed<=allowed
            origins=[exact_quad(attempted[o+16*k:o+16+16*k]) for k in range(3)]
            ext=[exact_quad(attempted[e+16*k:e+16+16*k]) for k in range(3)]
            expected_origin=[Fraction(0)]*3;expected_ext=[Fraction(0)]*3
            if j<=9:expected_origin[component]=delta;expected_ext[component]=-delta
            else:expected_ext[component]=delta
            assert [a-b for a,b in zip(origins,old_origin)]==expected_origin
            assert [a-b for a,b in zip(ext,old_ext)]==expected_ext
            # These inputs satisfy the numerical balances. Their structural
            # history mismatch must still refuse before any publication.
            r=[physical[k]-quad(attempted[o+16*k:o+16+16*k])-quad(attempted[e+16*k:e+16+16*k]) for k in range(3)]
            assert abs(r[0])<=EL and max(map(abs,r[1:]))<=ML
            assert attempted[child:]==before[child:]
        images[stem+'-attempt']=H(attempted);images[stem+'-after']=H(after)

def main(directory,output,nodes):
    actual_reader=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    build=json.loads((directory/'BUILD.json').read_bytes());source=build['actual_source']
    assert build['status']=='ACTUAL_GENERIC_WARM_TRANSACTIONS_EXECUTED_INDEPENDENT_READ_PENDING'
    assert build['compiled_closure_files']==35
    assert H((directory/'joint66.exe').read_bytes())==build['executable_sha256']
    assert all(e['returncode']==0 for e in build['events'])
    canonical=build['canonical_compiled_model_source_sha256']
    # One Git batch reads every actual producer blob; all individual hashes remain mandatory.
    specs=[source+':'+path for path in canonical]
    batch=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(specs)+'\n').encode(),cwd=ROOT,capture_output=True,check=True).stdout
    position=0
    for path,pin in canonical.items():
        end=batch.index(b'\n',position);header=batch[position:end].split();assert len(header)==3 and header[1]==b'blob'
        size=int(header[2]);position=end+1;body=batch[position:position+size];position+=size
        assert len(body)==size and H(body)==pin and batch[position:position+1]==b'\n',(path,pin)
        position+=1
    assert position==len(batch)
    seed=(directory/'original-warm34.bits').read_bytes();assert H(seed)==build['original_state_seed_sha256']
    identity=H(b'JOINT66_MODEL_V1\0'+json.dumps(canonical,sort_keys=True).encode()+b'\0'+str(nodes).encode()+b'\0'+seed)
    context_ids=[identity,H(('THERMAL66:'+identity).encode()),H(('SOIL66:'+identity).encode())]
    grid=next(v for v in build['grids'] if v['nodes']==nodes)
    assert grid['context_ids']==context_ids and grid['full_own_cold_final_exact']
    directory=directory/('N'+str(nodes))
    maxima={k:D(0) for k in ['energy','water','gas','local_energy','local_water','origin_energy','caloric_coherence','Darcy_cm_day','constitutive_water_kg_m2']}
    rows=[];images={};counts=dict(accepted=0,water_refusal=0,late_heat_refusal=0,native_refusal=0);fixed_origin=None
    with localcontext() as ctx,mp.workdps(70):
        ctx.prec=70
        for mode,folder,start in [('hot',directory/'hot',1),('cold',directory/'cold',4)]:
            lines=iter((folder/'joint66.txt').read_text().splitlines())
            assert next(lines)=='JOINT70_ACTUAL_REFERENCE_DISTRIBUTED_PORTS_COMPLETE_WARM_EXTERIOR_V1'
            assert [next(lines) for _ in range(3)]==context_ids
            def row(tag,n,quad=False):
                fields=next(lines).split();assert fields[0]==tag and len(fields)==n+1,(tag,fields)
                return [D(v) if quad else EX(v) for v in fields[1:]]
            assert next(lines).split()==['GRID',str(nodes)]
            profile=build.get('input_profile','zero');assert profile in ['zero','cycle']
            assert next(lines).strip()=='PROFILE'+profile
            surface=row('SURFACE',7);material=[];hyd=[]
            for j in range(1,nodes+1):
                v=row('MATERIAL',9);assert v[0]==j;material.append(v[1:])
                v=row('HYDRAULIC',8);assert v[0]==j;hyd.append(v[1:])
            conductance,retention,albedo,emissivity,sigma,air_contact,seconds=surface
            assert retention==0 and seconds==86400
            def mvg(c,h):
                tr,phi,ks,alpha,l,n,m=c;h=mp.mpf(str(h));n=mp.mpf(str(n));m=mp.mpf(str(m))
                se=(1+(mp.mpf(str(alpha))*abs(h))**n)**(-m)
                theta=mp.mpf(str(tr))+(mp.mpf(str(phi))-mp.mpf(str(tr)))*se
                if h>=0:theta=mp.mpf(str(phi));se=mp.mpf(1)
                elif h>mp.mpf('-.01'):
                    critical=mp.mpf(str(tr))+(mp.mpf(str(phi))-mp.mpf(str(tr)))*(1+(mp.mpf(str(alpha))*mp.mpf('.01'))**n)**(-m)
                    theta=critical+(mp.mpf(str(phi))-critical)/mp.mpf('.01')*(h+mp.mpf('.01'))
                    se=(theta-mp.mpf(str(tr)))/(mp.mpf(str(phi))-mp.mpf(str(tr)))
                kval=mp.mpf(str(ks)) if se>mp.mpf('.999999') else mp.mpf(str(ks))*se**mp.mpf(str(l))*(1-(1-se**(1/m))**m)**2
                return D(str(theta)),D(str(kval))
            for i in range(start,7):
                fields=next(lines).split();assert fields==['STEP',str(i),str(i-1)]
                time,requested=row('TIME',2);h0=row('H0',nodes);w0=row('W0',nodes);t0=row('T0',nodes)
                rain,rainT,sw,lw=row('FORCING',4);bottom_flux,bottom_heat,bottom_T=row('BOTTOM',3)
                evap=row('EVAPORATION',1)[0];irrigation=row('IRRIGATION_RATE',nodes);drain1=row('DRAINAGE_RATE_1',nodes);drain2=row('DRAINAGE_RATE_2',nodes);root_rate=row('ROOT_RATE',nodes);cell_heat=row('CELL_HEAT',nodes)
                assert bottom_T==5
                if profile=='zero':
                    assert bottom_flux==bottom_heat==evap==0 and all(v==0 for v in irrigation+drain1+drain2+root_rate+cell_heat)
                else:
                    assert bottom_flux==(25 if i in [2,6] else -25) and bottom_heat==(-100 if i%2==0 else 100)
                    assert rain==(D(0) if i in [4,6] else EX([.1,.08,.12,.1,.09,.11][i-1]))
                    assert evap==(EX(1e-5*(1+.1*i)) if i in [4,6] else D(0))
                    assert irrigation==[EX(.2*j) if i in [1,5,6] else D(0) for j in range(1,nodes+1)]
                    assert drain1==[EX(.05*j) if i in [2,5,6] else D(0) for j in range(1,nodes+1)]
                    assert drain2==[EX(.02*j) if i in [2,5,6] else D(0) for j in range(1,nodes+1)]
                    assert root_rate==[EX(.1*j) if i in [3,5,6] else D(0) for j in range(1,nodes+1)]
                    assert cell_heat==[D((-1)**j)*D('.5') if i>=5 else D(0) for j in range(1,nodes+1)]
                h1=row('H1',nodes);w1=row('W1',nodes);t1=row('T1',nodes)
                reported0=row('STOCK0',3,True);reported1=row('STOCK1',3,True);ext=row('EXTERIOR',3,True)
                residual=row('RESIDUAL',3,True);origin_residual=row('ORIGIN_RESIDUAL',3,True)
                origin=row('ORIGIN',3,True);cumulative=row('CUMULATIVE',3,True)
                faces=row('WATER_FACE',nodes+1);native_source=row('NATIVE_SOURCE',nodes);native_sink=row('NATIVE_SINK',nodes);native_root=row('NATIVE_ROOT',nodes)
                actualdt=row('WATER_DT',1)[0];kmean=row('WATER_KMEAN',nodes+1);gradient=row('WATER_GRADIENT',nodes-1)
                assert max(abs(native_source[j]-10*actualdt*irrigation[j]) for j in range(nodes))<=ML
                assert max(abs(native_root[j]-10*actualdt*root_rate[j]) for j in range(nodes))<=ML
                assert max(abs(native_sink[j]-10*actualdt*(drain1[j]+drain2[j])-native_root[j]) for j in range(nodes))<=ML
                native_local=row('NATIVE_LOCAL_WATER',nodes,True);local=row('LOCAL_WATER',nodes,True)
                coherence=row('WATER_COHERENCE',nodes,True);caloric=row('CALORIC_COHERENCE',1,True)[0]
                skin,liquid,donor=row('SURFACE_ACTUAL',3);atmosphere_parts=row('ATMOSPHERE_PARTS',4,True)
                stem='step-'+str(i);before=(folder/(stem+'-before.bin')).read_bytes();after=(folder/(stem+'-committed.bin')).read_bytes()
                a=state(before);b=state(after)
                assert a['identity']==b['identity']==identity and a['generation']==i-1 and b['generation']==i
                assert list(map(EX,a['head']))==h0 and list(map(EX,b['head']))==h1
                assert list(map(EX,a['theta']))==w0 and list(map(EX,b['theta']))==w1
                assert [EX(v['temperature']) for v in a['thermal']['soil']['cell']]==t0
                assert [EX(v['temperature']) for v in b['thermal']['soil']['cell']]==t1
                assert EX(a['time'])==time and EX(b['time'])-EX(a['time'])==actualdt
                assert b['time']==float(a['time']+float(requested))
                for suffix in ['direct','retry','after-stale']:
                    raw=(folder/(stem+'-'+suffix+'.bin')).read_bytes();assert raw==after;images[mode+'/'+stem+'-'+suffix]=H(raw)
                for suffix in ['water-refused','heat-refused']:
                    raw=(folder/(stem+'-'+suffix+'.bin')).read_bytes();assert raw==before;images[mode+'/'+stem+'-'+suffix]=H(raw)
                physical0,c0,e0=stocks(material,a);physical1,c1,e1=stocks(material,b)
                if mode=='hot' and i==1:
                    assert a['exterior']==[0,0,0];fixed_origin=list(a['origin'])
                assert a['origin']==b['origin']==fixed_origin
                assert a['exterior']==a['thermal']['exterior'] and b['exterior']==b['thermal']['exterior']
                assert max(abs(x-y) for x,y in zip(physical0,reported0))<D('1e-20')
                assert max(abs(x-y) for x,y in zip(physical1,reported1))<D('1e-20')
                assert max(abs(x-y) for x,y in zip(c1,coherence))<D('1e-25') and abs(e1-caloric)<D('1e-20')
                assert max(abs(x-y) for x,y in zip(origin,b['origin']))<D('1e-25')
                assert max(abs(x-y) for x,y in zip(cumulative,b['exterior']))<D('1e-25')
                dz=[v[0] for v in material]
                recomputed=[10*dz[j]*(w1[j]-w0[j])-faces[j]+faces[j+1]-native_source[j]+native_sink[j] for j in range(nodes)]
                assert max(abs(x-y) for x,y in zip(local,recomputed))<D('1e-25')
                assert max(map(abs,recomputed))<=ML and max(abs(x-y) for x,y in zip(recomputed,native_local))<=ML
                constitutive=max(abs(10*dz[j]*(w1[j]-mvg(hyd[j],h1[j])[0])) for j in range(nodes))
                assert constitutive<=ML
                darcy=D(0)
                for j in range(1,nodes):
                    kg=(mvg(hyd[j-1],h0[j-1])[1]+mvg(hyd[j],h0[j])[1])/2
                    grad=(h1[j-1]-h1[j])/((dz[j-1]+dz[j])/2)+1
                    error=abs(kg*grad-faces[j]/(10*actualdt));darcy=max(darcy,error)
                    assert error<=D('1e-9') and abs(kmean[j]-kg)<=D('1e-9')
                    assert abs(gradient[j-1]-grad)<=D('1e-12')
                assert abs(liquid-faces[0])<=ML and abs(rain-evap-faces[0])<=ML
                assert donor==(skin if liquid>0 else t1[0])
                assert abs(faces[-1]+10*bottom_flux*actualdt)<=ML
                q,ledger,reference=packet(folder,stem+'-soil')
                assert q['phase']==[1,3,4] and list(map(EX,q['face'][0]))==faces
                assert all(x==0 for x in q['m0'][1]+q['m1'][1]+q['face'][1]+q['face'][2]+q['source_in'][1]+q['source_out'][1])
                assert list(map(EX,q['source_in'][0]))==native_source and list(map(EX,q['source_out'][0]))==native_sink
                assert list(map(EX,q['heat']))==cell_heat
                assert all(EX(t)==10 for t in q['source_t'][0]+q['source_t'][2])
                for j in range(nodes):
                    if native_source[j]>0:assert q['source_t_known'][0][j]
                assert all(x==0 for phase in q['transfer'] for other in phase for x in other)
                assert list(map(EX,q['solid']))==[m[1] for m in material] and EX(q['cp'][0])==material[0][5] and EX(q['cp'][2])==material[0][7]
                assert list(map(EX,q['t0']))==t0 and list(map(EX,q['t1']))==t1
                local_energy=max(abs(D(x)) for x in reference['energy_residual']);assert local_energy<=EL
                duration=actualdt*seconds
                terms=[(1-albedo)*sw,emissivity*lw,emissivity*sigma*duration*(skin+D('273.15'))**4,air_contact*duration*(10-skin)]
                assert max(abs(x-y) for x,y in zip(terms,atmosphere_parts))<=EL/64
                atmospheric=terms[0]+terms[1]-terms[2]+terms[3]
                gas_ports=sum((EX(q['cp'][2])*(EX(si)*EX(ts)-EX(so)*t) for si,so,ts,t in zip(q['source_in'][2],q['source_out'][2],q['source_t'][2],t1)),D(0))
                gas_mass=sum(map(EX,q['source_in'][2]),D(0))-sum(map(EX,q['source_out'][2]),D(0))
                bottom_adv=faces[-1]*material[-1][5]*(t1[-1] if faces[-1]>0 else bottom_T)
                assert EX(q['conduction'][-1])==-bottom_heat
                if faces[-1]<0:assert q['boundary_t_known'][0][1] and EX(q['boundary_t'][0][1])==bottom_T
                distributed=sum((material[j][5]*(native_source[j]*EX(q['source_t'][0][j])-native_sink[j]*t1[j]) for j in range(nodes)),D(0))
                expected=[atmospheric+rain*material[0][5]*rainT-evap*hv(skin)+gas_ports+bottom_heat-bottom_adv+distributed+sum(cell_heat),rain-evap-faces[-1]+sum(native_source)-sum(native_sink),gas_mass]
                if sum(native_root)>0:
                    root_export=sum((material[j][5]*native_root[j]*t1[j] for j in range(nodes)),D(0))
                    assert abs(expected[0]+root_export-ext[0])>EL
                if sum(native_source)>0:assert abs(expected[0]-sum(material[j][5]*native_source[j]*EX(q['source_t'][0][j]) for j in range(nodes))-ext[0])>EL
                if evap>0:assert abs(expected[0]+evap*hv(skin)-ext[0])>EL
                if bottom_heat!=0:assert abs(expected[0]-bottom_heat-ext[0])>EL
                if bottom_adv!=0:assert abs(expected[0]+2*bottom_adv-ext[0])>EL
                assert abs(expected[0]-ext[0])<=EL/64 and max(abs(x-y) for x,y in zip(expected[1:],ext[1:]))<=ML
                # Surface conduction and water export are INTERNAL, not extra exterior sources.
                assert abs(EX(q['conduction'][0])-conductance*duration*(skin-t1[0]))<=EL/64
                rr=[x-y-z for x,y,z in zip(physical1,physical0,expected)]
                assert abs(rr[0])<=EL and max(map(abs,rr[1:]))<=ML
                assert max(abs(x-y) for x,y in zip(rr,residual))<=EL/64
                assert abs(gas_ports)>EL and abs(expected[0]+liquid*material[0][5]*skin-ext[0])>EL
                if nodes>1:
                    bad=copy.deepcopy(q);bad['conduction'][1]+=1
                    counter=oracle(bad);assert max(abs(D(x)) for x in counter['energy_residual'])>EL and abs(D(counter['columns'][2]))<=EL
                for j,expected_status in [(1,6613),(2,6614)]:
                    fields=next(lines).split();assert fields[0]=='ACTUAL_REFUSAL' and int(fields[1])==j and int(fields[2])==expected_status
                    assert int(fields[3])=={1:2,2:1}[j] and int(fields[4])==1
                    if j==2:assert int(fields[6])>=1
                    counts['water_refusal' if j==1 else 'late_heat_refusal']+=1
                fields=next(lines).split()
                if bottom_flux>0:
                    assert fields==['BOTTOM_DONOR_REFUSAL','6614','1','6301'],fields
                    assert (folder/(stem+'-donor-refused.bin')).read_bytes()==before
                elif bottom_flux<0:
                    assert fields==['BOTTOM_OUTFLOW_UNKNOWN_DONOR_EXACT']
                    assert (folder/(stem+'-outflow-unknown-donor.bin')).read_bytes()==after
                else:
                    assert fields==['BOTTOM_ZERO_OLD_ENTRY_EXACT']
                    assert (folder/(stem+'-old-entry.bin')).read_bytes()==after
                assert next(lines).split()==['BOTTOM_NONFINITE_REFUSAL','6611','0']
                assert (folder/(stem+'-nonfinite-refused.bin')).read_bytes()==before
                fields=next(lines).split()
                if any(v>0 for v in irrigation):
                    assert fields==['SOURCE_DONOR_REFUSAL','6614','1','6301'],fields
                    assert (folder/(stem+'-source-donor-refused.bin')).read_bytes()==before
                else:
                    assert fields==['SOURCE_OUTFLOW_UNKNOWN_DONOR_EXACT']
                    assert (folder/(stem+'-source-outflow-unknown-donor.bin')).read_bytes()==after
                for j in [1,2]:
                    assert next(lines).split()==['ROOT_INPUT_REFUSAL',str(j),'6611','0']
                    suffix='root-nonfinite' if j==1 else 'root-bad-shape'
                    assert (folder/(stem+'-'+suffix+'.bin')).read_bytes()==before
                if i==3:
                    native_history_controls(folder,before,physical0,counts,images)
                    for j in range(1,15):assert next(lines).split()==['NATIVE_REFUSAL',str(j),'6617'];counts['native_refusal']+=1
                fields=next(lines).split();assert fields[:2]==['ACCEPTED',str(i)] and int(fields[2])>1
                counts['accepted']+=1
                for key,value in [('energy',abs(rr[0])),('water',abs(rr[1])),('gas',abs(rr[2])),('local_energy',local_energy),('local_water',max(map(abs,local))),('origin_energy',abs(origin_residual[0])),('caloric_coherence',abs(caloric)),('Darcy_cm_day',darcy),('constitutive_water_kg_m2',constitutive)]:maxima[key]=max(maxima[key],value)
                rows.append(dict(mode=mode,step=i,true_exterior=[str(v) for v in expected],physical_residual=[str(v) for v in rr],local_energy_max=str(local_energy),native_irrigation_kg_m2=[str(v) for v in native_source],native_combined_sink_kg_m2=[str(v) for v in native_sink],native_root_kg_m2=[str(v) for v in native_root],evaporation_kg_m2=str(evap),root_sensible_export_J_m2=str(sum((material[j][5]*native_root[j]*t1[j] for j in range(nodes)),D(0))),distributed_liquid_sensible_net_J_m2=str(distributed),vapor_export_J_m2=str(evap*hv(skin)),incoming_source_donor_actually_refused=any(v>0 for v in native_source)))
            assert next(lines,None) is None
        assert (directory/'hot/final.bin').read_bytes()==(directory/'cold/final.bin').read_bytes()
        for i in range(4,7):
            for suffix in ['before','direct','retry','committed','after-stale']:
                name=f'step-{i}-{suffix}.bin';assert (directory/'hot'/name).read_bytes()==(directory/'cold'/name).read_bytes()
    attempts=[(directory/'hot'/f'native-refusal-{j}-attempt.bin').read_bytes() for j in range(1,15)]
    distinct=len(set(attempts));assert distinct==(13 if nodes==1 else 14)
    if nodes==1:assert attempts[4]==attempts[12]
    assert actual_reader==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    features=dict(root_active_rows=sum(any(D(v)>0 for v in row['native_root_kg_m2']) for row in rows),irrigation_active_rows=sum(any(D(v)>0 for v in row['native_irrigation_kg_m2']) for row in rows),drainage_active_rows=sum(any(D(a)-D(b)>ML for a,b in zip(row['native_combined_sink_kg_m2'],row['native_root_kg_m2'])) for row in rows),bare_evaporation_rows=sum(D(row['evaporation_kg_m2'])>0 for row in rows),incoming_source_donor_refusals=sum(row['incoming_source_donor_actually_refused'] for row in rows),root_input_refusals=2*counts['accepted'])
    assert features==dict(root_active_rows=5 if profile=='cycle' else 0,irrigation_active_rows=5 if profile=='cycle' else 0,drainage_active_rows=5 if profile=='cycle' else 0,bare_evaporation_rows=4 if profile=='cycle' else 0,incoming_source_donor_refusals=5 if profile=='cycle' else 0,root_input_refusals=18)
    result=dict(features=features,root_physiology_or_plant_state_qualified=False,bounded_distributed_port_composition_qualified=profile=='cycle',status='BOUNDED_DISTRIBUTED_WATER_ROOT_DRAINAGE_IRRIGATION_BARE_EVAP_WARM_ENERGY_INDEPENDENTLY_READ',input_profile=profile,actual_producer=source,
        actual_reader=actual_reader,reader_source_frozen_during_read=True,counts=counts,maxima={k:str(v) for k,v in maxima.items()},
        rows=rows,selected_beforeimage_sha256=images,actual_full_parent_native_bytes=8*(80+11*nodes),nodes=nodes,full_own_hot_cold_exact=True,
        actual_late_heat_and_water_refusal_full_beforeimages_exact=True,shared_internal_water_double_count_refused=True,
        equal_opposite_local_energy_error_with_unchanged_column_refused=nodes>1,interior_face_counterexample_role='NOT_APPLICABLE_NO_INTERIOR_FACE' if nodes==1 else 'ACTUALLY_REFUSED',gas_exterior_omission_exceeds_fixed_energy_budget=True,
        bounded_local_joint_warm_qualified=True,context_fixed_origins_and_shared_exterior_exact=True,all_fourteen_native_attempted_and_after_frames_read=True,native_distinct_malformed_inputs=distinct,native_joint_four_qualified=False,whole_SWAP_energy_qualified=False,
        universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,
        reader_model_executions=0,reader_compiler_executions=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['rows','selected_beforeimage_sha256']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--nodes',type=int,required=True)
    a=p.parse_args();main(a.directory,a.output,a.nodes)
