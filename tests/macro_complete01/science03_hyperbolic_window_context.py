"""Reusable independent hyperbolic current-group reference; shared one work cap.

Extracted from the qualified selected hyperbolic derivation without changing
its kernel, branch checks, old-support proof or conditional Gauss/disc bound.
Every query retains all actual attempted work. No reset inside this context.
"""
import heapq,time
from fractions import Fraction as F
import mpmath as mp
from audit_science03_pooled_stock_native import parse
from derive_science03_pooled_outer_enclosure import Enclosure,Disc,Unsupported

def m(x):return mp.mpf(x.numerator)/x.denominator if isinstance(x,F) else mp.mpf(x)

class HyperbolicWindow:
    def __init__(self,input_bytes,text,limit=20000):
        assert 1<=limit<=20000
        data=parse(input_bytes);o=Enclosure(text,limit)
        raw=[]
        for i in range(0,len(data['frames']),2):
            group=data['frames'][i:i+2];t0,t1=map(F.from_float,group[0]['time'][:2]);domains=[]
            for d in range(2):
                o.pay()
                A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
                E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d])
                C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C
                assert min(C,C+D)>0
                domains.append((A,E-A,C,D))
            raw.append((t0,t1,domains))
        self.o=o;self.raw=raw
    def evaluate(self,begin):
        o=self.o;raw=self.raw;t0,t1,domains=raw[-1];exact_span=t1-t0;q=t1
        def inverse(d,x):
            A,B,C,D=domains[d]
            return t0+exact_span*(x*C-A)/(B-x*D)
        b=m(begin);q=m(q);t=m(t0);span=m(exact_span);delta=q-b
        ts,tr,sm,alpha,H,diam,p1,p2,M=o.cfg;f=o.groups[-1][0]
        slope=(sum(f['c1'])-sum(f['c0']))/span
        o.pay();nodes,weights=mp.gauss_quadrature(14,'legendre')
        charts=[];eligibility=[];old=mp.mpf(0);old_error=mp.mpf(0)
        def primitive(born,u):
            aa=1-(sum(f['c0'])+slope*(born-t))/H;bb=-slope/H
            if bb==0:return mp.sqrt(aa)*u
            root=mp.sqrt(aa+bb*u*u)
            if bb>0:return (u*root+aa/mp.sqrt(bb)*mp.asinh(u*mp.sqrt(bb/aa)))/2
            return (u*root+aa/mp.sqrt(-bb)*mp.asin(u*mp.sqrt(-bb/aa)))/2
        def integral(born,u0,u1):return primitive(born,u1)-primitive(born,u0)
        for d in range(2):
            A,B,C,D=domains[d];kappa=B*C-A*D;assert kappa>0
            F0=A/C;F1=(A+B)/(C+D);old_width=min(F(1),max(F(0),F0))
            initial_birth=raw[0][0]
            for _,_,prior_domains in raw:
                a,bb,c,dd=prior_domains[d]
                for point in (a/c,(a+bb)/(c+dd)):
                    o.pay()
                    if old_width:assert point>=old_width
            if old_width:
                o.pay();theta=o.groups[0][0]['th0'];S=sm*((ts-theta)/(ts-tr))**alpha
                value=m(old_width)*4*(p1,p2)[d]/diam*H/M*S*integral(m(initial_birth),mp.sqrt(b-m(initial_birth)),mp.sqrt(q-m(initial_birth)))
                old+=value;old_error+=mp.mpf('1e-35')*(1+abs(value))
            entry=t0 if F0>=0 else inverse(d,F(0));exit=t1 if F1<=1 else inverse(d,F(1))
            eligibility.append(dict(domain=d+1,kappa=str(kappa),old_width=str(old_width),uniform_old_birth=str(initial_birth),
                prefix_endpoint_old_birth_proved=True,entry=str(entry),exit=str(exit)))
            if min(F(1),F1)<=old_width:continue
            lo=m(entry);hi=m(exit)
            if lo<min(b,hi):charts.append(dict(domain=d,kind='before',left=mp.asinh(mp.sqrt(max(0,b-min(b,hi)))/mp.sqrt(delta)),right=mp.asinh(mp.sqrt(b-lo)/mp.sqrt(delta))))
            if max(lo,b)<hi:charts.append(dict(domain=d,kind='after',left=mp.sqrt(q-hi),right=mp.sqrt(q-max(lo,b))))
        def expd(z):
            c=mp.exp(z.c);return Disc(c,z.r*mp.exp(z.c+z.r)+mp.mpf('1e-40')*abs(c))
        def sinhd(z):
            c=mp.sinh(z.c);return Disc(c,z.r*mp.cosh(abs(z.c)+z.r)+mp.mpf('1e-40')*(1+abs(c)))
        def coshd(z):
            c=mp.cosh(z.c);return Disc(c,z.r*mp.sinh(abs(z.c)+z.r)+mp.mpf('1e-40')*(1+abs(c)))
        def fields(chart,R):
            d=chart['domain'];A,B,C,D=map(m,domains[d])
            if chart['kind']=='before':
                sh=sinhd(R);ch=coshd(R);born=b-delta*sh*sh
                u0=mp.sqrt(delta)*sh;u1=mp.sqrt(delta)*ch
                du=mp.sqrt(delta)*expd(-R);jac=2*delta*sh*ch
            else:
                born=q-R*R;u0=Disc(0);u1=R;du=R;jac=2*R
            capacity=C+(born-t)/span*D
            density=(B*C-A*D)/(span*capacity*capacity)
            theta=f['th0']+(born-t)/span*(f['th1']-f['th0'])
            S=((ts-theta)/(ts-tr)).power(alpha)*sm
            return born,u0,u1,density,S,jac,du
        def modulus(chart,R):
            o.pay();born,u0,u1,density,S,jac,du=fields(chart,R)
            ur=max(u0.r,u1.r);um=max(abs(u0.c),abs(u1.c))
            v0=1-(sum(f['c0'])+slope*(born.c+u0.c*u0.c-t))/H
            v1=1-(sum(f['c0'])+slope*(born.c+u1.c*u1.c-t))/H
            uncertainty=abs(slope)/H*(born.r+2*um*ur+ur*ur)+mp.mpf('1e-38')
            if min(v0,v1)<=uncertainty:raise Unsupported('geometry contour')
            d=chart['domain']
            return (S*density*jac).upper()*4*(p1,p2)[d]/diam*H/M*du.upper()*mp.sqrt(max(v0,v1)+uncertainty)
        def point(chart,r):
            o.pay();d=chart['domain'];A,B,C,D=map(m,domains[d])
            if chart['kind']=='before':
                sh=mp.sinh(r);ch=mp.cosh(r);born=b-delta*sh*sh
                u0=mp.sqrt(delta)*sh;u1=mp.sqrt(delta)*ch;jac=2*delta*sh*ch
            else:
                born=q-r*r;u0=mp.mpf(0);u1=r;jac=2*r
            capacity=C+(born-t)/span*D;density=(B*C-A*D)/(span*capacity*capacity)
            theta=f['th0']+(born-t)/span*(f['th1']-f['th0']);S=sm*((ts-theta)/(ts-tr))**alpha
            return jac*density*S*4*(p1,p2)[d]/diam*H/M*integral(born,u0,u1)
        serial=0;attempts=0;heap=[];rho=mp.mpf(4)
        def panel(chart,a,z,depth):
            nonlocal serial,attempts
            o.pay();attempts+=1;d=chart['domain'];A,B,C,D=map(m,domains[d]);width=z-a;mid=(a+z)/2
            density=(B*C-A*D)/(span*min(C,C+D)**2)
            jacmax=(2*delta*mp.sinh(chart['right'])*mp.cosh(chart['right']) if chart['kind']=='before' else 2*chart['right'])
            upper=jacmax*density*sm*4*(p1,p2)[d]/diam*H/M*mp.sqrt(delta)
            value=upper*width/2;error=value;method='positive_range'
            try:
                bound=modulus(chart,Disc(mid,width*(rho+1/rho)/4))
                allowance=4*width*bound*rho**(-28)/(1-1/rho)
                sampled=mp.fsum(w*point(chart,mid+width*x/2) for x,w in zip(nodes,weights))*width/2
                allowance+=mp.mpf('1e-35')*width*(1+bound+abs(sampled))
                if allowance<error:value=sampled;error=allowance;method='analytic_gauss'
            except Unsupported:pass
            serial+=1
            return (-error,serial,dict(chart=chart,left=a,right=z,depth=depth,value=value,error=error,method=method))
        failure=None
        try:
            for chart in charts:heapq.heappush(heap,panel(chart,chart['left'],chart['right'],0))
            while True:
                value=old+sum(p[2]['value'] for p in heap);error=old_error-sum(p[0] for p in heap)
                rounding=abs(value-mp.mpf(float(value)))
                if error+rounding<=mp.mpf(float(2e-15)):break
                if len(heap)>=256:raise RuntimeError('panel limit')
                _,_,p=heapq.heappop(heap)
                if p['depth']>=64:raise RuntimeError('depth limit')
                mid=(p['left']+p['right'])/2
                for a,z in ((p['left'],mid),(mid,p['right'])):heapq.heappush(heap,panel(p['chart'],a,z,p['depth']+1))
        except RuntimeError as exc:failure=str(exc)
        if failure:raise RuntimeError(failure)
        rounding=abs(value-mp.mpf(float(value)))
        return mp.mpf(float(value)),error+rounding
