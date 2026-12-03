"""Independent continuous-birth Darcy dominance certificate on the actual finer prefix.
Positive chronological derivative bounds cover intervals, not a sampled wall law.
"""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
PARENT=PREVIOUS.parent/'time-refine19';RAW=PREVIOUS.parent/'past-darcy-contract';RAW.mkdir(exist_ok=True)
B=lambda x:D.from_float(float(x))
def audit(opt):
    start=time.monotonic();work=0
    def charge(n=1):
        nonlocal work
        work+=n
        if work>20000:raise RuntimeError('independent source-work cap')
    native=json.loads((PARENT/(opt+'-result.json')).read_text())
    diagnostic=json.loads((PARENT/(opt+'-source-cost-diagnostic.json')).read_text())
    unique={}
    for line in native['runs'][0]['stdout'].splitlines():
        t=line.split()
        if t and t[0]=='ARRIVAL_FMR_FRAME' and t[2]=='1':unique[int(t[1])]=list(map(B,t[4:]))
    frames=list(unique.values());assert len(frames)==7
    cfg=(PREVIOUS.parent/'grown-source'/(opt+'-case5-oracle-input.txt')).read_text().splitlines()
    params=list(map(B,cfg[1].split()));nq=8
    quadrature=[list(map(B,l.split())) for l in cfg[3:11]]
    actual=(PARENT/(opt+'-input.txt')).read_text().splitlines()
    assert int(actual[1])==nq
    assert quadrature==[list(map(B,l.split())) for l in actual[2:2+nq]]
    coefficients_input=list(map(B,actual[0].split()))
    assert params[6]==coefficients_input[1] and params[7]==coefficients_input[0]
    age0=params[1];H=params[3];diam=params[4];Mref=params[5];ts=params[6];tr=params[7];smax=params[8];alpha=params[9]
    C=frames[0][4];normal=ts-tr;gamma=4*(1-C/H).sqrt()/diam;A=gamma*smax/normal**alpha;Cbase=A/Mref
    Dcoef=8*B(1.5)/diam**2;beta=alpha-D('.5');assert 0<beta<D('.5')
    seeds=[(w*((x+1)/2)**2,((x+1)/2)**2) for x,w in quadrature]
    initial=Cbase*(ts-frames[0][2])**alpha*frames[0][-2]
    begin=frames[-1][1]
    queries=[l.split() for l in diagnostic['native']['stderr'].splitlines() if l.lstrip().startswith('REFINE_SOURCE_QUERY')]
    targets=[]
    for day_value in ('1.0000070205956890','1.0000068710085968'):
        q=next(t for t in queries if float(t[1])==float(begin) and float(t[2])==float(day_value) and t[6]=='T')
        day=B(q[2]);wet=B(q[3]);Tnative=B(q[10]);pending=[begin,day,frames[-1][3],ts,C,C,frames[-1][-1],wet]
        allframes=frames+[pending];positive=[f for f in allframes if f[-1]>f[-2]]
        own=[];post=[];coefficients=[]
        for f in positive:
            t0,t1,theta0,theta1,c0,c1,z0,z1=f;span=t1-t0;width=z1-z0;d0=ts-theta0;d1=ts-theta1;delta=d1-d0
            assert d0>0 and d1>=0 and span>0 and width>0
            Q0=Q1=Qscale=postsum=D(0);cs=[]
            for (x,w),(seed,y) in zip(quadrature,seeds):
                charge();u=(x+1)/2;z=d0+delta*(1-y);assert z>0
                Q0+=seed*D('1.5')*d0**alpha
                term=D('1.5')*z**alpha;variation=alpha*delta*(1-y)*z**(alpha-1)
                Q1+=seed*(term+variation);Qscale+=seed*(abs(term)+abs(variation))
                postsum+=w*z**alpha/2;cs.append(Cbase*width*w*u*z**alpha)
            pad=128*B(2**-52)*(abs(Q0)+Qscale);assert min(Q0,Q1)>pad
            own.append(Cbase*width/span.sqrt()*(max(Q0,Q1)+pad))
            post.append(Cbase*width/span.sqrt()*postsum)
            coefficients.append(cs)
        # Each segment bounds all earlier frozen roots at its left endpoint
        # plus its own partial-frame derivative; later frames are not born yet.
        segment=[]
        for j,f in enumerate(positive):
            left=f[0];value=initial/(2*(left-age0).sqrt())+max(own[j],post[j])
            for k,old in enumerate(positive[:j]):
                for (x,w),coefficient in zip(quadrature,coefficients[k]):
                    charge();u=(x+1)/2;lag=left-old[1]+(old[1]-old[0])*u*u;assert lag>0
                    value+=coefficient/(2*lag.sqrt())
            segment.append(value*(1+D('1e-12')))
        suffix=[max(segment[j:]) for j in range(len(segment))]
        coarse=initial/(2*(positive[0][0]-age0).sqrt())+sum(max(own[j],post[j]) for j in range(len(positive)-1))+own[-1]
        coarse*=1+D('1e-12')
        def clock(t):
            charge();value=initial*(t-age0).sqrt()
            for f in positive:
                t0,t1,theta0,theta1,c0,c1,z0,z1=f
                if t<=t0:break
                span=t1-t0;elapsed=min(t,t1)-t0;width=(z1-z0)*elapsed/span
                if not width:continue
                for x,w in quadrature:
                    charge();u=(x+1)/2;r=elapsed/span*(1-u*u)
                    d=(ts-theta0)+((ts-theta1)-(ts-theta0))*r
                    value+=Cbase*width*w*u*d**alpha*(t-min(t,t1)+elapsed*u*u).sqrt()
            return value
        T=clock(day);assert abs(T-Tnative)<D('2e-19')
        time_pad=8*B(2**-52)*max(1,abs(day))
        # Existing cache absolute target plus literal positive-sum/birth-time bounds.
        E=D('2e-15')+256*B(2**-52)*(T+D('2e-15'))
        supports=[]
        for j,f in enumerate(positive[:-1]):
            t0,t1,theta0,theta1,c0,c1,z0,z1=f;span=t1-t0;width=z1-z0;v=width/span;tau=day-t1
            amin=tau-time_pad;amax=day-t0+time_pad;assert amin>0
            base=wet-z1;lower_base=base-v*time_pad;assert lower_base-v*time_pad>0
            def ratio_bound(M):
                effective=M+(E+M*time_pad)/amin
                factor=A*effective**alpha/(2*Dcoef)
                critical=beta*(lower_base-v*tau)/((1-beta)*v)
                point=max(amin,min(amax,critical))
                ratios=[factor*x**beta/(lower_base+v*(x-tau)) for x in (amin,point,amax)]
                return max(ratios)*(1+D('1e-12'))
            envelope=ratio_bound(suffix[j]);loose=ratio_bound(coarse);samples=[]
            for m in range(17):
                fraction=D(m)/16;birth=t0+span*fraction;age=day-birth;gap=T-clock(birth)
                assert gap>0
                phi=A*gap**alpha/(2*age.sqrt());darcy=Dcoef*(wet-z0-width*fraction)
                samples.append(phi/darcy)
            assert max(samples)<envelope
            supports.append(dict(index=j,derivative_upper=str(suffix[j]),ratio_upper=str(envelope),
                loose_ratio_upper=str(loose),sampled_max_ratio=str(max(samples)),strictly_Darcy=envelope<1-D('1e-12')))
        if targets:assert any(not s['strictly_Darcy'] for s in supports) and max(D(s['sampled_max_ratio']) for s in supports)>1
        targets.append(dict(day=str(day),wet=str(wet),native_source_rate=q[9],reference_error=str(abs(T-Tnative)),
            segment_derivative_upper=list(map(str,segment)),sum_max_derivative_upper=str(coarse),supports=supports))
    assert all(s['strictly_Darcy'] for s in targets[0]['supports'])
    elapsed=time.monotonic()-start;assert elapsed<20
    result=dict(status='INDEPENDENT_STRICT_PAST_DARCY_CERTIFICATE_NEAR_ROOT_PASS_ACTIVE_MIDPOINT_RETAINS_FALLBACK',
        checkpoint_sha256=sha(Path(native['folder'])/'write/step003.bin'),targets=targets,work=work,seconds=elapsed,
        proof='On each affine frame Qprime has the sign of deficit slope. Positive Q0/Q1 therefore bound its entire partial derivative. Earlier frozen positive roots have maximal derivative at the segment left endpoint; later births do not yet exist. Include the current frame frozen right derivative as well, so an ensuing no-growth gap is covered. A suffix maximum of these segment bounds covers every chronological time between each physical birth support and the current point. With existing reference and birth-time allowances, gap<=M*age+E+M*time_pad. Thus Phi<=A/2*(M+(deficit+E+M*time_pad)/amin)^alpha*age^(alpha-0.5). The ratio to positive affine Darcy has derivative sign beta*(base-v*tau)-(1-beta)*v*age, so its maximum is at an endpoint or the clamped sole critical age. This proves an entire physical support, not just quadrature nodes. Finite Decimal80 point samples are independent negative/cross-checks of the analytic envelope, not the proof.',
        scope='Literal globally finer six-grown-frame prefix and two actual theta_s query points. One near-root all-Darcy source point and one genuinely active midpoint. No native implementation, changed physics, tolerance/cap, or full time/field admission. Current born source/cut and all fresh gates stay mandatory.',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'],work,elapsed,[(t['day'],[s['ratio_upper'] for s in t['supports']]) for t in targets])
    return result
if __name__=='__main__':
    with localcontext() as c:
        c.prec=80;a=audit('O0');b=audit('O2');a.pop('seconds');b.pop('seconds');assert a==b
