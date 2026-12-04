"""One counted analytic-disc/Gauss14 proof of both newborn sorptivity walls.

This component includes its actual reference preparation, checks and all
failed contour attempts. It excludes the separate old material physical flux,
max partition, amounts and coupled host; never a full application claim.
"""
import heapq,json,time,sys
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_recurrence import CurrentGroupRecurrence as CurrentGroupPolynomial
from science03_hyperbolic_window_context import m
from derive_science03_pooled_outer_enclosure import Disc,Unsupported
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'smooth-outer';RAW.mkdir(exist_ok=True)
G=[0,0,3,-2];GP=[0,6,-6];P=[1,2]

def run(cap=20000):
    cap=int(cap);assert 1<=cap<=20000
    mp.mp.dps=75;started=time.monotonic();i=1
    while (RAW/f'outer-{i:03d}.json').exists():i+=1
    out=RAW/f'outer-{i:03d}.json';native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);data=parse(input.read_bytes())
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];s=CurrentGroupPolynomial(input.read_bytes(),text,cap)
    ts,tr,sm,alpha,H,diam,p1,p2,M=s.cfg;deficit=ts-mp.mpf(data['frames'][-2]['time'][3]);gammaq=mp.sqrt(1-sum(s.o.groups[-1][0]['c1'])/H)
    for _ in range(12):s.o.pay()
    domains=s.context.raw[-1][2];walls=[4*p/diam*gammaq for p in (p1,p2)];rmax=[mp.sqrt(d['Lq']) for d in s.new]
    charts=[dict(lo=mp.mpf(0),hi=rmax[1],active=(0,1),ending=1),dict(lo=rmax[1],hi=rmax[0],active=(0,),ending=0)]
    Wmax,Emax=s.evaluate_delta(s.q-s.t0);guard=mp.mpf('1e-35');rho=mp.mpf(4);serial=0;attempts=[];heap=[];failure=None
    K1_proof=[];parallel=mp.mpf(float(.33));shape=mp.mpf(float(.15));matrix_head=mp.mpf(float(-.2))
    moisture=parallel+(1-parallel)*(1-(deficit/(ts-tr))**alpha)
    for d in range(2):
        s.o.pay();rem=sum(data['water'][d::2]);gwl=0.
        for j in (1,0):
            c=data['capacity'][2*j+d]
            if rem>=c:rem-=c;gwl+=1.
            else:gwl+=rem/c;break
        s.o.pay();bulk=8*shape*(p1,p2)[d]/diam**2*moisture
        phi_lower=walls[d]*sm*(deficit/(ts-tr))**alpha-guard
        darcy_upper=2*rmax[d]*bulk*max(0,mp.mpf(gwl-1)-matrix_head)+guard
        if phi_lower<=darcy_upper:raise Unsupported('K1 whole-wall dominance')
        K1_proof.append(dict(domain=d+1,phi_unscaled_lower=str(phi_lower),darcy_unscaled_upper=str(darcy_upper),conductivity='1',root_max=str(rmax[d])))

    monotone=[]
    for domain in s.new:
        for _ in range(4):s.o.pay()
        aa,cc=domain['a'],domain['c'];Lq=domain['Lq']
        sign0=2*cc-alpha*aa;sign1=sign0+aa*cc*(alpha-2)*Lq
        if min(sign0.c-sign0.r,sign1.c-sign1.r)<=0:raise Unsupported('real production monotonicity')
        GammaE=mp.sqrt(1-(s.capacity0+s.capacity_slope*(domain['E']-s.t0))/H)
        fq=(1-aa*Lq).power(alpha)/((1-cc*Lq)*(1-cc*Lq))
        factor=(Disc(gammaq,mp.mpf('1e-60'))/Disc(GammaE,mp.mpf('1e-60'))*fq).upper()*(1+guard)
        monotone.append(factor)
    oldlo=sum(s.old)*gammaq/(2*mp.sqrt(s.q));oldhi=sum(s.old)*mp.sqrt(1-s.capacity0/H)/(2*mp.sqrt(s.t0))
    # Gamma(t)/sqrt(t) is decreasing when its squared affine numerator
    # has positive intercept: gamma(t)^2=A+B*t, A>0.
    if 1-(s.capacity0-s.capacity_slope*s.t0)/H<=0:raise Unsupported('old production monotonicity')
    def real_window_interval(delta):
        s.o.pay();lo=delta*oldlo;hi=delta*oldhi
        for domain,factor in zip(s.new,monotone):
            s.o.pay();Lq=domain['Lq'];z=min(delta,Lq)/Lq
            difference=Lq**mp.mpf('1.5') if z==1 else -Lq**mp.mpf('1.5')*mp.expm1(mp.mpf('1.5')*mp.log1p(-z))
            lo+=(domain['K'].c-domain['K'].r)*mp.mpf(2)/3*difference
            hi+=domain['K'].upper()*factor*mp.mpf(2)/3*difference
        return lo-guard,hi+guard

    def D(x):return Disc(x,mp.mpf('1e-60')*max(1,abs(x)))
    def poly(coeff,V):
        centre=mp.mpf(0);radius=mp.mpf(0)
        for k in range(len(coeff)):
            t=mp.mpf(0)
            for j in range(k,len(coeff)):
                s.o.pay();t+=mp.binomial(j,k)*coeff[j]*V.c**(j-k)
            if k==0:centre=t
            else:radius+=abs(t)*V.r**k
        return Disc(centre,radius+guard)
    def geometry(chart,V):
        X=V if V.c<=mp.mpf('.5') else 1-V
        gv=poly(G,X)
        if V.c>mp.mpf('.5'):gv=1-gv
        R=D(chart['lo'])+D(chart['hi']-chart['lo'])*gv
        Rp=D(chart['hi']-chart['lo'])*poly(GP,X)
        born=D(s.q)-R*R;Gamma=(1-(D(s.capacity0)+D(s.capacity_slope)*(born-s.t0))/H).power(mp.mpf('.5'))
        return R,Rp,born,Gamma
    def upper_modulus(chart,a,b):
        s.o.pay();mid=(a+b)/2;r=(b-a)*(rho+1/rho)/4;V=Disc(mid,r)
        R,Rp,born,Gamma=geometry(chart,V)
        if born.c<=born.r:raise Unsupported('old time contour')
        tprime=sum(abs(pref) for pref in s.old)*Gamma.upper()/(2*mp.sqrt(born.c-born.r))
        fd=[];birth_proofs=[]
        for d in chart['active']:
            s.o.pay();domain=s.new[d];L=born-domain['E'];A,B,C,DD=map(m,domains[d])
            capacity=D(C)+(born-s.t0)/s.span*DD
            fd.append(D(B*C-A*DD)/(D(s.span)*capacity*capacity))
            if L.c>L.r:root=L.power(mp.mpf('.5')).upper();Lnorm=L.upper();factor='regular'
            elif d==chart['ending']:
                # Identity fixed by chart construction, not rounded time equality.
                Q=D(chart['hi']-chart['lo'])*poly(P,V)*(D(chart['hi'])+R)
                root=(1-V).upper()*Q.power(mp.mpf('.5')).upper();Lnorm=(1-V).upper()**2*Q.upper();factor='endpoint'
            else:raise Unsupported('unfactored birth contour')
            aa,cc=domain['a'].upper(),domain['c'].upper()
            if max(aa,cc)*Lnorm>=1:raise Unsupported('Abel constitutive contour')
            birth_proofs.append(dict(domain=d+1,mode=factor,root_modulus=str(root),birth_span_modulus=str(Lnorm),a_modulus=str(aa),c_modulus=str(cc)))
            GammaE=mp.sqrt(1-(s.capacity0+s.capacity_slope*(domain['E']-s.t0))/H)-mp.mpf('1e-60')
            tprime+=domain['K'].upper()*Gamma.upper()/GammaE*root*(1+aa*Lnorm)**alpha/(1-cc*Lnorm)**2
        derivative=2*R.upper()*Rp.upper()*tprime*(1+guard)
        if r*derivative>=deficit+Wmax+Emax+guard:raise Unsupported('gap preflight')
        # Paid real-centre observation, combined with a complex derivative
        # bound valid throughout the whole enclosing disc.
        v=mid;gv=v*v*(3-2*v) if v<=mp.mpf('.5') else 1-(1-v)**2*(3-2*(1-v))
        root=chart['lo']+(chart['hi']-chart['lo'])*gv;wl,wu=real_window_interval(root*root)
        gap=Disc(deficit+(wl+wu)/2,(wu-wl)/2+r*derivative+guard)
        normalized=(gap/(ts-tr)).power(alpha)
        by_domain=[mp.mpf(0),mp.mpf(0)]
        for d,F in zip(chart['active'],fd):by_domain[d]=(D(walls[d])*sm*normalized*F*H*Rp).upper()
        bound=sum(by_domain)
        return bound,dict(birth_proofs=birth_proofs,birth_centre=str(born.c),birth_radius=str(born.r),Gamma_centre=str(Gamma.c),Gamma_radius=str(Gamma.r),domain_moduli=list(map(str,by_domain)),mid=str(mid),radius=str(r),root_centre=str(R.c),root_radius=str(R.r),gap_centre=str(gap.c),gap_radius=str(gap.r),real_window_lower=str(wl),real_window_upper=str(wu),derivative_modulus=str(derivative),modulus=str(bound))
    def point(chart,v):
        s.o.pay();gv=v*v*(3-2*v) if v<=mp.mpf('.5') else 1-(1-v)**2*(3-2*(1-v))
        R=chart['lo']+(chart['hi']-chart['lo'])*gv;Rp=(chart['hi']-chart['lo'])*6*v*(1-v)
        w,e=s.evaluate_delta(R*R);gap=Disc(deficit+w,e+guard);result=Disc(0);parts=[Disc(0),Disc(0)];born=s.q-R*R
        for d in chart['active']:
            s.o.pay();A,B,C,DD=map(m,domains[d]);capacity=D(C)+(D(born)-s.t0)/s.span*DD
            F=D(B*C-A*DD)/(D(s.span)*capacity*capacity)
            parts[d]=D(walls[d])*sm*(gap/(ts-tr)).power(alpha)*F*H*D(Rp)
            result=result+parts[d]
        return result,parts
    def panel(ci,a,b,depth):
        nonlocal serial
        before=s.o.work;s.o.pay();chart=charts[ci];width=b-a;U=mp.mpf(0);Udom=[mp.mpf(0),mp.mpf(0)]
        for d in chart['active']:
            A,B,C,DD=map(m,domains[d]);Fd=(B*C-A*DD)/(s.span*min(C,C+DD)**2)
            Udom[d]=walls[d]*sm*((deficit+Wmax+Emax)/(ts-tr))**alpha*Fd*H*(chart['hi']-chart['lo'])*mp.mpf('1.5');U+=Udom[d]
        value=U*width/2;error=value;inner=mp.mpf(0);outer=error;proof=None;reason=None;method='positive_range';values_dom=[u*width/2 for u in Udom];errors_dom=values_dom.copy()
        try:
            bound,proof=upper_modulus(chart,a,b)
            outer=4*width*bound*rho**(-28)/(1-1/rho)
            sampled=mp.mpf(0);inner=mp.mpf(0);sdom=[mp.mpf(0),mp.mpf(0)];edom=[mp.mpf(0),mp.mpf(0)]
            for x,w in zip(s.nodes,s.weights):
                v=(a+b)/2+width*x/2;result,parts=point(chart,v);sampled+=w*result.c*width/2;inner+=abs(w)*result.r*width/2
                for d in chart['active']:
                    s.o.pay();sdom[d]+=w*parts[d].c*width/2;edom[d]+=abs(w)*parts[d].r*width/2
            allowance=outer+inner+guard*width*(1+abs(sampled))
            if allowance<error:
                value=sampled;error=allowance;method='analytic_gauss';values_dom=sdom
                errors_dom=[4*width*mp.mpf(proof['domain_moduli'][d])*rho**(-28)/(1-1/rho)+edom[d]+guard*width*(1+abs(sdom[d])) for d in range(2)]
        except Unsupported as exc:reason=str(exc)
        serial+=1;r=dict(chart=ci,left=str(a),right=str(b),depth=depth,value=str(value),error=str(error),outer_error=str(outer),inner_error=str(inner),method=method,reason=reason,proof=proof,domain_values=list(map(str,values_dom)),domain_errors=list(map(str,errors_dom)),work=s.o.work-before)
        attempts.append(r);return (-error,serial,r)
    def persist(status):
        result=dict(status=status,reason=failure,work=s.o.work,seconds=time.monotonic()-started,preparation_work=s.preparation_work,cap=cap,K1_global_dominance=K1_proof,
            attempts=attempts,panels=[t[2] for t in heap],target='2e-15',input_sha256=sha(input),record_sha256=sha(record),
            source_sha256=sha(__file__),polynomial_sha256=sha(Path(__file__).with_name('science03_current_group_polynomial.py')),recurrence_sha256=sha(Path(__file__).with_name('science03_current_group_recurrence.py')),
            full_physical_source_qualified=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,original_periods_launched=0,full_macro_goal_achieved=False)
        out.write_text(json.dumps(result,indent=2)+'\n');return result
    persist('PREPARED')
    try:
        for ci in range(2):heapq.heappush(heap,panel(ci,mp.mpf(0),mp.mpf(1),0))
        while -sum(t[0] for t in heap)>mp.mpf('2e-15'):
            if len(heap)>=256:raise RuntimeError('panel limit')
            _,_,p=heapq.heappop(heap)
            if p['depth']>=64:raise RuntimeError('depth limit')
            a,b=mp.mpf(p['left']),mp.mpf(p['right']);mid=(a+b)/2
            children=[panel(p['chart'],lo,hi,p['depth']+1) for lo,hi in ((a,mid),(mid,b))]
            for child in children:heapq.heappush(heap,child)
            persist('RUNNING')
        result=persist('SELECTED_NEWBORN_SORPTIVITY_OUTER_ENCLOSURE_PASS')
        result.update(value=str(sum(mp.mpf(t[2]['value']) for t in heap)),allowance=str(-sum(t[0] for t in heap)),
            domain_values=[str(sum(mp.mpf(t[2]['domain_values'][d]) for t in heap)) for d in range(2)],
            domain_allowances=[str(sum(mp.mpf(t[2]['domain_errors'][d]) for t in heap)) for d in range(2)],selected_newborn_K1_flux_qualified=True)
        out.write_text(json.dumps(result,indent=2)+'\n')
    except (RuntimeError,Unsupported) as exc:
        failure=str(exc);result=persist('REFUSED')
    for name in ('derive_science03_smooth_outer.py','science03_current_group_polynomial.py'):
        p=Path(__file__).with_name(name);(RAW/('source-'+sha(p)+'.py')).write_bytes(p.read_bytes())
    assert sha(input)==native['input_sha256']
    print(json.dumps({k:result[k] for k in ('status','reason','work','seconds')}));print('panels',len(heap),'attempts',len(attempts))
if __name__=='__main__':run(*sys.argv[1:])
