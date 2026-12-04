"""Fresh selected-prefix reference with proved original geometry reversal.

All metadata, coefficient and quadrature work uses the existing owner ledger.
No current/birth reference or state is mutated. This remains an independent
conditional arithmetic component until typed native ownership is qualified.
"""
from fractions import Fraction as F
import hashlib,heapq
import mpmath as mp
from audit_science03_pooled_stock_native import parse
from science03_hyperbolic_window_context import m
from derive_science03_pooled_outer_enclosure import Disc,Unsupported

def closed_pair_kernel(coeff,G2,beta,R,ledger):
    if R==0:return Disc(0)
    guard=mp.mpf('1e-35');N=len(coeff)-1;RD=Disc(R,mp.mpf('1e-60')*abs(R));p=Disc(0)
    for c in reversed(coeff):ledger.pay();p=p*RD*RD+c
    GD=Disc(G2,mp.mpf('1e-60')*max(1,abs(G2)))
    value=RD*GD.power(mp.mpf('.5'))*p;z=beta/G2*R*R
    if z>=1:raise Unsupported('closed kernel tail radius')
    tail=abs(R)*mp.sqrt(G2)*mp.sqrt(2)*z**(N+1)/(1-z)
    return Disc(value.c,value.r+tail+guard*abs(R))

def evaluate_prefix_reversal(s,input_bytes):
    start=s.o.work;o=s.o;data=parse(input_bytes);raw=s.context.raw;guard=mp.mpf('1e-35');N=12;rho=mp.mpf(4)
    ts,tr,sm,alpha,H,diam,p1,p2,M=s.cfg
    if not s.ready or len(raw)!=4 or data['closed']:raise Unsupported('selected complete prefix family')
    if [(a,b) for a,b,_ in raw]!=[(F(0),F(1)),(F(1),F(2)),(F(2),F(3)),(F(3),F(4))]:raise Unsupported('selected equal-time prefix')
    # Match every actual endpoint source word with the prepared immutable
    # source-record context, then prove geometry reversal on original values.
    checked=0
    for g,group in enumerate(s.o.groups):
        for node,frame in enumerate(group):
            native=data['frames'][2*g+node]
            for ep in (0,1):
                o.pay();o.pay();suffix='begin' if ep==0 else 'end'
                for field,key in (('capacity','c'),('water','w')):
                    assert all(mp.mpf(x)==y for x,y in zip(native[field+'_'+suffix],frame[key+str(ep)]))
                assert mp.mpf(native['time'][ep])==frame['t'+str(ep)]
                assert mp.mpf(native['time'][2+ep])==frame['th'+str(ep)]
                checked+=1
    reversal_checks=0
    for node in range(2):
        grow=data['frames'][2+node];recede=data['frames'][4+node]
        for field in ('capacity','water'):
            for d in range(2):
                for left,right in (('begin','end'),('end','begin')):
                    o.pay();o.pay();assert F.from_float(grow[field+'_'+left][d])==F.from_float(recede[field+'_'+right][d]),'original geometry not reversed';reversal_checks+=1
    initial=s.o.groups[0][0];growth=s.o.groups[1][0];recede=s.o.groups[2][0]
    for d in range(2):
        o.pay();o.pay();assert initial['c0'][d]==initial['c1'][d]==growth['c0'][d]==recede['c1'][d]
    G2=1-sum(growth['c1'])/H;beta=(sum(growth['c0'])-sum(growth['c1']))/H
    if min(G2,beta)<=0:raise Unsupported('selected positive void kernel')
    def D(x):return Disc(x,mp.mpf('1e-60')*max(1,abs(x)))
    domains=raw[1][2];old=[];rmax=[];eligibility=[]
    for d,(A,B,C,DD) in enumerate(domains):
        o.pay();kappa=B*C-A*DD;assert kappa>0 and (A+B)/(C+DD)<=1
        width=min(F(1),max(F(0),A/C));old.append(m(width));E=F(1) if A>=0 else F(1)-A/B
        rmax.append(mp.sqrt(2-m(E)))
        # Every old support endpoint proves continuous birth0 contact.
        for _,_,prior in raw[:3]:
            a,b,c,dd=prior[d]
            for x in (a/c,(a+b)/(c+dd)):
                o.pay()
                if width:assert x>=width
        eligibility.append(dict(domain=d+1,old_width=str(m(width)),entry_exact=str(E),peak_width=str(m((A+B)/(C+DD))),root_max=str(rmax[-1])))
    if beta/G2*max(rmax)**2>=mp.mpf('.04'):raise Unsupported('fixedN12 real kernel convergence')
    coeff=[];binom=Disc(1);ratio=D(beta)/D(G2);power=Disc(1);root2=Disc(2).power(mp.mpf('.5'));moment_rows=[]
    for n in range(N+1):
        moment=Disc(0)
        for k in range(n+1):
            for _ in range(4):o.pay()
            c=mp.binomial(n,k)
            moment=moment+c*(((-1)**(n-k))+((-1)**k)*(root2*mp.mpf(2)**k-1))/(2*k+1)
        for _ in range(4):o.pay()
        coeff.append(binom*moment*power);moment_rows.append(dict(n=n,moment=str(moment.c),moment_error=str(moment.r),coefficient=str(coeff[-1].c),coefficient_error=str(coeff[-1].r)))
        if n<N:
            for _ in range(4):o.pay()
            binom=binom*(mp.mpf('.5')-n)/(n+1);power=power*ratio
    def kernel(R):return closed_pair_kernel(coeff,G2,beta,R,o)
    def fields(R):
        birth=2-R*R;theta=D(growth['th0'])+(D(birth)-1)*(growth['th1']-growth['th0'])
        S=D(sm)*((D(ts)-theta)/(ts-tr)).power(alpha)
        return birth,S
    charts=[(mp.mpf(0),rmax[1],(0,1)),(rmax[1],rmax[0],(0,))]
    serial=0;attempts=[];heap=[]
    def panel(ci,a,b,depth):
        nonlocal serial
        before=o.work;o.pay();active=charts[ci][2];mid=(a+b)/2;width=b-a;R=Disc(mid,width*(rho+1/rho)/4)
        # Direct whole-complex-disc kernel norm, independent of truncation.
        if beta*R.upper()**2>=G2:raise Unsupported('closed geometry contour')
        born=2-R*R;theta=D(growth['th0'])+(born-1)*(growth['th1']-growth['th0']);S=D(sm)*((D(ts)-theta)/(ts-tr)).power(alpha)
        norm_kernel=R.upper()*mp.sqrt(2)*mp.sqrt(G2+beta*R.upper()**2);modulus=mp.mpf(0)
        for d in active:
            o.pay();A,B,C,DD=map(m,domains[d]);capacity=D(C)+(born-1)*DD
            Fd=D(B*C-A*DD)/capacity/capacity
            modulus+=4*(p1,p2)[d]/diam*H/M*2*R.upper()*Fd.upper()*S.upper()*norm_kernel
        outer=4*width*modulus*rho**(-28)/(1-1/rho);value=mp.mpf(0);inner=mp.mpf(0)
        for x,w in zip(s.nodes,s.weights):
            o.pay();rr=mid+width*x/2;birth,S0=fields(rr);K=kernel(rr);q=Disc(0)
            for d in active:
                o.pay();A,B,C,DD=map(m,domains[d]);capacity=D(C)+(D(birth)-1)*DD;Fd=D(B*C-A*DD)/capacity/capacity
                q=q+4*(p1,p2)[d]/diam*H/M*2*D(rr)*Fd*S0*K
            value+=w*q.c*width/2;inner+=abs(w)*q.r*width/2
        error=outer+inner+guard*width*(1+abs(value));serial+=1
        r=dict(chart=ci,left=str(a),right=str(b),depth=depth,value=str(value),allowance=str(error),outer_error=str(outer),inner_error=str(inner),modulus=str(modulus),work=o.work-before)
        attempts.append(r);return (-error,serial,r)
    for ci,(a,b,_) in enumerate(charts):heapq.heappush(heap,panel(ci,a,b,0))
    # Original uniform birth0 kernel, from0to3 with actual piecewise Gamma.
    old_value=D(0);old_error=mp.mpf(0);old_parts=[];prefactor=sum(s.old)
    o.pay();g0=D(1-sum(initial['c0'])/H).power(mp.mpf('.5'));old_value=old_value+g0
    for group_index in (1,2):
        o.pay();frame=s.o.groups[group_index][0];a=mp.sqrt(frame['t0']);b=mp.sqrt(frame['t1']);width=b-a;mid=(a+b)/2
        slope=(sum(frame['c1'])-sum(frame['c0']))/(frame['t1']-frame['t0']);U=Disc(mid,width*(rho+1/rho)/4)
        gamma=(1-(D(sum(frame['c0']))+D(slope)*(U*U-frame['t0']))/H).power(mp.mpf('.5'));outer=4*width*gamma.upper()*rho**(-28)/(1-1/rho)
        value=mp.mpf(0)
        for x,w in zip(s.nodes,s.weights):
            o.pay();u=mid+width*x/2;value+=w*mp.sqrt(1-(sum(frame['c0'])+slope*(u*u-frame['t0']))/H)*width/2
        old_value=old_value+D(value);old_error+=outer+guard*width;old_parts.append(dict(group=group_index,value=str(value),outer_error=str(outer)))
    old_value=old_value*D(prefactor);old_error=old_error*abs(prefactor)+old_value.r
    while old_error-sum(t[0] for t in heap)>mp.mpf('2e-15'):
        if len(heap)>=256:raise RuntimeError('prefix panel limit')
        _,_,r=heapq.heappop(heap)
        if r['depth']>=64:raise RuntimeError('prefix depth limit')
        a,b=mp.mpf(r['left']),mp.mpf(r['right']);mid=(a+b)/2
        for lo,hi in ((a,mid),(mid,b)):heapq.heappush(heap,panel(r['chart'],lo,hi,r['depth']+1))
    value=old_value.c+sum(mp.mpf(t[2]['value']) for t in heap);error=old_error-sum(t[0] for t in heap)+guard*(1+abs(value))
    return dict(status='SELECTED_PREFIX_REVERSAL_REFERENCE_ENCLOSURE_PASS',query='3',value=str(value),allowance=str(error),work=o.work-start,total_work=o.work,
        input_sha256=hashlib.sha256(input_bytes).hexdigest(),matched_source_endpoints=checked,exact_original_reversal_checks=reversal_checks,
        eligibility=eligibility,kernel_order=N,kernel_coefficients=moment_rows,panels=[t[2] for t in heap],attempts=attempts,
        old_value=str(old_value.c),old_error=str(old_error),old_parts=old_parts,
        zero_duration_kernel_centre=str(kernel(mp.mpf(0)).c),zero_duration_kernel_radius=str(kernel(mp.mpf(0)).r),
        native_implementation=False,full_macro_goal_achieved=False)
