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
H=lambda b:hashlib.sha256(b).hexdigest();EX=lambda v:D.from_float(float(v));EL=D('1e-5');ML=D('1e-12')

def state(raw):
    assert len(raw)==816
    magic,version,n,childwords=struct.unpack_from('<qqqq',raw)
    assert (magic,version,n,childwords)==(0x53354A5745303635,1,2,70)
    identity=raw[32:96].decode();generation,time=struct.unpack_from('<qd',raw,96)
    h0,h1,w0,w1,pond,gwl=struct.unpack_from('<6d',raw,112)
    assert generation>=0 and all(map(math.isfinite,[time,h0,h1,w0,w1,pond,gwl])) and pond==0
    origin=[quad(raw[160+16*j:176+16*j]) for j in range(3)]
    exterior=[quad(raw[208+16*j:224+16*j]) for j in range(3)]
    child=thermal_state(raw[256:]);assert child['generation']==generation and child['time']==time and child['surface']==[0.,0.,0.]
    return dict(identity=identity,generation=generation,time=time,head=[h0,h1],theta=[w0,w1],origin=origin,exterior=exterior,thermal=child)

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
    assert 0<exp<0x7fff
    power=exp-16383-112;value=Fraction((1<<112)+fraction)
    value=value*(1<<power) if power>=0 else value/Fraction(1<<(-power))
    return -value if bits>>127 else value

def native_history_controls(folder,before,physical,counts,images):
    old_origin=[exact_quad(before[160+16*j:176+16*j]) for j in range(3)]
    old_ext=[exact_quad(before[208+16*j:224+16*j]) for j in range(3)]
    for j in range(1,13):
        stem='native-refusal-'+str(j)
        attempted=(folder/(stem+'-attempt.bin')).read_bytes();after=(folder/(stem+'-after.bin')).read_bytes()
        assert len(attempted)==len(after)==len(before)==816 and after==before
        if j==1:assert attempted[:8]==bytes(8) and attempted[8:]==before[8:]
        elif j==2:assert attempted[32:40]==bytes(8) and attempted[:32]==before[:32] and attempted[40:]==before[40:]
        elif j==3:assert struct.unpack_from('<q',attempted,96)[0]==struct.unpack_from('<q',before,96)[0]+1
        elif j==4:assert exact_quad(attempted[160:176])==10**9
        elif j==5:assert struct.unpack_from('<d',attempted,128)[0]==.9
        elif j==6:assert attempted[256:264]==bytes(8) and attempted[:256]==before[:256] and attempted[264:]==before[264:]
        else:
            component=(j-7)%3;delta=[Fraction(1),Fraction(1,1<<10),Fraction(1,1<<20)][component] if j<=9 else [Fraction(1,1<<24),Fraction(1,1<<44),Fraction(1,1<<44)][component]
            allowed=set(range(208+16*component,224+16*component))
            if j<=9:allowed.update(range(160+16*component,176+16*component))
            changed={at for at,(a,b) in enumerate(zip(attempted,before)) if a!=b};assert changed and changed<=allowed
            origins=[exact_quad(attempted[160+16*k:176+16*k]) for k in range(3)]
            ext=[exact_quad(attempted[208+16*k:224+16*k]) for k in range(3)]
            expected_origin=[Fraction(0)]*3;expected_ext=[Fraction(0)]*3
            if j<=9:expected_origin[component]=delta;expected_ext[component]=-delta
            else:expected_ext[component]=delta
            assert [a-b for a,b in zip(origins,old_origin)]==expected_origin
            assert [a-b for a,b in zip(ext,old_ext)]==expected_ext
            # These inputs satisfy the numerical balances. Their structural
            # history mismatch must still refuse before any publication.
            r=[physical[k]-quad(attempted[160+16*k:176+16*k])-quad(attempted[208+16*k:224+16*k]) for k in range(3)]
            assert abs(r[0])<=EL and max(map(abs,r[1:]))<=ML
            assert attempted[256:]==before[256:]
        images[stem+'-attempt']=H(attempted);images[stem+'-after']=H(after)

def main(directory,output):
    actual_reader=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    build=json.loads((directory/'BUILD.json').read_bytes());source=build['actual_source']
    assert build['status']=='PRODUCED_NOT_INDEPENDENTLY_QUALIFIED' and build['provider_count']==34
    assert build['full_own_hot_cold_final_bytes_exact']
    assert H((directory/'water65.exe').read_bytes())==build['executable_sha256']
    assert all(e['returncode']==0 for e in build['events'])
    assert [e['kind'] for e in build['events'][-2:]]==['actual_component_process','actual_cold_process']
    for path,pin in build['input_sha256'].items():
        raw=subprocess.check_output(['git','show',source+':'+path.replace('\\','/')],cwd=ROOT)
        canonical=raw.replace(b'\r\n',b'\n')
        assert pin in [H(raw),H(canonical),H(canonical.replace(b'\n',b'\r\n'))]
    canonical=build['canonical_compiled_model_source_sha256']
    for path,pin in canonical.items():assert H(subprocess.check_output(['git','show',source+':'+path],cwd=ROOT))==pin
    identity=H(b'JOINT65_MODEL_V1\0'+json.dumps(canonical,sort_keys=True).encode())
    assert build['joint_context_identities']==[identity,H(('THERMAL65:'+identity).encode()),H(('SOIL65:'+identity).encode())]
    maxima={k:D(0) for k in ['energy','water','gas','local_energy','local_water','origin_energy','caloric_coherence','Darcy_cm_day','constitutive_water_kg_m2']}
    rows=[];images={};counts=dict(accepted=0,water_refusal=0,late_heat_refusal=0,native_refusal=0);fixed_origin=None
    with localcontext() as ctx,mp.workdps(70):
        ctx.prec=70
        for mode,folder,start in [('hot',directory,1),('cold',directory/'cold',4)]:
            lines=iter((folder/'joint65.txt').read_text().splitlines())
            assert next(lines)=='JOINT65_ACTUAL_REFERENCE_LITERAL63_WARM_COMPLETE_EXTERIOR_V1'
            assert [next(lines) for _ in range(3)]==build['joint_context_identities']
            def row(tag,n,quad=False):
                fields=next(lines).split();assert fields[0]==tag and len(fields)==n+1,(tag,fields)
                return [D(v) if quad else EX(v) for v in fields[1:]]
            surface=row('SURFACE',7);material=[];hyd=[]
            for j in range(1,3):
                v=row('MATERIAL',9);assert v[0]==j;material.append(v[1:])
                v=row('HYDRAULIC',8);assert v[0]==j;hyd.append(v[1:])
            conductance,retention,albedo,emissivity,sigma,air_contact,seconds=surface
            assert retention==0 and seconds==86400
            def mvg(c,h):
                tr,phi,ks,alpha,l,n,m=c;h=mp.mpf(str(h));n=mp.mpf(str(n));m=mp.mpf(str(m))
                se=(1+(mp.mpf(str(alpha))*abs(h))**n)**(-m)
                theta=mp.mpf(str(tr))+(mp.mpf(str(phi))-mp.mpf(str(tr)))*se
                return D(str(theta)),D(str(mp.mpf(str(ks))*se**mp.mpf(str(l))*(1-(1-se**(1/m))**m)**2))
            for i in range(start,7):
                fields=next(lines).split();assert fields==['STEP',str(i),str(i-1)]
                time,requested=row('TIME',2);h0=row('H0',2);w0=row('W0',2);t0=row('T0',2)
                rain,rainT,sw,lw=row('FORCING',4);h1=row('H1',2);w1=row('W1',2);t1=row('T1',2)
                reported0=row('STOCK0',3,True);reported1=row('STOCK1',3,True);ext=row('EXTERIOR',3,True)
                residual=row('RESIDUAL',3,True);origin_residual=row('ORIGIN_RESIDUAL',3,True)
                origin=row('ORIGIN',3,True);cumulative=row('CUMULATIVE',3,True)
                faces=row('WATER_FACE',3);actualdt=row('WATER_DT',1)[0];kmean=row('WATER_KMEAN',3);gradient=row('WATER_GRADIENT',1)[0]
                native_local=row('NATIVE_LOCAL_WATER',2,True);local=row('LOCAL_WATER',2,True)
                coherence=row('WATER_COHERENCE',2,True);caloric=row('CALORIC_COHERENCE',1,True)[0]
                skin,liquid,donor=row('SURFACE_ACTUAL',3);atmosphere_parts=row('ATMOSPHERE_PARTS',4,True)
                stem='step-'+str(i);before=(folder/(stem+'-before.bin')).read_bytes();after=(folder/(stem+'-committed.bin')).read_bytes()
                a=state(before);b=state(after)
                assert a['identity']==b['identity']==identity and a['generation']==i-1 and b['generation']==i
                assert list(map(EX,a['head']))==h0 and list(map(EX,b['head']))==h1
                assert list(map(EX,a['theta']))==w0 and list(map(EX,b['theta']))==w1
                assert [EX(v['temperature']) for v in a['thermal']['soil']['cell']]==t0
                assert [EX(v['temperature']) for v in b['thermal']['soil']['cell']]==t1
                assert EX(a['time'])==time and EX(b['time'])-EX(a['time'])==actualdt
                assert abs(actualdt-requested)<D('1e-16')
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
                recomputed=[10*dz[j]*(w1[j]-w0[j])-faces[j]+faces[j+1] for j in range(2)]
                assert max(abs(x-y) for x,y in zip(local,recomputed))<D('1e-25')
                assert max(map(abs,recomputed))<=ML and max(abs(x-y) for x,y in zip(recomputed,native_local))<=ML
                kg=(mvg(hyd[0],h0[0])[1]+mvg(hyd[1],h0[1])[1])/2
                constitutive=max(abs(10*dz[j]*(w1[j]-mvg(hyd[j],h1[j])[0])) for j in range(2))
                assert constitutive<=ML
                grad=(h1[0]-h1[1])/((dz[0]+dz[1])/2)+1
                darcy=abs(kg*grad-faces[1]/(10*actualdt));assert darcy<=D('1e-9')
                assert abs(liquid-faces[0])<=ML and abs(rain-faces[0])<=ML and donor==skin
                q,ledger,reference=packet(folder,stem+'-soil')
                assert q['phase']==[1,3,4] and list(map(EX,q['face'][0]))==faces
                assert all(x==0 for x in q['m0'][1]+q['m1'][1]+q['face'][1]+q['face'][2]+q['heat'])
                assert all(x==0 for x in q['source_in'][0]+q['source_out'][0]+q['source_in'][1]+q['source_out'][1])
                assert all(x==0 for phase in q['transfer'] for other in phase for x in other)
                assert list(map(EX,q['solid']))==[m[1] for m in material] and EX(q['cp'][0])==4180 and EX(q['cp'][2])==1005
                assert list(map(EX,q['t0']))==t0 and list(map(EX,q['t1']))==t1
                local_energy=max(abs(D(x)) for x in reference['energy_residual']);assert local_energy<=EL
                duration=actualdt*seconds
                terms=[(1-albedo)*sw,emissivity*lw,emissivity*sigma*duration*(skin+D('273.15'))**4,air_contact*duration*(10-skin)]
                assert max(abs(x-y) for x,y in zip(terms,atmosphere_parts))<=EL/64
                atmospheric=terms[0]+terms[1]-terms[2]+terms[3]
                gas_ports=sum((EX(q['cp'][2])*(EX(si)*EX(ts)-EX(so)*t) for si,so,ts,t in zip(q['source_in'][2],q['source_out'][2],q['source_t'][2],t1)),D(0))
                gas_mass=sum(map(EX,q['source_in'][2]),D(0))-sum(map(EX,q['source_out'][2]),D(0))
                expected=[atmospheric+rain*4180*rainT+gas_ports,rain,gas_mass]
                assert abs(expected[0]-ext[0])<=EL/64 and max(abs(x-y) for x,y in zip(expected[1:],ext[1:]))<=ML
                # Surface conduction and water export are INTERNAL, not extra exterior sources.
                assert abs(EX(q['conduction'][0])-conductance*duration*(skin-t1[0]))<=EL/64
                rr=[x-y-z for x,y,z in zip(physical1,physical0,expected)]
                assert abs(rr[0])<=EL and max(map(abs,rr[1:]))<=ML
                assert max(abs(x-y) for x,y in zip(rr,residual))<=EL/64
                assert abs(gas_ports)>EL and abs(expected[0]+liquid*4180*skin-ext[0])>EL
                bad=copy.deepcopy(q);bad['conduction'][1]+=1
                counter=oracle(bad);assert max(abs(D(x)) for x in counter['energy_residual'])>EL and abs(D(counter['columns'][2]))<=EL
                for j,expected_status in [(1,6513),(2,6514)]:
                    fields=next(lines).split();assert fields[0]=='ACTUAL_REFUSAL' and int(fields[1])==j and int(fields[2])==expected_status
                    assert int(fields[3])=={1:2,2:1}[j] and int(fields[4])==1
                    if j==2:assert int(fields[6])>=1
                    counts['water_refusal' if j==1 else 'late_heat_refusal']+=1
                if i==3:
                    native_history_controls(folder,before,physical0,counts,images)
                    for j in range(1,13):assert next(lines).split()==['NATIVE_REFUSAL',str(j),'6517'];counts['native_refusal']+=1
                fields=next(lines).split();assert fields[:2]==['ACCEPTED',str(i)] and int(fields[2])>1
                counts['accepted']+=1
                for key,value in [('energy',abs(rr[0])),('water',abs(rr[1])),('gas',abs(rr[2])),('local_energy',local_energy),('local_water',max(map(abs,local))),('origin_energy',abs(origin_residual[0])),('caloric_coherence',abs(caloric)),('Darcy_cm_day',darcy),('constitutive_water_kg_m2',constitutive)]:maxima[key]=max(maxima[key],value)
                rows.append(dict(mode=mode,step=i,true_exterior=[str(v) for v in expected],physical_residual=[str(v) for v in rr],local_energy_max=str(local_energy)))
            assert next(lines,None) is None
        assert (directory/'final.bin').read_bytes()==(directory/'cold/final.bin').read_bytes()
        for i in range(4,7):
            for suffix in ['before','direct','retry','committed','after-stale']:
                name=f'step-{i}-{suffix}.bin';assert (directory/name).read_bytes()==(directory/'cold'/name).read_bytes()
    assert actual_reader==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    result=dict(status='BOUNDED_LOCAL_JOINT_WARM_ENERGY_FIXED_NATIVE_HISTORY_INDEPENDENTLY_READ',actual_producer=source,
        actual_reader=actual_reader,reader_source_frozen_during_read=True,counts=counts,maxima={k:str(v) for k,v in maxima.items()},
        rows=rows,selected_beforeimage_sha256=images,actual_full_parent_native_bytes=816,full_own_hot_cold_exact=True,
        actual_late_heat_and_water_refusal_full_beforeimages_exact=True,shared_internal_water_double_count_refused=True,
        equal_opposite_local_energy_error_with_unchanged_column_refused=True,gas_exterior_omission_exceeds_fixed_energy_budget=True,
        bounded_local_joint_warm_qualified=True,context_fixed_origins_and_shared_exterior_exact=True,all_twelve_native_attempted_and_after_frames_read=True,native_joint_four_qualified=False,whole_SWAP_energy_qualified=False,
        universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,
        reader_model_executions=0,reader_compiler_executions=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['rows','selected_beforeimage_sha256']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.directory,a.output)
