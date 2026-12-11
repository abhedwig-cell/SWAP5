"""Independent high precision read of actual discrete water transport, no model."""
import argparse,hashlib,json,math,subprocess
from decimal import Decimal as D,localcontext
from pathlib import Path
import mpmath as mp
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
EX=lambda v:D.from_float(float(v))
LIMIT=D('1e-12')

def read(directory):
    build=json.loads((directory/'BUILD.json').read_bytes())
    assert build['status']=='PRODUCED_NOT_INDEPENDENTLY_QUALIFIED'
    source=build['actual_source'];pins={}
    for path,pin in build['input_sha256'].items():
        canonical=subprocess.check_output(['git','show',source+':'+path.replace('\\','/')],cwd=ROOT)
        assert pin in {H(canonical),H(canonical.replace(b'\r\n',b'\n')),H(canonical.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))},path
        pins[path]=dict(actual_compile_input_sha256=pin,actual_Git_source_sha256=H(canonical))
    assert H((directory/'water65.exe').read_bytes())==build['executable_sha256']
    assert all(e['returncode']==0 for e in build['events'])
    assert sum(e['kind']=='actual_component_process' for e in build['events'])==1
    lines=iter((directory/'actual-water65.txt').read_text().splitlines())
    assert next(lines)=='SCIENCE65_ACTUAL_TYPED_REFERENCE_TWO_CELL_SYNTHETIC_V1'
    def row(tag,n):
        fields=next(lines).split();assert fields[0]==tag and len(fields)==n+1,(tag,fields)
        return [EX(v) for v in fields[1:]]
    coeff=[row('COEFF1',24),row('COEFF2',24)]
    maxima=dict(local_mass=D(0),column_mass=D(0),native_difference=D(0),discrete_Darcy_cm_day=D(0),endpoint_K_timelevel_difference_cm_day=D(0))
    controls=0;native_refusals=0;max_cancelled_column=D(0);images={}
    with localcontext() as ctx,mp.workdps(70):
        ctx.prec=70
        def conductivity(c,h):
            # Independent unsaturated MvG formula. No production provider call.
            assert h<D('-.01') and c[0]>=0 and c[1]>c[0]
            n=mp.mpf(str(c[5]));m=mp.mpf(str(c[6]));alpha=mp.mpf(str(c[3]))
            se=(1+(alpha*abs(mp.mpf(str(h))))**n)**(-m)
            return D(str(mp.mpf(str(c[2]))*se**mp.mpf(str(c[4]))*(1-(1-se**(1/m))**m)**2))
        for i in range(1,7):
            fields=next(lines).split();assert fields[:3]==['STEP',str(i),'0'] and fields[3]=='1'
            assert int(fields[4])>0
            dt=row('DT',1)[0];dz=row('DZ',2);h0=row('H0',2);h1=row('H1',2)
            w0=row('W0',2);w1=row('W1',2);boundary=row('BOUNDARY',2)
            k=row('KMEAN',3);gradient=row('GRADIENT',1)[0];face=row('FACE',3)
            native=row('NATIVE_RATE',2)
            local_fields=next(lines).split();assert local_fields[0]=='LOCAL_MASS' and len(local_fields)==3
            reported=[D(v) for v in local_fields[1:]]
            expected_gradient=(h1[0]-h1[1])/((dz[0]+dz[1])/2)+1
            assert abs(gradient-expected_gradient)<D('1e-14')
            physical_k=(conductivity(coeff[0],h0[0])+conductivity(coeff[1],h0[1]))/2
            darcy_error=abs(k[1]*gradient-physical_k*expected_gradient)
            assert darcy_error<=D('1e-9')
            endpoint_k=(conductivity(coeff[0],h1[0])+conductivity(coeff[1],h1[1]))/2
            maxima['endpoint_K_timelevel_difference_cm_day']=max(maxima['endpoint_K_timelevel_difference_cm_day'],abs(endpoint_k-physical_k))
            expected=[-10*dt*boundary[0],10*dt*k[1]*gradient,-10*dt*boundary[1]]
            assert max(abs(a-b) for a,b in zip(face,expected))<D('1e-17')
            local=[10*dz[j]*(w1[j]-w0[j])-face[j]+face[j+1] for j in range(2)]
            delta=[a-10*dt*b for a,b in zip(local,native)]
            assert max(map(abs,local))<=LIMIT and abs(sum(local))<=LIMIT and max(map(abs,delta))<=LIMIT
            assert max(abs(a-b) for a,b in zip(local,reported))<D('1e-32')
            maxima['local_mass']=max(maxima['local_mass'],*map(abs,local))
            maxima['column_mass']=max(maxima['column_mass'],abs(sum(local)))
            maxima['native_difference']=max(maxima['native_difference'],*map(abs,delta))
            maxima['discrete_Darcy_cm_day']=max(maxima['discrete_Darcy_cm_day'],darcy_error)
            for j,status in enumerate([6501,6502,6503,6503,6503,6503],1):
                assert next(lines).split()==['REFUSAL',str(j),str(status)]
                bad_status=int(row('BAD_RESULT_STATUS',1)[0]);bad_h=row('BAD_H',2)
                bad_theta=row('BAD_THETA',2);bad_k=row('BAD_KMEAN',3);bad_native=row('BAD_NATIVE_RATE',2)
                if j==1:assert bad_status==3 # SW_SOLVE_FAILED; CONVERGED is1, packet OK is0
                elif j==2:assert bad_h!=h1
                else:
                    bf=[face[0],10*dt*bad_k[1]*gradient,face[2]]
                    bm=[10*dz[t]*(bad_theta[t]-w0[t])-bf[t]+bf[t+1] for t in range(2)]
                    bd=[a-10*dt*b for a,b in zip(bm,bad_native)]
                    assert max(map(abs,bm))>LIMIT or abs(sum(bm))>LIMIT or max(map(abs,bd))>LIMIT
                    if j==6:
                        assert max(map(abs,bm))>D('.0009') and abs(sum(bm))<LIMIT
                        max_cancelled_column=max(max_cancelled_column,abs(sum(bm)))
                controls+=1
            fields=next(lines).split();assert fields[:3]==['NEWTON_REFUSAL','2','1'] and int(fields[3])==1
            native_refusals+=1
            before=(directory/f'step-{i}-before-observer.bin').read_bytes()
            for suffix in ['after-observer','after-controls']:
                name=f'step-{i}-{suffix}.bin';body=(directory/name).read_bytes();assert body==before
                images[name]=H(body)
            images[f'step-{i}-before-observer.bin']=H(before)
        assert next(lines,None) is None
    return dict(status='BOUNDED_ACTUAL_REFERENCE_WATER_PACKET_INDEPENDENTLY_READ',actual_producer=source,
        input_source_pins=pins,actual_receipts=6,specific_packet_refusals=controls,actual_one_Newton_refusals=native_refusals,
        source_asserted_same_worker_direct_retries=6,source_asserted_immediate_packet_retries=controls,
        selected_beforeimages_equal=True,beforeimage_sha256=images,maxima={k:str(v) for k,v in maxima.items()},
        opposite_local_errors_cancelled_column_max=str(max_cancelled_column),mass_limit_kg_m2=str(LIMIT),
        discrete_lagged_K_Darcy_not_fully_implicit_endpoint_K=True,component_processes=1,compiler_calls=len(build['events'])-1,
        observer_qualification_only=True,full_energy_coupling_qualified=False,whole_SWAP_energy_qualified=False,
        universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();report=read(a.directory)
    report['actual_reader']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['input_source_pins','beforeimage_sha256']}))
