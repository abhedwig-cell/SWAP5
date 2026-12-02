"""Bounded multi-frame original-law continuation with whole-support guards.

Older active material is pruned only by a complete Darcy bound. The youngest
completed frame uses bounds on its actual past nonlinear birth clock; no
endpoint interpolation or physical activation/reference reset is introduced.
"""
import math
from audit_science03_active_reference_error import gauss
from science03_active_continuation import ActiveContinuation
from science03_flat_active_history import HistoryFrame
from science03_integrated_release import root
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit


class GeneralContinuation(ActiveContinuation):
    def __init__(self,owner,old,end,tick,time_order=24,age_order=16):
        self.owner,self.old,self.end,self.tick=owner,old,end,tick;owner.validate(old,tick)
        if not math.isfinite(end) or not old.time<end<=1.3:raise ValueError('General active continuation time')
        self.tau=end-old.time;self.time_order=time_order;self.age_order=age_order
        o=owner.reference;c=owner.parent_owner.water.coefficients;b=old.epoch.births[-1]
        self.a,self.ab=c[40:42];self.alpha=o.seed.alpha;self.normal=o.seed.range;self.smax=o.seed.smax
        self.gamma=o.gamma;self.E0=owner.parent_owner.E;self.factor=o.seed.calibration['factor']
        self.d0=.405-old.theta;self.z0=old.macro/.05;self.duration=b.end-b.begin;self.width=b.right-b.left
        self.speed=self.width/self.duration;self.T0=old.epoch.reference;self.A=self.gamma*self.smax/self.normal**self.alpha
        self.points=[];self.tables=[];self.M2=I(0);self.M2b=I(0);self.source_margin=I(0)
        self.Lold_lo=I(0);self.Lold_hi=I(0);self.raw_base=I(0);alpha=decimal(self.alpha)
        for frame in old.epoch.births:
            table=[];duration=frame.end-frame.begin;width=frame.right-frame.left;d0=.405-frame.theta0;d1=.405-frame.theta1
            for x,w in o.nodes:
                tick();v=(x+1)/2;vi=I(v);age_end=I(duration)*vi*vi
                deficit=I(d0)+(I(d1)-d0)*(1-vi*vi)
                coeff=I(width)*w*vi*self.gamma*self.smax*(deficit/self.normal)**alpha/.95
                age=I(old.time)-frame.end+age_end
                self.raw_base+=coeff*age**D('.5')
                self.Lold_lo+=coeff/(2*(age+self.tau)**D('.5'));self.Lold_hi+=coeff/(2*age**D('.5'))
                table.append((coeff,age_end))
            self.tables.append(table)
        for x,w in o.nodes:
            tick();v=I((x+1)/2);self.M2+=I(w)*v*v;self.M2b+=I(w)*v*v*(1-v*v)
            self.source_margin+=I(w)*v**(2*alpha)*((I('1.5')+alpha)*v*v-alpha)
        # Native endpoint rounding is exposed, not interpreted as physical
        # source memory. All flux increments use the common raw source law.
        self.base=I(min(self.raw_base.lo,decimal(self.T0)),max(self.raw_base.hi,decimal(self.T0)))
        self.held_end=self.base
        for frame,table in zip(old.epoch.births,self.tables):
            for coeff,age_end in table:
                tick();age=I(old.time)-frame.end+age_end
                self.held_end+=coeff*self.tau/((age+self.tau)**D('.5')+age**D('.5'))
        self.birth_L=self.birth_derivative_bounds();self.proof=self.contract()
        self.rate_queries=0;self.age_queries=0;self.evaluations=[]

    def birth_derivative_bounds(self):
        b=self.old.epoch.births[-1];alpha=decimal(self.alpha);lo=I(0);hi=I(0)
        if len(self.old.epoch.births)==1:
            K=I(0)
            for coefficient,age in self.tables[-1]:self.tick();K+=coefficient*age**D('.5')
            K=I(min(K.lo,decimal(self.T0)),max(K.hi,decimal(self.T0)))
            return (I(0),K*(alpha+D('1.5'))/self.duration)
        for frame,table in zip(self.old.epoch.births[:-1],self.tables[:-1]):
            for coefficient,age_end in table:
                self.tick();age=I(b.begin)-frame.end+age_end
                hi+=coefficient/(2*age**D('.5'));lo+=coefficient/(2*(age+self.duration)**D('.5'))
        d0=.405-b.theta0;d1=.405-b.theta1;dmin=I(min(d0,d1));dmax=I(max(d0,d1));delta=I(abs(d1-d0))
        if dmin.lo<=0:raise WorkLimit('Positive youngest-frame birth-deficit bound required')
        self.tick();hi+=I(self.gamma)/.95*I(self.width)/I(self.duration)**D('.5')*(
            I('1.5')*self.smax*(dmax/self.normal)**alpha*self.M2+
            alpha*delta*self.smax/I(self.normal)**alpha*dmin**(alpha-1)*self.M2b)
        return lo,hi

    def contract(self):
        tick=self.tick;d0=I(self.d0);tau=I(self.tau);alpha=decimal(self.alpha);a=I(self.a);ab=I(self.ab)
        F=I(.95);C=I(.05);E0=I(self.E0);factor=I(self.factor);A=I(self.gamma)*self.smax/I(self.normal)**alpha
        dL=d0/2;dU=d0+tau*.0005/.95;z0=I(self.z0);H=lambda d:d/(ab+a*d)
        if not D('.5')<alpha<1 or min(a.lo,ab.lo,d0.lo,self.source_margin.lo)<=0:raise WorkLimit('General active constitutive/source premise')
        Hmin=H(dL);Hmax=H(dU);qmax=(F*(dU-d0)+tau*(I(.05)+I(.001)*(I(-.5)+Hmax)))/C
        qmin=(-F*d0+tau*(I(.05)-I(.0005)))/C
        if qmin.lo<=0 or (z0+qmax).hi>=1 or Hmax.hi>=10:raise WorkLimit('General active growing rational domain')
        delta=I(max((d0/2).hi,(dU-d0).hi))
        Lnew=I(self.gamma)/.95*qmax/tau**D('.5')*(I('1.5')*self.smax*(dU/self.normal)**alpha*self.M2+
            alpha*delta*self.smax/I(self.normal)**alpha*dL**(alpha-1)*self.M2b)
        Lmax=self.Lold_hi+Lnew;Tmax=I(self.base.hi)+tau*Lmax
        Emin=E0*(1-(1-factor)*(dU/self.normal)**alpha)
        meanH=H((d0+dL)/2);qlow=(F*(dL-d0)+tau*(I(.05)+I(.001)*(I(-.5)+meanH)))/C
        Tlow=self.held_end+I(self.gamma)/.95*qlow*tau**D('.5')*self.smax*(d0/self.normal)**alpha*self.M2
        gap=d0+Tlow;activation_age=I(self.old.time)-self.old.epoch.begin
        potentials=A*self.old.epoch.inherited_level*gap**alpha*tau/((activation_age+tau)**D('.5')+activation_age**D('.5'))
        for frame in self.old.epoch.births:
            tick();low=I(0) if self.old.time==frame.end else I(self.old.time)-frame.end
            high=I(self.old.time)-frame.begin
            speed=(I(frame.right)-frame.left)/(I(frame.end)-frame.begin)
            potentials+=I(2)/3*speed*A*gap**alpha*((high+tau)**D('1.5')-high**D('1.5')-(low+tau)**D('1.5')+low**D('1.5'))
        potentials+=I(2)/3*qlow*A*gap**alpha*tau**D('.5')
        tick();bulk=tau*E0*(z0*z0/2+z0*qlow/2+qlow*qlow/6+(z0+qlow)*meanH)
        early=F*(dL-d0)+tau*I(.001)*(I(-.5)+meanH)+bulk+potentials
        tick();Gmax=(z0+qmax)**2/2+Hmax*(z0+qmax)
        slope=F-tau*E0*alpha*(1-factor)/I(self.normal)**alpha*dL**(alpha-1)*Gmax/2
        inherited=Emin*Hmin-A*(dU+Tmax)**alpha/(2*activation_age**D('.5'))
        older=[]
        for index,frame in enumerate(self.old.epoch.births[:-1]):
            tick();age=I(self.old.time)-frame.end
            margin=Emin*Hmin-A*(dU+Tmax)**alpha/(2*age**D('.5'))
            if margin.lo<=0:raise WorkLimit('Older complete active material is not wholly Darcy')
            older.append(dict(frame=index,minimum_age=str(age.lo),Darcy_margin=margin.record()))
        tick();new_margin=tau**D('.5')*Emin*Hmin-A*alpha*tau*Lmax*dL**(alpha-1)
        tick();old_margin=Emin*Hmin-A*alpha*(I(self.duration)+tau)**D('.5')*dL**(alpha-1)*self.birth_L[1]
        deep=Emin*Hmin-A*(dU+tau*Lmax+self.birth_L[1]*self.duration)**alpha/(2*I(self.duration)**D('.5'))
        tick();Cbound=alpha*(delta+tau*Lmax)/dL+E0*alpha*(1-factor)/I(self.normal)**alpha*dL**(alpha-1)*delta/Emin+delta/(ab*Hmin)
        # A proof partition is not a physical threshold. Retain the former
        # band where it proves both statements; otherwise choose an interior
        # point of the rigorously derived admissible interval.
        tick();band=I('.02')
        band_min=(A*(dU+tau*Lmax)**alpha/(2*Emin*Hmin))**2/tau
        band_max=1/(2*Cbound)
        outer_margin=1/(2*band)-Cbound
        late=Emin*Hmin-A*(dU+tau*Lmax)**alpha/(2*(tau*band)**D('.5'))
        if min(outer_margin.lo,late.lo)<=0 and band_min.hi<min(D(1),band_max.lo):
            band=I(float((band_min.hi+min(D(1),band_max.lo))/2))
            outer_margin=1/(2*band)-Cbound
            late=Emin*Hmin-A*(dU+tau*Lmax)**alpha/(2*(tau*band)**D('.5'))
        self.time_band=float(band.hi)
        if early.hi>=0 or min(slope.lo,inherited.lo,new_margin.lo,old_margin.lo,deep.lo,outer_margin.lo,late.lo)<=0:
            exc=WorkLimit('Complete general active root/contact guards unresolved')
            exc.guard_margins=dict(early=early.record(),slope=slope.record(),inherited=inherited.record(),
                new_age=new_margin.record(),old_age=old_margin.record(),deep=deep.record(),outer=outer_margin.record(),late=late.record())
            raise exc
        self.lower,self.upper=float(dL.lo),float(dU.hi)
        return dict(domain=[str(dL.lo),str(dU.hi)],early_residual_upper=str(early.hi),residual_derivative_lower=str(slope.lo),
            source_time_margin=self.source_margin.record(),inherited_Darcy_margin=inherited.record(),older_whole_Darcy=older,
            new_age_margin=new_margin.record(),youngest_old_age_margin=old_margin.record(),youngest_deep_Darcy_margin=deep.record(),
            outer_initial_margin=outer_margin.record(),late_old_Darcy_margin=late.record(),
            outer_time_band=self.time_band,admissible_proof_band=[str(band_min.hi),str(min(D(1),band_max.lo))],
            birth_clock_derivative=[str(self.birth_L[0].lo),str(self.birth_L[1].hi)],
            global_clock_derivative=[str(self.Lold_lo.lo),str(Lmax.hi)],raw_counter_minus_published=(self.raw_base-self.T0).record())

    def basis(self,*args,**kwargs):
        b=super().basis(*args,**kwargs)
        b['birth_L']=[float(self.birth_L[0].lo),float(self.birth_L[1].hi)]
        return b

    def rate_pair(self,b,L,Lbirth,f,old_active):
        self.tick();self.rate_queries+=1;d,H,E=self.geometry(b,f);elapsed=self.tau*f;q=b['q']
        def newG(u):
            self.tick();self.age_queries+=1
            return self.A*(d+L*self.tau*u*u)**self.alpha-2*math.sqrt(self.tau)*u*E*(H+q*u*u)
        hi=math.sqrt(f)
        if newG(hi)>0:cut=hi;mode='WHOLE_NEW_PHI'
        else:cut,_=root(newG,0.,hi,2e-17);mode='ONE_NEW_YOUNG_CUT'
        new=0.
        for x,w in gauss(self.age_order):new+=cut*w/2*max(newG(cut*(x+1)/2),0.)
        new*=q/math.sqrt(self.tau);old=0.;oldcut=math.sqrt(elapsed)
        if old_active:
            def oldG(u):
                self.tick();self.age_queries+=1
                age_past=max(0.,u*u-elapsed)
                gap=d+L*elapsed+Lbirth*age_past
                return self.A*gap**self.alpha-2*u*E*(H+q*f+self.speed*age_past)
            lo=math.sqrt(elapsed);hi=math.sqrt(self.duration+elapsed)
            if oldG(lo)>0:
                oldcut,_=root(oldG,lo,hi,2e-17)
                for x,w in gauss(self.age_order):
                    u=(lo+oldcut)/2+(oldcut-lo)*x/2
                    old+=(oldcut-lo)*w/2*max(oldG(u),0.)
                old*=self.speed
        return old+new,dict(f=f,old_excess=old,new_excess=new,new_age_cut=cut,old_age_cut=oldcut,mode=mode)

    def full(self,d,qoverride=None):
        b=self.basis(d,qoverride);excess=[];records=[]
        for label,L,Lbirth in zip(('lower','upper'),b['L'],b['birth_L']):
            fc,_=root(lambda f:self.outer_ratio(b,L,f),2**-52,self.time_band,2e-15);amount=0.;rows=[]
            for x,w in gauss(self.time_order):
                v=(x+1)/2;f=fc*v**4;weight=self.tau*w/2*4*fc*v**3
                rate,row=self.rate_pair(b,L,Lbirth,f,True);amount+=weight*rate;rows.append(dict(panel=0,weight=weight,**row))
            ends=sorted(set([math.sqrt(fc),1.]+[x for x in (.1,.3) if math.sqrt(fc)<x<1.]))
            for panel,(left,right) in enumerate(zip(ends,ends[1:]),1):
                for x,w in gauss(self.time_order):
                    u=(left+right)/2+(right-left)*x/2;f=u*u;weight=self.tau*(right-left)*w*u
                    rate,row=self.rate_pair(b,L,Lbirth,f,False);amount+=weight*rate;rows.append(dict(panel=panel,weight=weight,**row))
            excess.append(amount);records.append(dict(envelope=label,L=L,Lbirth=Lbirth,outer_contact_fraction=fc,rows=rows))
        if excess[0]>excess[1]:raise WorkLimit('General active derivative envelope order')
        J=[b['Jd']+x for x in excess];residual=[.95*(d-self.d0)+self.tau*b['Bbar']+x for x in J]
        info=dict(**b,excess_cm=excess,exchange_cm=J,residual_cm=residual,envelopes=records)
        self.evaluations.append(dict(d=d,residual_cm=residual,rate_queries=self.rate_queries,age_queries=self.age_queries))
        return info

    def actual_counter(self,d,q):
        theta=.405-d
        b=HistoryFrame(self.old.time,self.end,self.old.theta,theta,self.z0,self.z0+q,0.,0.)
        return self.owner.value(self.old.epoch.births+(b,),self.end,self.tick)
