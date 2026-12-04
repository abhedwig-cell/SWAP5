"""Conditional guarded Abel-production series on one original current group.

One shared visit ledger, including coefficient reads/convolution and every
query. Actual reference windows are specified by delta=q-b, avoiding loss of
small positive intervals when a birth centre rounds to q. Not native admission.
"""
import mpmath as mp
from fractions import Fraction as F
from science03_hyperbolic_window_context import HyperbolicWindow,m
from derive_science03_pooled_outer_enclosure import Disc,Unsupported

class CurrentGroupSeries:
    def __init__(self,input_bytes,text,limit=20000):
        self.ready=False
        self.context=HyperbolicWindow(input_bytes,text,limit);self.o=self.context.o
        self.N=40;self.new=[];self.old=[];self.proof=[]
        ts,tr,sm,alpha,H,diam,p1,p2,M=self.o.cfg;self.cfg=self.o.cfg
        t0,q,domains=self.context.raw[-1];self.t0=m(t0);self.q=m(q);self.span=m(q-t0)
        f=self.o.groups[-1][0];theta_slope=(f['th1']-f['th0'])/self.span
        self.capacity_slope=(sum(f['c1'])-sum(f['c0']))/self.span;self.capacity0=sum(f['c0']);self.H=H
        if min(theta_slope,-self.capacity_slope)<=0:raise Unsupported('selected positive slope family')
        self.o.pay();self.nodes,self.weights=mp.gauss_quadrature(14,'legendre')
        def D(x):return Disc(x,mp.mpf('1e-60')*max(1,abs(x)))
        for d,(A,B,C,DD) in enumerate(domains):
            self.o.pay();kappa=B*C-A*DD;assert kappa>0 and (A+B)/(C+DD)<=1
            width=min(F(1),max(F(0),A/C));E=t0 if A>=0 else t0-(q-t0)*A/B
            # Pay all original endpoint visits for the continuously wet region.
            for _,_,prior in self.context.raw:
                a,b,c,dd=prior[d]
                for x in (a/c,(a+b)/(c+dd)):
                    self.o.pay()
                    if width:assert x>=width
            if width:
                assert self.context.raw[0][0]==0
                self.o.pay();S0=sm*((ts-self.o.groups[0][0]['th0'])/(ts-tr))**alpha
                self.old.append(m(width)*4*(p1,p2)[d]/diam*H/M*S0)
            Lq=m(q-E);CE=m(C)+(m(E)-m(t0))/self.span*m(DD)
            thetaE=f['th0']+(m(E)-m(t0))*theta_slope
            Gamma2=1-(self.capacity0+self.capacity_slope*(m(E)-m(t0)))/H
            a=D(theta_slope)/(D(ts)-D(thetaE));c=-D(m(DD)/self.span)/D(CE);g=-D(self.capacity_slope)/(D(H)*D(Gamma2))
            if min(a.c-a.r,c.c-c.r,g.c-g.r,Gamma2)<=0:raise Unsupported('selected series signs')
            rho=mp.mpf('.75')/max(a.upper(),c.upper(),g.upper());z=Lq/rho
            if z>=1:raise Unsupported('series convergence radius')
            S_E=D(sm)*((D(ts)-D(thetaE))/(D(ts)-D(tr))).power(alpha)
            F_E=D(m(kappa))/(D(self.span)*D(CE)*D(CE))
            K=D(4*(p1,p2)[d]/diam*H/M)*D(Gamma2).power(mp.mpf('.5'))*S_E*F_E
            p=self._coefficients(a,c,g,alpha)
            norm=mp.sqrt(1+g.upper()*rho)*(1+a.upper()*rho)**alpha/(1-c.upper()*rho)**2
            norm*=1+mp.mpf('1e-35')
            tail_rate=K.upper()*mp.sqrt(Lq)*norm*z**(self.N+1)/(1-z)
            self.new.append(dict(E=m(E),Lq=Lq,a=a,c=c,g=g,rho=rho,K=K,p=p,tail_rate=tail_rate))
            self.proof.append(dict(domain=d+1,entry=str(m(E)),Lq=str(Lq),a=str(a.c),c=str(c.c),g=str(g.c),rho=str(rho),ratio=str(z),norm=str(norm),tail_rate_bound=str(tail_rate)))
        self.preparation_work=self.o.work;self.ready=True
    def _coefficients(self,a,c,g,alpha):
        b=[Disc(1),(2*c-alpha*a)/mp.mpf('1.5')];h=[Disc(1)]
        self.o.pay();self.o.pay()
        for n in range(1,self.N):
            self.o.pay();self.o.pay();self.o.pay()
            b.append(((n*(a+c)+2*c-alpha*a)/(n+mp.mpf('1.5')))*b[n]+a*c*(alpha-n-1)*n/((n+mp.mpf('.5'))*(n+mp.mpf('1.5')))*b[n-1])
        for n in range(self.N):
            self.o.pay();self.o.pay();h.append(h[n]*g*(mp.mpf('.5')-n)/(n+1))
        p=[]
        for n in range(self.N+1):
            total=Disc(0)
            for j in range(n+1):
                # Two coefficient accesses and one accumulated output write.
                for _ in range(3):self.o.pay()
                total=total+h[j]*b[n-j]
            p.append(total)
        return p
    def evaluate_delta(self,delta):
        if not self.ready:raise Unsupported('unprepared series')
        try:return self._evaluate_delta(delta)
        except (RuntimeError,Unsupported):
            self.ready=False;raise
    def _evaluate_delta(self,delta):
        self.o.pay();delta=mp.mpf(delta)
        if delta<0 or delta>self.q-self.t0:raise Unsupported('outside current group')
        if delta==0:return mp.mpf(0),mp.mpf(0)
        answer=Disc(0);tail=mp.mpf(0)
        for domain in self.new:
            self.o.pay();Lq=domain['Lq'];active=min(delta,Lq);z=active/Lq
            polynomial=Disc(0)
            for n,p in enumerate(domain['p']):
                self.o.pay();self.o.pay();k=n+mp.mpf('1.5')
                factor=1/k if z==1 else -mp.expm1(k*mp.log1p(-z))/(k*z)
                factor=Disc(factor,mp.mpf('1e-40')*abs(factor))
                polynomial=polynomial+p*Lq**n*factor
            answer=answer+domain['K']*active*mp.sqrt(Lq)*polynomial
            tail+=active*domain['tail_rate']
        # Unchanged old birth0 kernel, integrated directly over delta with
        # a separately bounded Gauss14 remainder. No absolute-time subtraction.
        for prefactor in self.old:
            self.o.pay();mid=self.q-delta/2;radius=delta*(4+mp.mpf(1)/4)/4
            if mid<=radius:raise Unsupported('old time contour')
            gamma2=1-(self.capacity0+self.capacity_slope*(mid-self.t0))/self.H
            if gamma2<=abs(self.capacity_slope)/self.H*radius:raise Unsupported('old Gamma contour')
            norm=mp.sqrt(abs(gamma2)+abs(self.capacity_slope)/self.H*radius)/(2*mp.sqrt(mid-radius))
            error=4*delta*abs(prefactor)*norm*mp.mpf(4)**(-28)/(1-mp.mpf(1)/4)
            value=mp.mpf(0)
            for x,w in zip(self.nodes,self.weights):
                self.o.pay();t=self.q-delta*(x+1)/2
                gamma=mp.sqrt(1-(self.capacity0+self.capacity_slope*(t-self.t0))/self.H)
                value+=w*gamma/(2*mp.sqrt(t))
            value*=prefactor*delta/2
            answer=answer+Disc(value,error+delta*mp.mpf('1e-35')*(1+abs(value)))
        allowance=answer.r+tail+delta*mp.mpf('1e-35')*(1+abs(answer.c))
        if allowance>mp.mpf(float(2e-15)):raise Unsupported('reference allowance')
        return answer.c,allowance
