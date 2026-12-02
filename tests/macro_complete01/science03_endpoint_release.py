"""Selected common-endpoint BE activation; no native publication or adoption.

Original max contact and actual nonlinear first-activation clock are retained.
Only actual-water temporal quadrature changes from path-average to endpoint.
"""
import math
from audit_science03_active_reference_error import gauss
from science03_coupled_path import WorkLimit
from science03_integrated_release import root
from science03_native_interval import I,D,decimal
from science03_temporal_invariant import temporal_proof,check_head


class EndpointRelease:
    def __init__(self,parent,old,end,tick,age_order=24):
        parent.validate(old,tick)
        self.parent,self.old,self.end,self.tick=parent,old,end,tick
        self.o=parent.reference;self.age_order=age_order;self.tau=end-old.time;self.z0=old.macro/.05
        if not 0<self.tau<=1/1024:raise ValueError('Selected first activation endpoint horizon')
        self.a,self.ab=parent.water.coefficients[40:42]
        self.E0=parent.E;self.alpha=self.o.seed.alpha;self.normal=self.o.seed.range
        self.factor=self.o.seed.calibration['factor'];self.A=self.o.gamma*self.o.seed.smax/self.normal**self.alpha
        self.p=self.alpha+1.5;self.rate_queries=0;self.age_queries=0
        self.lower=self.tau*.0005/.95/64;self.upper=self.tau*.0005/.95
        self.proof=self.contract()

    def basis(self,d,qoverride=None):
        H=d/(self.ab+self.a*d);E=self.E0*(1-(1-self.factor)*(d/self.normal)**self.alpha)
        B=.001*(-.5+H);q=(.95*d+self.tau*(.05+B))/.05 if qoverride is None else qoverride
        moment=0.
        for x,w in self.o.nodes:
            self.tick();v=(x+1)/2;moment+=w*v*v*(1-v*v)**self.alpha
        K=self.A/.95*q*math.sqrt(self.tau)*d**self.alpha*moment
        return dict(d=d,H=H,E=E,B=B,q=q,K=K)

    def contract(self):
        lo=I(self.lower);hi=I(self.upper);tau=I(self.tau);alpha=decimal(self.alpha)
        a=I(self.a);ab=I(self.ab);E0=I(self.E0);factor=I(self.factor)
        H=lambda d:d/(ab+a*d)
        q=lambda d:(I(.95)*d+tau*(I(.05)+I(.001)*(I(-.5)+H(d))))/.05
        if min(lo.lo,a.lo,ab.lo,alpha,E0.lo)<=0 or not alpha<1 or H(hi).hi>=10:
            raise WorkLimit('Endpoint activation constitutive box')
        moment=I(0)
        for x,w in self.o.nodes:
            self.tick();v=I((x+1)/2);moment+=I(w)*v*v*(1-v*v)**alpha
        K=lambda d:I(self.A)/.95*q(d)*tau**D('.5')*d**alpha*moment
        G=lambda d:(I(self.z0)+q(d))**2/2+H(d)*(I(self.z0)+q(d))
        # Exclude [0,lo] using max(Phi,D)<=Phi+D, E<=E0, and
        # increasing d,H,q,K. This is a proof partition, not a physical gate.
        phi_upper=I(self.A)*(lo+K(lo))**alpha/tau**D('.5')*(I(self.z0)/2+q(lo))
        early=I(.95)*lo+tau*I(.001)*(I(-.5)+H(lo))+tau*(E0*G(lo)+phi_upper)
        # Phi, material measure, H andq increase with deficit. The only
        # negative exchange derivative is the E(d) factor on Darcy winners.
        derivative=I(.95)-tau*E0*alpha*(1-factor)/I(self.normal)**alpha*lo**(alpha-1)*G(hi)
        self.tick()
        if early.hi>=0 or derivative.lo<=0:raise WorkLimit('Endpoint complete low-box/monotonicity proof')
        return dict(deficit_box=[self.lower,self.upper],excluded_low_residual_upper=str(early.hi),
            residual_derivative_lower=str(derivative.lo),
            qualification='Frozen-real structural monotonicity bound; no full IEEE/quadrature/field proof')

    def flux(self,d,qoverride=None):
        self.tick();self.rate_queries+=1;b=self.basis(d,qoverride)
        H,E,q,K=(b[k] for k in ('H','E','q','K'));st=math.sqrt(self.tau)
        # A global derivative bound proves one young-contact cut.
        derivative=2*st*E*H-2*self.A*self.alpha*self.p*K*d**(self.alpha-1)
        if derivative<=0:raise WorkLimit('Endpoint young contact monotonicity unresolved')
        def G(u):
            self.tick();self.age_queries+=1
            born=1-u*u;gap=d+K*(1-born**self.p)
            return self.A*gap**self.alpha-2*st*u*E*(H+q*u*u)
        if G(1)>0:cut=1.;mode='WHOLE_NEW_PHI'
        else:cut,_=root(G,0.,1.,2e-17);mode='ONE_NEW_YOUNG_CUT'
        excess=0.
        for x,w in gauss(self.age_order):excess+=cut*w/2*max(G(cut*(x+1)/2),0.)
        excess*=q/st
        Phi=self.A*(d+K)**self.alpha/(2*st);top=Phi-E*(H+q)
        width=min(self.z0,max(0.,top/E));old_excess=top*width-E*width*width/2
        Jd=E*((self.z0+q)**2/2+H*(self.z0+q));J=Jd+old_excess+excess
        residual=.95*d+self.tau*(b['B']+J)
        return dict(**b,Darcy_rate=Jd,old_excess_rate=old_excess,new_excess_rate=excess,J=J,
            residual=residual,cut=cut,mode=mode,young_cut_derivative_lower=derivative)

    def solve(self,used):
        evaluations=[]
        def residual(d):
            f=self.flux(d);evaluations.append(dict(d=d,residual=f['residual']));return f['residual']
        assert residual(self.lower)<0<residual(self.upper)
        # Shared bracket routine takes a decreasing signed function.
        d,_=root(lambda value:-residual(value),self.lower,self.upper,2e-18)
        theta=.405-d;d=.405-theta;b=self.basis(d)
        macro=.05*(self.z0+b['q']);actual_q=macro/.05-self.z0;f=self.flux(d,actual_q)
        h=-d/(self.ab+self.a*d);M=.95*theta;B=self.tau*f['B'];J=self.tau*f['J']
        proof=temporal_proof(self.parent,self.old,self.end,self.tick);check_head(proof,h)
        self.tick();native_theta=self.parent.water.soil.evaluate(h)[0]
        mr=M-self.old.matrix-B-J;wr=macro-self.old.macro-.05*self.tau+J
        if abs(f['residual'])>2e-15 or max(abs(mr),abs(wr),abs(native_theta-theta))>2e-14:
            raise WorkLimit('Endpoint same-state root/native/water criteria')
        state=dict(time=self.end,head=h,theta=theta,matrix=M,macro=macro,boundary=self.old.boundary+B,
            inflow=self.old.inflow+.05*self.tau,exchange=self.old.exchange+J,active_reference=f['K'])
        return state,dict(flux=f,work=used[0],root_evaluations=evaluations,proof=self.proof,temporal_proof=proof,
            matrix_residual=mr,macro_residual=wr,native_theta_difference=native_theta-theta,
            numerical_candidate_only=True,native_publication_admitted=False,
            actual_first_nonlinear_clock='T(f)=K*f**(alpha+1.5),Tbirth=K*b**(alpha+1.5); physical event age is not reset')
