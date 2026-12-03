"""Independent inventory/SAT equations, exact native owners and typed sign/receipt guards."""
import json,zlib,math
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory,endpoint
RAW=PREVIOUS.parent/'past-darcy-coupled19'
B=lambda x:D.from_float(float(x))
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        base=load(RAW/(opt+'-result.json'));diag=load(RAW/(opt+'-diagnostic.json'))
        upper=load(RAW/(opt+'-upper-sign.json'));r=load(RAW/(opt+'-adjacent-receipt-diagnostic.json'))
        assert diag['diagnostics_only'] and diag['public_modules_exact'] and diag['native']['stdout']==base['runs'][0]['stdout']
        assert all(x['returncode']!=0 and '20001' in x['stdout'] for x in base['runs'])
        assert upper['native']['returncode']!=0 and 'grown-past-zero-crossing' in upper['native']['stdout']
        runs=[r['native'],r['reader']];assert all(x['returncode']==0 and x['seconds']<20 for x in runs)
        rows=inventory(runs);sat=[];events=[x for x in rows if x['event']];assert len(events)==4
        F=B(.95);C=B(.05);E=8*B(1.5)/B(10)**2
        for run in runs:
            for line in run['stderr'].splitlines():
                t=line.split()
                if not t or t[0]!='MATERIAL_INTERVAL_DIAGNOSTIC':continue
                if t[1]!='0':continue
                v=list(map(B,t[3:]));h0=v[2:4];h=v[6:8]
                if min(h0+h)<0:continue
                dt=v[1]-v[0];water=v[12:14];w0=v[10:12];theta0=v[4:6];theta=v[8:10]
                assert theta==theta0==[B(.405)]*2 and water[1]==C
                wet=water[0]/C;z=[wet,D(1)];hp=[wet,1+wet]
                a=[E*(hp[i]*z[i]-z[i]**2/2) for i in range(2)]
                s=[E*z[i]+16*B(1.5)*(1-z[i])/B(10)**2 for i in range(2)]
                rates=[a[i]-s[i]*h[i] for i in range(2)];face=F*(h[0]-h[1]+1)
                det=(F+s[0])*(F+s[1])-F**2;assert det>0
                expect=[((a[0]-F)*(F+s[1])+F*(a[1]+F))/det,((F+s[0])*(a[1]+F)+F*(a[0]-F))/det]
                errs=[dt*(face-rates[0]),dt*(-face-rates[1]),sum(water[i]-w0[i] for i in range(2))-dt*(1-sum(rates)),*[dt*(v[14+i]-rates[i]) for i in range(2)]]
                assert max(map(abs,errs))<D('2e-15') and max(abs(h[i]-expect[i]) for i in range(2))<D('2e-12')
                sat.append(dict(begin=str(v[0]),end=str(v[1]),errors_cm=list(map(str,errs)),determinant=str(det)))
        assert len(sat)==72,len(sat)
        files={};folder=Path(r['folder'])
        for p in folder.rglob('*.bin'):
            data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little');files[p.relative_to(folder).as_posix()]=sha(p)
        assert files['final.bin']==files['read/final.bin']
        for i in range(2,17):assert files[f'step{i:03d}.bin']==files[f'read/step{i:03d}.bin']
        for i in range(1,4):assert files[f'step{i:03d}.bin']==sha(Path(base['folder'])/'write'/f'step{i:03d}.bin')
        assert files['step003.bin']=='1b4fea83d3e82e9688078df4b36dd356e4faaa501b9e617f1e431cc2d1821fba'
        work=[int(t.split()[1]) for t in r['native']['stdout'].splitlines() if t.lstrip().startswith('FMR_SOURCE')]
        assert len(work)==16 and max(work)==19250
        roots=[l.split()[1:] for l in r['native']['stderr'].splitlines() if l.lstrip().startswith('UPPER_ROOT')]
        assert len(roots)==2
        for t in roots:
            assert float(t[4])>0 and float(t[5])<0 and float(t[3])-float(t[2])<=math.ulp(float(t[2])) and abs(float(t[5]))<2e-15
        reuse=[l.split()[1:] for l in r['native']['stderr'].splitlines() if l.lstrip().startswith('FINAL_ADJACENT_RECEIPT')]
        assert len(reuse)==1 and reuse[0][2]=='18585'
        upper_bounds=[l.split()[1:] for l in upper['native']['stderr'].splitlines() if l.lstrip().startswith('UPPER_SIGN_CERTIFICATE')]
        baseline_points={tuple(t.split()[1:3]):B(t.split()[3]) for t in diag['native']['stderr'].splitlines() if t.lstrip().startswith('REFINE_BOUNDARY_ROW')}
        comparison=[]
        for t in upper_bounds:
            if tuple(t[:2]) in baseline_points:
                actual=baseline_points[tuple(t[:2])];bound=B(t[3]);assert bound<=actual
                comparison.append(dict(begin=t[0],day=t[1],bound=str(bound),actual=str(actual),certified=t[2]=='T'))
        assert len(comparison)>=6 and all(not x['certified'] or D(x['bound'])>0 for x in comparison)
        ep=endpoint(dict(runs=runs));continuum=load(PREVIOUS.parent/'saturated-remainder/continuum-envelope.json')
        gap=B(ep['closed_day'])-1-D(continuum['padded_interval_days'][1]);assert gap>0
        profiles[opt]=dict(endpoint=ep,files=files,inventory=rows,SAT=sat,roots=roots,receipt=reuse,work=work,bounds_vs_actual=comparison,
          max_native_seconds=max(x['seconds'] for x in runs),closure_excess_above_continuum_upper_days=str(gap))
    for key in ('endpoint','files','inventory','SAT','roots','receipt','work','bounds_vs_actual','closure_excess_above_continuum_upper_days'):
        assert profiles['O0'][key]==profiles['O2'][key],key
    result=dict(status='PRIVATE_EXACT_ABI_SIXTEEN_STEP_FIXED_ENDPOINT_AND_OWN_RESTART_PASS_TIME_CONVERGENCE_OPEN',profiles=profiles,
       limitations='Whole inventory and analytic SAT cell/source/pool equations independently checked. Actual adjacent opposite root signs and untouched preparation/phase/row gates. A new independent real128 old/young-source and same-state cell audit for the seven-grown private half-owner remains required. Default off; no field/canonical admission; original day66 UNKNOWN; Route C.',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);print(json.dumps({k:profiles['O0'][k] for k in ('endpoint','max_native_seconds','closure_excess_above_continuum_upper_days')}))
if __name__=='__main__':
    with localcontext() as c:c.prec=80;run()

