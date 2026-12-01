"""Selected continuing water owner with complete nonlinear birth histories."""
import math
from types import SimpleNamespace
from science03_cut_aware_water import CutAwareWater,PHI2
from science03_committed_sources import CommittedSourceOwner
from science03_source_moments import SourceMoments
from science03_flux_kink_control import KinkControl
from science03_native_interval import I,V,D,decimal,Equations
from science03_coupled_path import WorkLimit


class ContinuingControl(KinkControl):
    def __init__(self,model,old,history,point,tick):
        self.model,self.owner,self.history,self.point,self.tick=model,model.reference,history,point,tick
        self.a=SimpleNamespace(time=old.time,theta=old.theta,matrix=old.matrix,reference=old.reference,
            level=old.macro/.05,cohorts=())
        self.dt=point.time-old.time;self.frame=history.future[-1]
        self.speed=(self.frame.right-self.frame.left)/self.dt
        self.quadrature=PHI2;self.narrow=False;self.bounded_cut=True;self.enclosures={}
        self.cache=model.source_cache
        self.gamma=self.owner.gamma;self.alpha=self.owner.seed.alpha;self.range=self.owner.seed.range;self.smax=self.owner.seed.smax
        if not .5<=self.alpha<=1:raise WorkLimit('Continuing shape alpha premise')
        L=self.cache.derivative_upper
        moment=sum((I(w)*I((x+1)/2)*I((x+1)/2) for x,w in self.owner.nodes),I(0))
        for frame in history.future[:-1]:
            duration=frame.end-frame.begin;speed=(frame.right-frame.left)/duration
            S0=self.smax*((.405-frame.theta0)/self.range)**self.alpha
            positive=I(1.5)-self.alpha*(I(frame.theta1)-frame.theta0)/(I(.405)-frame.theta1)
            if positive.lo<=0:raise WorkLimit('Past source time monotonicity unresolved')
            partial=I(1.5)*self.gamma/.95*speed*(I(duration)**D('.5'))*S0*moment
            completed=I(0)
            for dx,age,sorp in self.owner.frame_points(frame,tick):
                completed+=I(dx)*self.gamma*sorp/(2*I(.95)*(I(age)**D('.5')))
            L+=I(0,max(partial.hi,completed.hi))
        self.past_derivative_upper=L
        initial_s0=self.smax*((.405-old.theta)/self.range)**self.alpha
        L+=I(1.5)*self.gamma/.95*self.speed*(I(self.dt)**D('.5'))*initial_s0*moment
        positivity=I(1.5)-self.alpha*(I(point.theta)-old.theta)/(I(.405)-point.theta)
        decrease=I(.405-point.theta)-2*self.alpha*self.dt*L
        if positivity.lo<=0 or decrease.lo<=0:raise WorkLimit('Continuing current source shape unresolved')
        self.derivative_upper=L;self.old_bodies=[]
        self.premises=dict(theory_derivative_upper=L.record(),past_derivative_upper=self.past_derivative_upper.record(),
            new_theory_positive_derivative_margin=positivity.record(),new_Phi_decreasing_margin=decrease.record())

    def reference_enclosure(self,t):
        t=t if isinstance(t,I) else I(t);key=(t.lo,t.hi)
        if key not in self.enclosures:self.enclosures[key]=self.owner.enclosure(self.history,t,self.tick,self.cache)
        return self.enclosures[key]

    def time_event(self):
        a=self.a;dt=self.dt;c=self.model.coefficients
        eq=Equations(c,a.matrix,a.level,dt,.33)
        th=V(I(a.theta,self.point.theta));hh=-((c[24]/((th-c[0])*c[27]))**decimal(1/c[6])-1)**decimal(1/c[5])/c[3]
        self.tick();_,kk=eq.curves(hh,'DRY')
        E=.12*kk*(1-(1-self.owner.seed.calibration['factor'])*((.405-th)/self.range)**decimal(self.alpha))
        minimum=(E*(-hh+self.speed*V(I(0,dt)))).v.lo
        guards=[];youngest=0
        for kind,b in [('prefix',b) for b in self.history.anchor.cohorts]+[('future',f) for f in self.history.future[:-1]]:
            self.tick();all_darcy=True;shape=None
            if kind=='future':
                shape=I(.405-self.point.theta)-2*self.alpha*(self.point.time-b.begin)*self.past_derivative_upper
                if shape.lo<=0:raise WorkLimit('Nonlinear old birth-reference shape unresolved')
            for x in (b.left,b.right):
                self.tick();born=b.born(x)
                Tb=(b.reference0+(b.reference1-b.reference0)*b.fraction(x)) if kind=='prefix' else self.reference(born)
                if born==a.time:
                    if abs(Tb-a.reference)>2e-15:raise WorkLimit('Old-front reference differs')
                    youngest+=1;all_darcy=False;continue
                age=I(a.time)-born
                gap=I(.405-a.theta)+a.reference+self.derivative_upper*dt-Tb
                phi=I(self.gamma)*self.smax*(gap/self.range)**decimal(self.alpha)/(2*(age**D('.5')))
                if phi.hi>=minimum:raise WorkLimit('Additional continuing old endpoint event unresolved')
                guards.append(dict(kind=kind,birth=born,phi_upper=str(phi.hi),Darcy_lower=str(minimum)))
            self.old_bodies.append((kind,b,all_darcy))
        if youngest!=1:raise WorkLimit('Continuing youngest material frontier differs')
        event=super().time_event()
        event['other_old_endpoints_always_Darcy']=guards
        event['nonlinear_past_reference']=True
        return event

    def old_cut(self,b,t,theta,h,E,z,low,high):
        speed=(b.right-b.left)/(b.end-b.begin);D0=z-h-b.left-speed*(t-b.begin)
        d=I(.405)-theta;T=self.reference_enclosure(I(t));Tbegin=self.reference_enclosure(I(b.begin))
        C0=I(self.gamma)*self.smax*(d/self.range)**decimal(self.alpha)/2
        C1=I(self.gamma)*self.smax*((d+T-Tbegin)/self.range)**decimal(self.alpha)/2
        lo=max(low,math.nextafter(float((C0/(I(E)*(D0+speed*high*high))).lo),-math.inf))
        hi=min(high,math.nextafter(float((C1/(I(E)*(D0+speed*low*low))).hi),math.inf))
        if not lo<hi:raise WorkLimit('Old nonlinear cutoff bracket')
        mid=(lo+hi)/2;u=I(mid)
        Tb=self.reference_enclosure(I(t)-u*u);gap=I(.405)+T-Tb-theta
        value=I(self.gamma)*self.smax*(gap/self.range)**decimal(self.alpha)/2-u*E*(D0+speed*u*u)
        derivative_low=-I(E)*(D0+3*I(speed)*hi*hi)
        positive=I(self.gamma)*self.smax*self.alpha/self.range*(d/self.range)**decimal(self.alpha-1)*hi*self.past_derivative_upper
        derivative_high=positive-I(E)*(D0+3*I(speed)*lo*lo)
        derivative=I(derivative_low.lo,derivative_high.hi)
        if derivative.hi>=0:raise WorkLimit('Old nonlinear cutoff derivative')
        root=I(mid)-value/derivative;root=I(max(root.lo,decimal(lo)),min(root.hi,decimal(hi)))
        cut=float((root.lo+root.hi)/2);radius=max(abs(decimal(cut)-root.lo),abs(root.hi-decimal(cut)))
        error=I(speed)*max(abs(derivative.lo),abs(derivative.hi))*I(radius)*radius
        if (error*self.dt).hi>decimal(math.ulp(self.a.matrix)):raise WorkLimit('Old nonlinear cutoff integral error')
        return cut,dict(root=root.record(),flux_error_upper=str(error.hi),whole_step_error_upper=str((error*self.dt).hi))

    def rate(self,t):
        a=self.a;age=t-a.time;fraction=age/self.dt;theta=a.theta+(self.point.theta-a.theta)*fraction
        h,k=self.model.inverse(theta,self.tick)
        E=.12*k*(1-(1-self.owner.seed.calibration['factor'])*((.405-theta)/self.range)**self.alpha)
        z=a.level+self.speed*age;T=self.reference(t);old_flux=0.;old_rows=[]
        for kind,b,all_darcy in self.old_bodies:
            self.tick()
            if all_darcy:
                darcy=E*((z-h)*(b.right-b.left)-(b.right*b.right-b.left*b.left)/2)
                old_flux+=darcy;old_rows.append(dict(kind='DARCY',phi=0.,darcy=darcy));continue
            if kind!='future':raise WorkLimit('Unqualified active old-prefix wall')
            speed=(b.right-b.left)/(b.end-b.begin);low=math.sqrt(t-b.end);high=math.sqrt(t-b.begin)
            def at(u):
                birth=b.end if u==low else (b.begin if u==high else max(b.begin,min(b.end,t-u*u)))
                return birth,b.left+speed*(birth-b.begin)
            def difference(u):
                self.tick();birth,x=at(u);gap=.405+T-self.reference(birth)-theta
                return self.gamma*self.smax*(gap/self.range)**self.alpha/2-u*E*(z-h-x)
            witness=None
            if difference(low)<=0:cut=low;mode='DARCY'
            elif difference(high)>=0:cut=high;mode='PHI'
            else:cut,witness=self.old_cut(b,t,theta,h,E,z,low,high);mode='CROSSOVER'
            _,xcut=at(cut);phi=0.;half=(cut-low)/2
            if half:
                for node,w in self.quadrature:
                    self.tick();u=low+half*(1+node);birth,_=at(u)
                    gap=.405+T-self.reference(birth)-theta
                    phi+=half*w*self.gamma*speed*self.smax*(gap/self.range)**self.alpha
            darcy=E*((z-h)*(xcut-b.left)-(xcut*xcut-b.left*b.left)/2)
            old_flux+=phi+darcy;old_rows.append(dict(kind=mode,phi=phi,darcy=darcy,cut_certificate=witness))
        # Current new wall uses the unchanged first-step implementation.
        maximum=math.sqrt(age);gap=.405+T-self.reference(a.time)-theta
        endpoint=self.gamma*self.smax*(gap/self.range)**self.alpha/2-maximum*E*(-h+self.speed*age)
        witness=None
        if endpoint>=0:cut=maximum;mode='PHI';iterations=0
        else:cut,witness=self.enclosed_cut(t,theta,h,E,age);mode='CROSSOVER';iterations=1
        phi=0.
        for node,w in self.quadrature:
            self.tick();u=cut*(node+1)/2;gap=.405+T-self.reference(t-u*u)-theta
            phi+=cut*w/2*self.gamma*self.speed*self.smax*(gap/self.range)**self.alpha
        darcy=E*self.speed*(-h*(age-cut*cut)+self.speed*(age*age-cut**4)/2)
        return dict(time=t,head=h,theta=theta,reference=T,flux=old_flux+phi+darcy,old=old_rows,
            whole_wall_darcy=E*(z*z/2-h*z),
            new=dict(kind=mode,cut_age=cut*cut,iterations=iterations,phi=phi,darcy=darcy,cut_certificate=witness),boundary=.001*(.5-h))


class ContinuingWater(CutAwareWater):
    tag=b'S3W00002'
    reference_type=CommittedSourceOwner

    def identity(self):
        value=super().identity();value['law']='CONTINUING_STATIC_GROWING_CUT_AWARE_WATER_V1'
        value['admission']='Selected static/growing unsaturated source-history continuation; no phase/full-profile admission'
        value['old_source_preparation']='12binomial moments for age>=8maximum_elapsed; explicit young nodes; uniform13thterm remainder'
        return value

    def prepare_step(self,old,end,tick):
        self.source_cache=SourceMoments(self.reference,old.history,end,tick) if old.history.future else None

    def make_control(self,old,history,point,tick):
        if not old.history.future:return super().make_control(old,history,point,tick)
        return ContinuingControl(self,old,history,point,tick)

    def advance(self,old,end,policy=None):
        from science03_coupled_path import Policy
        try:
            state,info=super().advance(old,end,Policy() if policy is None else policy)
            info['source_preparation']=self.source_cache.record() if self.source_cache is not None else dict(method='Literal first-step source rule')
            return state,info
        finally:self.source_cache=None
