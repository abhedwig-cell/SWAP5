"""Bounded common-endpoint max law on the actual flat nonlinear source history.

All pre-existing material is eliminated only by a whole-support Darcy proof.
The new young material uses derivative bounds on the actual common source,
not an affine replacement for its physical past birth clock.
"""
import math
from audit_science03_active_reference_error import gauss
from science03_coupled_path import WorkLimit
from science03_integrated_release import root
from science03_native_interval import I,D,decimal
from science03_temporal_invariant import temporal_proof,check_head


class EndpointContinuation:
    def __init__(self,owner,old,end,tick,age_order=24):
        owner.validate(old,tick);self.owner,self.old,self.end,self.tick=owner,old,end,tick
        self.parent=owner.parent_owner;self.o=owner.reference;self.age_order=age_order
        self.tau=end-old.time;self.d0=.405-old.theta;self.z0=old.macro/.05
        if not 0<self.tau<=1/1024:raise ValueError('Selected endpoint continuation horizon')
        self.a,self.ab=self.parent.water.coefficients[40:42]
        self.E0=self.parent.E;self.alpha=self.o.seed.alpha;self.normal=self.o.seed.range
        self.factor=self.o.seed.calibration['factor'];self.A=self.o.gamma*self.o.seed.smax/self.normal**self.alpha
        self.lower=self.d0/2;self.upper=self.d0+self.tau*.0005/.95
        self.held_end=I(0);self.Lold_lo=I(0);self.Lold_hi=I(0);self.M2=I(0);self.M2b=I(0)
        alpha=decimal(self.alpha)
        for frame in old.epoch.births:
            duration=frame.end-frame.begin;width=frame.right-frame.left;d0=.405-frame.theta0;d1=.405-frame.theta1
            for x,w in self.o.nodes:
                tick();v=I((x+1)/2);age=I(old.time)-frame.end+I(duration)*v*v
                deficit=I(d0)+(I(d1)-d0)*(1-v*v)
                coefficient=I(width)*w*v*self.o.gamma*self.o.seed.smax*(deficit/self.normal)**alpha/.95
                self.held_end+=coefficient*(age+self.tau)**D('.5')
                self.Lold_lo+=coefficient/(2*(age+self.tau)**D('.5'))
                self.Lold_hi+=coefficient/(2*age**D('.5'))
        for x,w in self.o.nodes:
            tick();v=I((x+1)/2);self.M2+=I(w)*v*v;self.M2b+=I(w)*v*v*(1-v*v)
        self.rate_queries=0;self.age_queries=0;self.proof=self.contract()

    def contract(self):
        tick=self.tick;lo=I(self.lower);hi=I(self.upper);d0=I(self.d0);tau=I(self.tau)
        alpha=decimal(self.alpha);a=I(self.a);ab=I(self.ab);E0=I(self.E0);factor=I(self.factor)
        H=lambda d:d/(ab+a*d)
        q=lambda d:(I(.95)*(d-d0)+tau*(I(.05)+I(.001)*(I(-.5)+H(d))))/.05
        qmin=(-I(.95)*d0+tau*(I(.05)-.0005))/.05
        if min(lo.lo,qmin.lo,a.lo,ab.lo,E0.lo,alpha)<=0 or not alpha<1 or H(hi).hi>=10:
            raise WorkLimit('Endpoint continuation positive growing constitutive box')
        # A partial source decreases in d only through its old-to-new deficit
        # slope. This margin proves its time derivative stays positive over
        # the complete admitted deficit box. Its derivative with respect to
        # endpoint deficit also increases in time; hence physical Phi grows
        # with endpoint deficit on this box.
        clock_margin=I('1.5')-alpha*(d0-lo)/lo
        dmax=I(max(d0.hi,hi.hi));delta=I(max((d0-lo).hi,(hi-d0).hi))
        new_upper=I(self.o.gamma)/.95*q(hi)/tau**D('.5')*(
            I('1.5')*self.o.seed.smax*(dmax/self.normal)**alpha*self.M2+
            alpha*delta*self.o.seed.smax/I(self.normal)**alpha*lo**(alpha-1)*self.M2b)
        Lmax=self.Lold_hi+new_upper
        Tmax=self.held_end+I(self.o.gamma)/.95*q(hi)*tau**D('.5')*self.o.seed.smax*(dmax/self.normal)**alpha*self.M2
        Efloor=E0*(1-(1-factor)*(hi/self.normal)**alpha);Dfloor=Efloor*H(lo)
        old_margin=Dfloor-I(self.A)*(hi+Tmax)**alpha/(2*tau**D('.5'))
        cut_margin=2*tau**D('.5')*Dfloor-2*I(self.A)*alpha*tau*Lmax*lo**(alpha-1)
        G=lambda d:(I(self.z0)+q(d))**2/2+H(d)*(I(self.z0)+q(d))
        derivative=I(.95)-tau*E0*alpha*(1-factor)/I(self.normal)**alpha*lo**(alpha-1)*G(hi)
        # Exclude0..lo by an upper bound on the complete unprojected flux.
        Tlowbox=self.held_end+I(self.o.gamma)/.95*q(lo)*tau**D('.5')*self.o.seed.smax*(d0/self.normal)**alpha*self.M2
        gap=lo+Tlowbox;elapsed=I(self.end)-self.old.epoch.begin
        measure=I(self.old.epoch.inherited_level)/(2*elapsed**D('.5'))
        for frame in self.old.epoch.births:
            tick();age=I(self.end)-frame.end;duration=I(frame.end)-frame.begin
            speed=(I(frame.right)-frame.left)/duration
            measure+=speed*((age+duration)**D('.5')-age**D('.5'))
        phi_upper=I(self.A)*gap**alpha*(measure+q(lo)/tau**D('.5'))
        early=I(.95)*(lo-d0)+tau*I(.001)*(I(-.5)+H(lo))+tau*(E0*G(lo)+phi_upper)
        tick()
        if early.hi>=0 or min(clock_margin.lo,old_margin.lo,cut_margin.lo,derivative.lo)<=0:
            e=WorkLimit('Endpoint complete source/contact/root certificate unresolved')
            e.guard_margins=dict(early=early.record(),clock=clock_margin.record(),old=old_margin.record(),cut=cut_margin.record(),derivative=derivative.record())
            raise e
        self.Llo=float(self.Lold_lo.lo);self.Lhi=float(Lmax.hi)
        return dict(deficit_box=[self.lower,self.upper],excluded_low_residual_upper=str(early.hi),
            residual_derivative_lower=str(derivative.lo),partial_clock_monotone_margin=clock_margin.record(),
            all_previous_material_Darcy_margin=old_margin.record(),new_cut_monotone_margin=cut_margin.record(),
            actual_clock_derivative_bounds=[str(self.Lold_lo.lo),str(Lmax.hi)],
            qualification='Frozen-real structural bounds; no full IEEE/quadrature/field proof')

    def flux(self,d,qoverride=None):
        self.tick();self.rate_queries+=1;H=d/(self.ab+self.a*d)
        E=self.E0*(1-(1-self.factor)*(d/self.normal)**self.alpha);B=.001*(-.5+H)
        q=(.95*(d-self.d0)+self.tau*(.05+B))/.05 if qoverride is None else qoverride
        Jd=E*((self.z0+q)**2/2+H*(self.z0+q));excess=[];cuts=[]
        for L in (self.Llo,self.Lhi):
            def G(u):
                self.tick();self.age_queries+=1
                return self.A*(d+L*self.tau*u*u)**self.alpha-2*math.sqrt(self.tau)*u*E*(H+q*u*u)
            if G(1)>0:cut=1.
            else:cut,_=root(G,0.,1.,2e-17)
            amount=0.
            for x,w in gauss(self.age_order):amount+=cut*w/2*max(G(cut*(x+1)/2),0.)
            excess.append(q/math.sqrt(self.tau)*amount);cuts.append(cut)
        if excess[0]>excess[1]:raise WorkLimit('Endpoint physical nonlinear source envelope order')
        J=[Jd+x for x in excess];residual=[.95*(d-self.d0)+self.tau*(B+x) for x in J]
        return dict(d=d,H=H,E=E,B=B,q=q,Darcy_rate=Jd,new_excess_rate=excess,J=J,
            residual=residual,cuts=cuts,clock_derivative=[self.Llo,self.Lhi])

    def solve(self,used):
        evaluations=[]
        def residual(d):
            f=self.flux(d);evaluations.append(dict(d=d,residual=f['residual']));return sum(f['residual'])/2
        if not residual(self.lower)<0<residual(self.upper):raise WorkLimit('Endpoint continuation physical root bracket')
        d,_=root(lambda value:-residual(value),self.lower,self.upper,2e-18)
        theta=.405-d;d=.405-theta;b=self.flux(d);macro=.05*(self.z0+b['q'])
        f=self.flux(d,macro/.05-self.z0);h=-d/(self.ab+self.a*d);M=.95*theta
        B=self.tau*f['B'];J=self.tau*sum(f['J'])/2
        proof=temporal_proof(self.parent,self.old.parent,self.end,self.tick,self.o.nodes);check_head(proof,h)
        self.tick();native=self.parent.water.soil.evaluate(h)[0]
        mr=M-self.old.matrix-B-J;wr=macro-self.old.macro-.05*self.tau+J
        if max(map(abs,f['residual']))>2e-15 or max(abs(mr),abs(wr),abs(native-theta))>2e-14:
            raise WorkLimit('Endpoint continuation same-state envelope/native/water criteria')
        state=dict(time=self.end,head=h,theta=theta,matrix=M,macro=macro,boundary=self.old.boundary+B,
            inflow=self.old.inflow+.05*self.tau,exchange=self.old.exchange+J)
        return state,dict(flux=f,work=used[0],root_evaluations=evaluations,proof=self.proof,temporal_proof=proof,
            matrix_residual=mr,macro_residual=wr,native_theta_difference=native-theta,
            actual_source='The accepted counter is reconstructed from all raw material; Lbounds enclose actual nonlinear birth history, never replace it.')
