"""One original activation, complete integrated continuation flux envelopes.

Clock derivatives bound the actual nonlinear common reference; the bounding
curves never become accepted physical history. Selected two-frame process only.
"""
import math
from audit_science03_active_reference_error import gauss
from science03_native_interval import I,D,decimal
from science03_integrated_release import root
from science03_coupled_path import WorkLimit


class ActiveContinuation:
    def __init__(self,owner,old,end,tick,time_order=16,age_order=12):
        self.owner,self.old,self.end,self.tick=owner,old,end,tick
        owner.validate(old,tick)
        if not math.isfinite(end) or not old.time<end<=1.3:raise ValueError('Active continuation time')
        self.tau=end-old.time;self.time_order=time_order;self.age_order=age_order
        c=owner.parent_owner.water.coefficients;o=owner.reference;b=old.epoch.births[0]
        self.a,self.ab=c[40:42];self.alpha=o.seed.alpha;self.normal=o.seed.range;self.smax=o.seed.smax
        self.gamma=o.gamma;self.E0=owner.parent_owner.E;self.factor=o.seed.calibration['factor']
        self.d0=.405-old.theta;self.z0=old.macro/.05;self.duration=b.end-b.begin
        self.width=b.right-b.left;self.speed=self.width/self.duration
        self.T0=old.epoch.reference;self.p=self.alpha+1.5;self.A=self.gamma*self.smax/self.normal**self.alpha
        self.points=[];self.M2=I(0);self.M2b=I(0);self.source_margin=I(0);self.Lold_lo=I(0);self.Lold_hi=I(0);self.held_end=I(self.T0)
        self.raw_first=I(0)
        for node,w in o.nodes:
            tick();v=(node+1)/2;vi=I(v);age=I(self.duration)*vi*vi
            coeff=I(self.width)*w*vi*self.gamma*self.smax*(I(self.d0)*(1-vi*vi)/self.normal)**decimal(self.alpha)/.95
            self.raw_first+=coeff*age**D('.5')
            self.Lold_lo+=coeff/(2*(age+self.tau)**D('.5'));self.Lold_hi+=coeff/(2*age**D('.5'))
            self.held_end+=coeff*self.tau/((age+self.tau)**D('.5')+age**D('.5'))
            self.points.append((self.width*w*v*self.gamma*self.smax*(self.d0*(1-v*v)/self.normal)**self.alpha/.95,self.duration*v*v))
            self.M2+=I(w)*vi*vi;self.M2b+=I(w)*vi*vi*(1-vi*vi)
            alpha=decimal(self.alpha)
            self.source_margin+=I(w)*vi**(2*alpha)*((I('1.5')+alpha)*vi*vi-alpha)
        self.proof=self.contract();self.rate_queries=0;self.age_queries=0;self.evaluations=[]

    def contract(self):
        tick=self.tick;d0=I(self.d0);tau=I(self.tau);duration=I(self.duration);alpha=decimal(self.alpha)
        a=I(self.a);ab=I(self.ab);A=I(self.gamma)*self.smax/I(self.normal)**alpha;F=I(.95);C=I(.05)
        E0=I(self.E0);factor=I(self.factor);z0=I(self.z0);dL=d0/2;dU=d0+tau*.0005/.95
        if not D('.5')<alpha<1 or min(a.lo,ab.lo,d0.lo,self.source_margin.lo)<=0:raise WorkLimit('Active source/constitutive premise')
        H=lambda d:d/(ab+a*d)
        Hmin=H(dL);Hmax=H(dU);qmax=(F*(dU-d0)+tau*(I(.05)+I(.001)*(I(-.5)+Hmax)))/C
        qmin=(-F*d0+tau*(I(.05)-I(.0005)))/C
        if qmin.lo<=0 or (z0+qmax).hi>=1 or Hmax.hi>=10:raise WorkLimit('Active continuation growing Ksat domain')
        delta=dU-d0
        if delta.lo<(d0/2).hi:raise WorkLimit('Active continuation absolute deficit bound')
        Lnew=I(self.gamma)/.95*qmax/tau**D('.5')*(I('1.5')*self.smax*(dU/self.normal)**alpha*self.M2+
            alpha*delta*self.smax/I(self.normal)**alpha*dL**(alpha-1)*self.M2b)
        Lmax=self.Lold_hi+Lnew;Tmax=I(self.T0)+tau*Lmax
        Emin=E0*(1-(1-factor)*(dU/self.normal)**alpha)
        meanH=H((d0+dL)/2);qlow=(F*(dL-d0)+tau*(I(.05)+I(.001)*(I(-.5)+meanH)))/C
        Tlow=self.held_end+I(self.gamma)/.95*qlow*tau**D('.5')*self.smax*(d0/self.normal)**alpha*self.M2
        gap=d0+Tlow
        tick();bulk=tau*E0*(z0*z0/2+z0*qlow/2+qlow*qlow/6+(z0+qlow)*meanH)
        potentials=A*I(self.old.epoch.inherited_level)*gap**alpha*tau/((duration+tau)**D('.5')+duration**D('.5'))
        potentials+=I(2)/3*I(self.speed)*A*gap**alpha*((duration+tau)**D('1.5')-duration**D('1.5')-tau**D('1.5'))
        potentials+=I(2)/3*qlow*A*gap**alpha*tau**D('.5')
        early=F*(dL-d0)+tau*I(.001)*(I(-.5)+meanH)+bulk+potentials
        tick();Gmax=(z0+qmax)**2/2+Hmax*(z0+qmax)
        slope=F-tau*E0*alpha*(1-factor)/I(self.normal)**alpha*dL**(alpha-1)*Gmax/2
        tick();new_margin=tau**D('.5')*Emin*Hmin-A*alpha*tau*Lmax*dL**(alpha-1)
        tick();old_margin=Emin*Hmin-A*alpha*(duration+tau)**D('.5')*dL**(alpha-1)*self.T0*I(self.p)/duration
        inherited=Emin*Hmin-A*(dU+Tmax)**alpha/(2*duration**D('.5'))
        tick();Cbound=alpha*(delta+tau*Lmax)/dL+E0*alpha*(1-factor)/I(self.normal)**alpha*dL**(alpha-1)*delta/Emin+delta/(ab*Hmin)
        outer_margin=I(25)-Cbound;late=Emin*Hmin-A*(dU+tau*Lmax)**alpha/(2*(tau*I('.02'))**D('.5'))
        if early.hi>=0 or min(slope.lo,new_margin.lo,old_margin.lo,inherited.lo,outer_margin.lo,late.lo)<=0:
            raise WorkLimit('Complete active continuation guard unresolved')
        self.lower,self.upper=float(dL.lo),float(dU.hi)
        return dict(domain=[str(dL.lo),str(dU.hi)],early_residual_upper=str(early.hi),residual_derivative_lower=str(slope.lo),
            source_time_margin=self.source_margin.record(),new_age_margin=new_margin.record(),old_age_margin=old_margin.record(),
            inherited_Darcy_margin=inherited.record(),outer_initial_margin=outer_margin.record(),late_old_Darcy_margin=late.record(),
            global_clock_derivative=[str(self.Lold_lo.lo),str(Lmax.hi)],old_raw_minus_published=(self.raw_first-self.T0).record())

    def basis(self,d,qoverride=None,order=16):
        samples=[];B=0.
        for x,w in gauss(order):
            self.tick();f=(x+1)/2;deficit=self.d0+(d-self.d0)*f;H=deficit/(self.ab+self.a*deficit)
            E=self.E0*(1-(1-self.factor)*(deficit/self.normal)**self.alpha)
            B+=w/2*.001*(-.5+H);samples.append((f,w,H,E))
        q=(.95*(d-self.d0)+self.tau*(.05+B))/.05;stock_width=q
        if qoverride is not None:q=qoverride
        J=0.
        for f,w,H,E in samples:
            self.tick();z=self.z0+q*f;J+=self.tau*w/2*E*(z*z/2+H*z)
        self.tick();dmin=I(min(self.d0,d));dmax=I(max(self.d0,d));delta=I(abs(d-self.d0));alpha=decimal(self.alpha)
        Lnew=I(self.gamma)/.95*I(q)/I(self.tau)**D('.5')*(I('1.5')*self.smax*(dmax/self.normal)**alpha*self.M2+
            alpha*delta*self.smax/I(self.normal)**alpha*dmin**(alpha-1)*self.M2b)
        return dict(d=d,q=q,stock_width=stock_width,Bbar=B,Jd=J,L=[float(self.Lold_lo.lo),float((self.Lold_hi+Lnew).hi)])

    def geometry(self,b,f):
        d=self.d0+(b['d']-self.d0)*f;H=d/(self.ab+self.a*d)
        E=self.E0*(1-(1-self.factor)*(d/self.normal)**self.alpha)
        return d,H,E

    def outer_ratio(self,b,L,f):
        self.tick();d,H,E=self.geometry(b,f)
        return math.log(self.A)+self.alpha*math.log(d+L*self.tau*f)-math.log(2*math.sqrt(self.tau))-.5*math.log(f)-math.log(E*(H+b['q']*f))

    def rate(self,b,L,f,old_active):
        self.tick();self.rate_queries+=1;d,H,E=self.geometry(b,f);elapsed=self.tau*f;q=b['q']
        def newG(u):
            self.tick();self.age_queries+=1;gap=d+L*self.tau*u*u
            return self.A*gap**self.alpha-2*math.sqrt(self.tau)*u*E*(H+q*u*u)
        hi=math.sqrt(f)
        if newG(hi)>0:cut=hi;mode='WHOLE_NEW_PHI'
        else:cut,_=root(newG,0.,hi,2e-17);mode='ONE_NEW_YOUNG_CUT'
        new=0.
        for node,w in gauss(self.age_order):new+=cut*w/2*max(newG(cut*(node+1)/2),0.)
        new*=q/math.sqrt(self.tau);old=0.;oldcut=math.sqrt(elapsed)
        if old_active:
            def oldG(u):
                self.tick();self.age_queries+=1
                born=min(1.,max(0.,(self.duration+elapsed-u*u)/self.duration))
                gap=d+self.T0+L*elapsed-self.T0*born**self.p
                return self.A*gap**self.alpha-2*u*E*(H+q*f+self.speed*(u*u-elapsed))
            lo=math.sqrt(elapsed);hi=math.sqrt(self.duration+elapsed)
            if oldG(lo)>0:
                oldcut,_=root(oldG,lo,hi,2e-17)
                for node,w in gauss(self.age_order):
                    u=(lo+oldcut)/2+(oldcut-lo)*node/2
                    old+=(oldcut-lo)*w/2*max(oldG(u),0.)
                old*=self.speed
        return old+new,dict(f=f,old_excess=old,new_excess=new,new_age_cut=cut,old_age_cut=oldcut,mode=mode)

    def full(self,d,qoverride=None):
        b=self.basis(d,qoverride);excess=[];records=[]
        for label,L in zip(('lower','upper'),b['L']):
            fc,_=root(lambda f:self.outer_ratio(b,L,f),2**-52,.02,2e-15)
            amount=0.;rows=[]
            for x,w in gauss(self.time_order):
                v=(x+1)/2;f=fc*v**4;weight=self.tau*w/2*4*fc*v**3
                rate,row=self.rate(b,L,f,True);amount+=weight*rate;rows.append(dict(panel=0,weight=weight,**row))
            ends=sorted(set([math.sqrt(fc),1.]+[x for x in (.1,.3) if math.sqrt(fc)<x<1.]))
            for panel,(left,right) in enumerate(zip(ends,ends[1:]),1):
                for x,w in gauss(self.time_order):
                    u=(left+right)/2+(right-left)*x/2;f=u*u;weight=self.tau*(right-left)*w*u
                    rate,row=self.rate(b,L,f,False);amount+=weight*rate;rows.append(dict(panel=panel,weight=weight,**row))
            excess.append(amount);records.append(dict(envelope=label,L=L,outer_contact_fraction=fc,rows=rows))
        if excess[0]>excess[1]:raise WorkLimit('Active continuation flux envelope order')
        J=[b['Jd']+v for v in excess];residual=[.95*(d-self.d0)+self.tau*b['Bbar']+j for j in J]
        info=dict(**b,excess_cm=excess,exchange_cm=J,residual_cm=residual,envelopes=records)
        self.evaluations.append(dict(d=d,residual_cm=residual,rate_queries=self.rate_queries,age_queries=self.age_queries))
        return info

    def actual_counter(self,d,q):
        value=self.T0
        for coefficient,age in self.points:
            self.tick();value+=coefficient*self.tau/(math.sqrt(age+self.tau)+math.sqrt(age))
        amount=0.
        for x,w in self.owner.reference.nodes:
            self.tick();v=(x+1)/2;birth_deficit=self.d0+(d-self.d0)*(1-v*v)
            amount+=w*v*v*self.smax*(birth_deficit/self.normal)**self.alpha
        return value+self.gamma/.95*q*math.sqrt(self.tau)*amount

    def solve(self,used):
        def darcy(d):
            b=self.basis(d);return -(.95*(d-self.d0)+self.tau*b['Bbar']+b['Jd'])
        d,_=root(darcy,self.lower,self.upper,2e-20)
        h=d*1e-4;slope=(-darcy(d+h)+darcy(d-h))/(2*h)
        if slope<=0:raise WorkLimit('Active Darcy predictor slope')
        initial=self.full(d);d-=sum(initial['residual_cm'])/(2*slope)
        if not self.lower<d<self.upper:raise WorkLimit('Active full correction outside proven domain')
        theta=.405-d;d=.405-theta;b=self.basis(d)
        macro=self.old.macro+.95*(d-self.d0)+self.tau*(.05+b['Bbar']);q=macro/.05-self.z0
        final=self.full(d,q)
        if max(map(abs,final['residual_cm']))>2e-15:raise WorkLimit('Original nonlinear continuation flux interval too wide or residual too large')
        T=self.actual_counter(d,q);self.tick();head=-d/(self.ab+self.a*d)
        native=self.owner.parent_owner.water.soil.evaluate(head)[0]
        if abs(native-theta)>2e-14:raise WorkLimit('Active native continuation retention differs')
        check=self.basis(d,q,24);bulk_difference=check['Jd']-final['Jd'];boundary_difference=self.tau*(check['Bbar']-final['Bbar'])
        if max(abs(bulk_difference),abs(boundary_difference))>2e-15:raise WorkLimit('Active bulk/boundary quadrature differs')
        matrix=.95*theta;B=self.tau*final['Bbar'];J=sum(final['exchange_cm'])/2
        rm=matrix-self.old.matrix-B-J;rw=macro-self.old.macro-.05*self.tau+J
        if max(abs(rm),abs(rw))>2e-14:raise WorkLimit('Separate active continuation water inventory')
        candidate=dict(time=self.end,head=head,theta=theta,matrix=matrix,macro=macro,
            boundary=self.old.boundary+B,inflow=self.old.inflow+.05*self.tau,exchange=self.old.exchange+J,
            activation_time=self.old.epoch.begin,active_reference=T,closed_reference=self.old.parent.closed.theory,
            source_frame=dict(begin=self.old.time,end=self.end,theta0=self.old.theta,theta1=theta,left=self.z0,right=macro/.05,
                reference0=self.T0,reference1=T,law='RETAINED_FINITE8_COMMON_NONLINEAR_ACTIVE_HISTORY'))
        return candidate,dict(work=used[0],proof=self.proof,initial=initial,flux=final,evaluations=self.evaluations,
            matrix_residual=rm,macro_residual=rw,bulk16_24_difference=bulk_difference,boundary16_24_difference=boundary_difference,
            native_geometry_width_correction=final['q']-final['stock_width'],actual_nonlinear_counter_reconstructed=True,
            numerical_candidate_only=True,active_native_followup_admitted=False)
