"""Independent signed SAT cell/source/inventory equations and mixed-mesh endpoint history."""
import json,zlib
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import endpoint
ROOT=PREVIOUS.parent;RAW=ROOT/'saturated-remainder'
B=lambda x:D.from_float(float(x))
def audit(opt):
    r=json.loads((RAW/(opt+'-result.json')).read_text());assert len(r['runs'])==2 and all(x['returncode']==0 for x in r['runs'])
    records=[];F=B(.95);C=B(.05);E=8*B(1.5)/B(10)**2
    for run in r['runs']:
        for line in run['stderr'].splitlines():
            t=line.split()
            if not t or t[0]!='MATERIAL_INTERVAL_DIAGNOSTIC':continue
            assert len(t)==22 and t[1]=='0'
            v=list(map(B,t[3:]));t0,t1=v[:2];dt=t1-t0;h0=v[2:4];theta0=v[4:6];h=v[6:8];theta=v[8:10]
            w0=v[10:12];water=v[12:14];native=v[14:16]
            assert all(x>0 for x in h0+h) and theta==theta0==[B(.405),B(.405)] and water[1]==C
            wet=water[0]/C;z=[wet,D(1)];hp=[wet,1+wet]
            a=[E*(hp[i]*z[i]-z[i]**2/2) for i in range(2)]
            s=[E*z[i]+16*B(1.5)*(1-z[i])/B(10)**2 for i in range(2)]
            source=[a[i]-s[i]*h[i] for i in range(2)]
            det=(F+s[0])*(F+s[1])-F**2;assert det>0
            expected=[((a[0]-F)*(F+s[1])+F*(a[1]+F))/det,((F+s[0])*(a[1]+F)+F*(a[0]-F))/det]
            face=F*(h[0]-h[1]+1);cells=[dt*(face-source[0]),dt*(-face-source[1])]
            pool=sum(water[i]-w0[i] for i in range(2))-dt*(1-sum(source))
            inventory=sum(water[i]-w0[i] for i in range(2))-dt
            source_error=[dt*abs(native[i]-source[i]) for i in range(2)]
            assert max(map(abs,[*cells,pool,*source_error]))<D('2e-15') and abs(inventory)<D('2e-14')
            assert max(abs(h[i]-expected[i]) for i in range(2))<D('2e-12')
            records.append(dict(begin=str(t0),end=str(t1),independent_rates=list(map(str,source)),
                independent_heads=list(map(str,expected)),native_heads=list(map(str,h)),
                cell_residual_cm=list(map(str,cells)),pool_residual_cm=str(pool),inventory_cm=str(inventory),
                source_amount_error_cm=list(map(str,source_error)),determinant=str(det)))
    assert len(records)==15
    files={};folder=Path(r['folder'])
    for p in folder.rglob('*.bin'):
        data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little');files[p.relative_to(folder).as_posix()]=sha(p)
    assert files['write/final.bin']==files['read/final.bin']
    current=endpoint(r);previous=json.loads((ROOT/'time-refine'/(opt+'-result.json')).read_text());old=endpoint(previous)
    assert current['time']==old['time']
    differences=dict(closed_day=str(D(current['closed_day'])-D(old['closed_day'])),
        closed_reference=str(D(current['closed_reference'])-D(old['closed_reference'])),
        pressure=[str(D(v)-D(u)) for u,v in zip(old['pressure'],current['pressure'])],
        water=[str(D(v)-D(u)) for u,v in zip(old['water'],current['water'])])
    assert D(differences['closed_day'])!=0
    audit=dict(status='OWN_SAT_REMAINDER_FIXED_ENDPOINT_SIGNED_SOURCE_CELL_POOL_INVENTORY_AND_NATIVE_RESTART_PASS_TIME_CONVERGENCE_OPEN',
        records=records,files=files,endpoint=current,previous_four_step_endpoint=old,differences=differences,
        time_scope='Mixed accepted mesh: first nominal2^-18 proposal, a genuine rejected2^-18 proposal, two accepted2^-19 retries and three nominal2^-17 SAT proposals. All FMR accepted fine half states are retained. This is not a uniform eight-step refinement or an event/history time-convergence certificate. Nearly identical final physical state coexists with a different epoch closure time/reference; existing temporal metric excludes those fields.',
        scientific_scope='Each ordinary fully saturated native proposal checked independently with the signed geometric wet+dry Darcy law, the analytic SPD2x2 pressure equations, separate matrix cells and pool and total inventory. Same original fixed two-cell family only. No original field period/canonical admission or general process/grid claim.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-audit.json')).write_text(json.dumps(audit,indent=2)+'\n');print(opt,files['write/final.bin'],json.dumps(differences))
    return audit
if __name__=='__main__':
    with localcontext() as c:
        c.prec=80;a=audit('O0');b=audit('O2');assert a==b
