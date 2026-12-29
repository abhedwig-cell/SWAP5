"""Independent exact-rational local, exterior and native-state read of72.

No solver or producer caloric routine is imported. Binary64 measurements are
decoded exactly; every local cell is tested before column sums are formed.
"""
import argparse,json,math,struct
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science74.build74 import scope
from tests.nomacro_science73.read_material import reference
EL=F(1,10**5);ML=F(1,10**12);N=34
def decode(words):
    values=[struct.unpack('>d',bytes.fromhex(w))[0] for w in words]
    assert all(map(math.isfinite,values))
    return list(map(F,values))
def native(body):
    assert len(body)==8*(4+8+6*N+80+11*N)
    envelope=struct.unpack('<4Q',body[:32]);assert envelope==(0x53354A5745303733,1,8+6*N,80+11*N)
    body=body[8*(4+8+6*N):]
    assert len(body)==8*(80+11*N)
    words=struct.unpack('<'+str(len(body)//8)+'Q',body)
    assert words[:3]==(0x53354A5745303731,1,N)
    val=lambda i:F(struct.unpack('<d',struct.pack('<Q',words[i]))[0])
    return words,val
def quad(words,offset):
    """Decode native little-endian IEEE binary128 into an exact rational."""
    bits=words[offset]|(words[offset+1]<<64);sign=-1 if bits>>127 else 1
    exponent=(bits>>112)&32767;fraction=bits&((1<<112)-1)
    assert exponent!=32767
    significand=fraction if exponent==0 else (1<<112)|fraction
    power=(1-16383-112) if exponent==0 else exponent-16383-112
    return sign*F(significand)*(F(2)**power)

def main(directory,output):
    actor=scope();b=json.loads((directory/'BUILD.json').read_bytes())
    assert b['status']=='MULTISTEP74_EXECUTED_INDEPENDENT_READ_PENDING'
    assert H((directory/'multistep74.exe').read_bytes())==b['executable_sha256']
    assert b['actual_compiles']==b['actual_links']==1 and b['actual_model_processes']==4
    assert len(b['production_sources'])==len(b['reused_objects'])==43
    models={**b['production_sources'],'tests/nomacro_science74/multistep_material_driver74.f90':b['driver_sha256']}
    assert {p:H(v) for p,v in blobs(actor,models).items()}==models
    assert {p:H(v) for p,v in blobs(b['actual_source'],models).items()}==models
    if 'original73_artifact' in b['provider']:
        from tests.nomacro_science74.native_cache74 import OriginalNative73Cache
        provider=OriginalNative73Cache(b['optimization'],b['provider']['original73_artifact']);assert provider.pin==b['provider']
    else:provider=RetainedArchive(b['provider'])
    for row in b['reused_objects'].values():assert H(provider.read(row['member']))==row['sha256']
    for event in b['events']:
        assert event['returncode']==0
        for channel in ['stdout','stderr']:
            raw=(directory/(event['kind']+'.'+channel)).read_bytes();assert H(raw)==event[channel+'_sha256']
            if channel=='stderr':assert not raw
    cumulative_by_mode={'hot':[F(0)]*3,'cold':[F(0)]*3}
    rows=[];maxima={};control_results=[]
    def limit(name,value,tolerance):
        assert abs(value)<=tolerance,(name,float(value),float(tolerance))
        maxima[name]=max(maxima.get(name,F(0)),abs(value))
    for step in range(1,4):
        variant='step'+str(step)
        inp=(directory/'original.bits').read_bytes();assert H(inp)==b['input_sha256']
        lines=inp.decode().splitlines();assert lines[:2]==['ORIGINAL_PROFILE72_STEP513_V1','34']
        blocks=[decode(line.split()) for line in lines[2:]];prop=blocks[0];nodes=blocks[1:35]
        material_raw=(directory/'material.bits').read_bytes();assert H(material_raw)==b['material_sha256']
        material_rows=[[float(v) for v in decode(line.split())] for line in material_raw.decode().splitlines()[1:]]
        for mode in ['hot','cold']:
            base=directory/('hot' if mode=='hot' else 'cold_step'+str(step))
            before=(base/(variant+'-before.bin')).read_bytes();accepted=(base/(variant+'-accepted.bin')).read_bytes()
            bw,bv=native(before);aw,av=native(accepted)
            text=(directory/('hot_three_steps.stdout' if mode=='hot' else 'cold_step'+str(step)+'.stdout')).read_text().splitlines()
            begin=next(j for j,v in enumerate(text) if v.split()==['STEP_BEGIN74',str(step)]);end=next(j for j,v in enumerate(text) if v.split()==['STEP_END74',str(step)])
            text=text[begin+1:end]
            records={}
            for line in text:
                words=line.split();assert words
                if words[0]=='NEGATIVE_RESULT':continue
                assert words[0] not in records,words[0]
                records[words[0]]=words[1:]
            assert records['MULTISTEP74_ACTUAL_REFERENCE_MATERIAL_V1']==[]
            def row(name,count):
                words=records[name];assert len(words)==count
                return decode(words)
            p=row('PROPERTIES',21)
            assert p[1]==prop[1] and p[3:]==prop[3:] and p[0]==bv(13) and p[2]==F((float(p[0])+float(p[1]))-float(p[0]))
            h0=row('HEAD0',N);h1=row('HEAD1',N);th0=row('THETA0',N);th1=row('THETA1',N)
            t0=row('TEMPERATURE0',N);t1=row('TEMPERATURE1',N);dz=row('DZ',N);bg=row('BACKGROUND',N)
            assert all(0<t<=20 for t in t0+t1)
            assert [dz,bg]==[[node[j] for node in nodes] for j in [3,4]]
            assert h0==[bv(14+j) for j in range(N)] and th0==[bv(14+N+j) for j in range(N)] and t0==[bv(80+2*N+9*j) for j in range(N)]
            if step==1:assert [h0,th0,t0]==[[node[j] for node in nodes] for j in range(3)]
            coeff=[row('HYDRAULIC_'+str(j+1),7) for j in range(N)]
            assert coeff==[node[5:12] for node in nodes]
            dist=row('DISTANCE',N);face=row('FACE',N+1);km=row('KMEAN',N+1);grad=row('GRADIENT',N-1)
            source=row('SOURCE',N);sink=row('SINK',N);root=row('ROOT',N)
            st=row('SOURCE_T',N);gt=row('GAS_T',N);gin=row('GAS_SOURCE',N);gout=row('GAS_SINK',N)
            assert st==blocks[38] and gt==blocks[39] and not any(root)
            skin,contact=row('SKIN_CONTACT',2);surface=row('SURFACE_RAW',12)
            pond0,pond1,qtop,dt,rain,infil,bare,pondv,runoff,liquid,ice,poolt=surface
            assert dt==p[2] and all(x==0 for x in [pond0,pond1,rain,infil,pondv,runoff,liquid,ice,poolt]) and bare>0
            assert face[0]<0 and face[-1]==0
            limit('bare_top_water',face[0]+bare,ML)
            bottom_h,bottom_t,bottom_known=row('BOTTOM_PORT',3)
            conductance=row('MATERIAL_INTERIOR_RATE',N-1)
            midpoint=row('MATERIAL_THETA_MID',N);material_cp=row('MATERIAL_CP',N);material_k=row('MATERIAL_K',N)
            assert row('MATERIAL_BOTTOM_H',1)==[bottom_h] and bottom_h>0
            capacity_bound=F(0)
            for j in range(N):
                assert midpoint[j]==F(0.5*(float(th0[j])+float(th1[j])))
                material_phi=F(material_rows[j][2]);assert material_phi==coeff[j][1]
                solid,expected_k=reference(float(material_phi),material_rows[j][3:7],float(midpoint[j]))
                assert abs(float(material_k[j])-expected_k)<=16*math.ulp(expected_k)
                caloric=F(solid)+midpoint[j]*F(4.18)+(material_phi-midpoint[j])*F(.001212)
                capacity_bound+=abs(material_cp[j]-caloric)*10000*dz[j]*40
                if j<N-1:
                    expected=F(0.5*(float(material_k[j])+float(material_k[j+1])))*10000/(dist[j+1]*86400)
                    assert conductance[j]==F(float(expected))
            assert capacity_bound<=EL/64
            expected_bottom=material_k[-1]*p[2]*10000/(dz[-1]/2)
            assert bottom_h==F(float(expected_bottom))
            if bottom_h>0:assert bottom_t==p[20] and bottom_known==1
            else:assert bottom_t==bottom_known==0
            con=row('CONDUCTION',N+1);m0=row('SOIL_M0',3*N);m1=row('SOIL_M1',3*N)
            cpw,rhog,cpg=p[3:6];hl=lambda t:cpw*t;hv=lambda t:2501000+1819*t
            atmosphere=(1-p[8])*p[6]+p[9]*p[7]-p[9]*p[10]*(dt*86400)*(skin+F(float(273.15)))**4+p[11]*(dt*86400)*(p[12]-skin)
            adv=[]
            for j,q in enumerate(face):
                donor=(skin if j==0 else t1[j-1]) if q>=0 else (p[15] if j==N else t1[j])
                adv.append(q*hl(donor))
            local_u=[];local_w=[];local_g=[];source_energy=[];gas_energy=[];joint=[[],[]]
            for j in range(N):
                l0,i0,g0=m0[3*j:3*j+3];l1,i1,g1=m1[3*j:3*j+3];assert i0==i1==0
                du=(bg[j]+cpw*l1+cpg*g1)*t1[j]-(bg[j]+cpw*l0+cpg*g0)*t0[j]
                se=source[j]*hl(st[j])-sink[j]*hl(t1[j]);ge=gin[j]*cpg*gt[j]-gout[j]*cpg*t1[j]
                local_u.append(du-adv[j]+adv[j+1]-con[j]+con[j+1]-se-ge)
                local_w.append(l1-l0-face[j]+face[j+1]-source[j]+sink[j]);local_g.append(g1-g0-gin[j]+gout[j])
                source_energy.append(se);gas_energy.append(ge)
                for v,theta,t in [(0,th0[j],t0[j]),(1,th1[j],t1[j])]:
                    water=10*dz[j]*theta;gas=rhog*(dz[j]/100)*(coeff[j][1]-theta)
                    joint[v].append([(bg[j]+cpw*water+cpg*gas)*t,water,gas])
                limit('native_water_endpoint',l1-10*dz[j]*th1[j],ML)
                limit('source_input',source[j]-10*dt*blocks[36][j],ML)
                limit('sink_input',sink[j]-10*dt*blocks[37][j],ML)
                if j:
                    expected=(h1[j-1]-h1[j])/dist[j]+1
                    limit('Darcy_gradient',grad[j-1]-expected,F(1,10**12))
                    limit('Darcy_face',face[j]-10*dt*km[j]*expected,ML)
                    limit('interior_conduction',con[j]-conductance[j-1]*(dt*86400)*(t1[j-1]-t1[j]),EL/1024)
            for name,values,tol in [('local_energy',local_u,EL),('local_water',local_w,ML),('local_gas',local_g,ML)]:
                for value in values:limit(name,value,tol)
            bottom_into=p[14]+bottom_h*(p[20]-t1[-1])
            limit('bottom_Robin',con[-1]+bottom_into,EL/1024)
            limit('surface_contact',contact-p[13]*(dt*86400)*(skin-t1[0]),EL/1024)
            limit('top_conduction',con[0]-contact,EL/1024)
            limit('bare_skin_energy',atmosphere-contact-bare*hv(skin)-adv[0],EL/1024)
            ext=atmosphere-bare*hv(skin)+bottom_into-adv[-1]+sum(source_energy)+sum(gas_energy)
            wm=-bare-face[-1]+sum(source)-sum(sink);gm=sum(gin)-sum(gout)
            jstocks=[[sum(cell[a] for cell in joint[v]) for a in range(3)] for v in range(2)]
            residual=[jstocks[1][a]-jstocks[0][a]-[ext,wm,gm][a] for a in range(3)]
            # Independent per-cell cumulative stocks use the original constructor,
            # not a sum of reported residuals or a reset origin after restart.
            cumulative_cells=[]
            for j in range(N):
                original_theta=nodes[j][1];original_t=nodes[j][2]
                original_water=10*dz[j]*original_theta
                original_gas=rhog*(dz[j]/100)*(coeff[j][1]-original_theta)
                original_stock=[(bg[j]+cpw*original_water+cpg*original_gas)*original_t,original_water,original_gas]
                for a,tolerance in enumerate([EL,ML,ML]):
                    offset=151+9*j+2*a
                    cell_before=quad(bw,offset);cell_after=quad(aw,offset)
                    interval_external=[adv[j]-adv[j+1]+con[j]-con[j+1]+source_energy[j]+gas_energy[j],
                                       face[j]-face[j+1]+source[j]-sink[j],gin[j]-gout[j]][a]
                    limit('cell_cumulative_increment_'+str(a),cell_after-cell_before-interval_external,tolerance/64 if a==0 else tolerance)
                    cumulative_cell=joint[1][j][a]-original_stock[a]-cell_after
                    limit('cell_cumulative_stock_'+str(a),cumulative_cell,tolerance)
                    if a==0:cumulative_cells.append(cumulative_cell)
            opposite=cumulative_cells.copy();opposite[15]+=F(1,1000);opposite[17]-=F(1,1000)
            assert sum(opposite)==sum(cumulative_cells) and max(map(abs,opposite))>EL
            ledger=list(map(lambda x:F(Decimal(x)),records['LEDGER']));assert len(ledger)==15
            for a,tol in enumerate([EL,ML,ML]):
                limit('whole_'+['energy','water','gas'][a],residual[a],tol)
                limit('model_exterior_'+str(a),[ext,wm,gm][a]-ledger[6+a],tol/64 if a==0 else tol)
                limit('model_residual_'+str(a),residual[a]-ledger[9+a],tol/64 if a==0 else tol)
                origin_before=quad(bw,16+2*N+2*a);origin_after=quad(aw,16+2*N+2*a)
                exterior_before=quad(bw,22+2*N+2*a);exterior_after=quad(aw,22+2*N+2*a)
                assert origin_before==origin_after
                cumulative_by_mode[mode][a]+=[ext,wm,gm][a]
                limit('cumulative_exterior_'+str(a),exterior_after-cumulative_by_mode[mode][a],tol/64 if a==0 else tol)
                limit('native_exterior_increment_'+str(a),exterior_after-exterior_before-[ext,wm,gm][a],tol/64 if a==0 else tol)
                cumulative=jstocks[1][a]-origin_before-cumulative_by_mode[mode][a]
                limit('cumulative_energy_water_gas_'+str(a),cumulative,tol)
                limit('origin_residual_'+str(a),cumulative-ledger[12+a],tol/64 if a==0 else tol)
                start_values=list(map(lambda x:F(Decimal(x)),records['START_ORIGIN_EXTERIOR74']))
                end_values=list(map(lambda x:F(Decimal(x)),records['END_ORIGIN_EXTERIOR74']))
                limit('measured_origin_before_'+str(a),origin_before-start_values[a],tol/64 if a==0 else tol)
                limit('measured_origin_after_'+str(a),origin_after-end_values[a],tol/64 if a==0 else tol)
                limit('measured_exterior_before_'+str(a),exterior_before-start_values[3+a],tol/64 if a==0 else tol)
                limit('measured_exterior_after_'+str(a),exterior_after-end_values[3+a],tol/64 if a==0 else tol)
                for v in [0,1]:limit('stock_'+str(a),jstocks[v][a]-ledger[3*v+a],tol/64 if a==0 else tol)
            # These mutations must fail without cancellation in a column sum.
            counter=local_u.copy();counter[0]+=F(1,1000);counter[1]-=F(1,1000)
            assert sum(counter)==sum(local_u) and max(map(abs,counter))>EL
            assert abs(residual[0]+bare*hv(skin))>EL
            assert abs(residual[0]-contact-adv[0])>EL
            if bottom_h:assert abs(residual[0]+bottom_into)>EL and abs(residual[0]+2*bottom_into)>EL
            # Full native images were read before decoding measured records.
            prefix_bytes=8*(4+8+6*N)
            assert before[:prefix_bytes]==accepted[:prefix_bytes]
            assert before[32:96].decode('ascii')==b['material_identity']
            cfg=struct.unpack('<'+str(6*N)+'d',before[96:prefix_bytes])
            assert list(map(F,cfg[:N]))==dz and list(map(F,cfg[N:2*N]))==dist
            assert list(map(F,cfg[2*N:3*N]))==[c[1] for c in coeff]
            bw,bv=native(before);aw,av=native(accepted);assert bw[12]==step-1 and aw[12]==step and bv(13)==p[0] and av(13)==p[0]+p[2]
            for j in range(N):
                assert bv(14+j)==h0[j] and av(14+j)==h1[j]
                assert bv(14+N+j)==th0[j] and av(14+N+j)==th1[j]
                assert bv(80+2*N+9*j)==t0[j] and av(80+2*N+9*j)==t1[j]
            if step==2 and mode=='hot':
                assert records['NEGATIVE_RESULTS']==['1','6611','0','0','0','2','6611','0','0','0','3','6614','1','1','0']
                for k in range(1,4):assert (base/(variant+f'-negative-{k}-after.bin')).read_bytes()==before
                assert records['FOREIGN_MATERIAL_NATIVE_8_REFUSALS_FULL_BEFOREIMAGE']==[]
                for k in range(1,9):assert (base/(variant+f'-foreign-material-{k}-after.bin')).read_bytes()==before
                assert (base/(variant+'-late-refusal-after.bin')).read_bytes()==before
                late=list(map(int,records['LATE_OUTER_REFUSAL']));assert late[:4]==[6614,1,6307,0] and 1<=late[4]<=256
            else:assert 'LATE_OUTER_REFUSAL' not in records and 'NEGATIVE_RESULTS' not in records
            assert records['COMPLETE_PRISTINE_COLD_OR_POST_REFUSAL_DIRECT_RETRY_STALE_AND_NATIVE_FRAME']==[mode]
            rows.append(dict(variant=variant,mode=mode,actual_midpoint_sha256=H(' '.join(records['MATERIAL_THETA_MID']).encode()),actual_transport_sha256=H(' '.join(records['MATERIAL_K']).encode()),actual_temperature_sha256=H(' '.join(records['TEMPERATURE1']).encode()),energy_exact=str(residual[0]),bottom_into_J_m2=float(bottom_into),bottom_temperature_C=float(t1[-1]),actual_material_bottom_H_J_m2_K=float(bottom_h),material_capacity_rounding_bound_J_m2=float(capacity_bound),soil_calls=int(records['COST'][4]),outer_iterations=int(records['COST'][5]),actual_native_frame_sha256=H(accepted)))
        hot=directory/'hot';cold=directory/('cold_step'+str(step))
        assert (hot/(variant+'-before.bin')).read_bytes()==(cold/(variant+'-before.bin')).read_bytes()
        assert (hot/(variant+'-accepted.bin')).read_bytes()==(cold/(variant+'-accepted.bin')).read_bytes()==(cold/(variant+'-terminal-cold.bin')).read_bytes()
        control_results.append(dict(variant=variant,full_post_refusal_retry_pristine_cold_equal=True,immutable_material_actual_midpoint_bound=True))
    for mode in ['hot','cold']:
        selected=[r for r in rows if r['mode']==mode]
        assert len(selected)==3 and len({r['actual_midpoint_sha256'] for r in selected})==3 and len({r['actual_transport_sha256'] for r in selected})==3 and len({r['actual_temperature_sha256'] for r in selected})==3
    assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    result=dict(status='MULTISTEP74_INDEPENDENT_LOCAL_CUMULATIVE_EXTERIOR_NATIVE_READ_PASS',actual_reader=actor,actual_producer=b['actual_source'],optimization=b['optimization'],steps=3,positive_intervals=len(rows),local_cell_balances=N*len(rows),maxima={k:float(v) for k,v in maxima.items()},rows=rows,controls=control_results,local_residues_qualified_for_selected_intervals=True,full_energy_qualified_for_selected_intervals=True,own_joint_rollback_qualified_at_nonzero_generation=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,universal_private_rollback_qualified=False,reader_compiler_executions=0,reader_model_executions=0,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['rows','controls']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory,a.output)
