"""Selected unsaturated continuation through the native retention seam.

Same material history and stock ledger. No saturated-contact phase admission.
"""
from science03_prepared_history import PreparedHistoryWater
from science03_memoized_continuation import MemoizedControl
from science03_piecewise_hydraulics import PiecewiseHydraulics
from science03_flux_kink_control import KinkControl,ridders
from science03_native_interval import I,V,D,decimal
from science03_common_contact import GAUSS
from science03_coupled_path import WorkLimit
from science03_cut_aware_water import PHI2
from types import SimpleNamespace
import math


class PiecewiseControl(MemoizedControl):
    def __init__(self,model,old,history,point,tick):
        self.model,self.owner,self.history,self.point,self.tick=model,model.reference,history,point,tick
        self.a=SimpleNamespace(time=old.time,theta=old.theta,matrix=old.matrix,reference=old.reference,
            level=old.macro/.05,cohorts=())
        self.dt=point.time-old.time;self.frame=history.future[-1]
        self.speed=(self.frame.right-self.frame.left)/self.dt
        self.quadrature=PHI2;self.narrow=False;self.bounded_cut=True;self.enclosures={}
        self.cache=model.source_cache;self.reference_values={};self.reference_hits=0
        self.gamma=self.owner.gamma;self.alpha=self.owner.seed.alpha;self.range=self.owner.seed.range;self.smax=self.owner.seed.smax
        positivity=model.source_time_margin(tick)
        if positivity.lo<=0:raise WorkLimit('Piecewise weighted source time derivative')
        moment=sum((I(w)*I((x+1)/2)*I((x+1)/2) for x,w in self.owner.nodes),I(0))
        initial_s0=self.smax*((.405-old.theta)/self.range)**self.alpha
        L=self.cache.whole.derivative_at_origin+I(1.5)*self.gamma/.95*self.speed*(I(self.dt)**D('.5'))*initial_s0*moment
        self.derivative_upper=L
        # T_B is needed only on the youngest prior frame. Bound its clock
        # derivative on that actual birth interval, not from the remote anchor.
        prior=old.history.future[-1];begin=prior.begin;past=I(0)
        for dx,age,S0 in self.owner.source_points(history.anchor,tick):
            past+=I(dx)*self.gamma*S0/(2*I(.95)*((I(begin)-history.anchor.time+age)**D('.5')))
        for b in old.history.future[:-1]:
            for dx,age,S0 in self.owner.frame_points(b,tick):
                past+=I(dx)*self.gamma*S0/(2*I(.95)*((I(begin)-b.end+age)**D('.5')))
        duration=prior.end-prior.begin;speed=(prior.right-prior.left)/duration
        S0=self.smax*((.405-prior.theta0)/self.range)**self.alpha
        past+=I(1.5)*self.gamma/.95*speed*(I(duration)**D('.5'))*S0*moment
        self.past_derivative_upper=past
        decrease=I(.405-point.theta)-2*self.alpha*self.dt*L
        if decrease.lo<=0:raise WorkLimit('Piecewise current Phi-age shape unresolved')
        self.old_bodies=[]
        self.premises=dict(theory_derivative_upper=L.record(),past_derivative_upper=past.record(),
            weighted_source_positive_time_margin=positivity.record(),new_Phi_decreasing_margin=decrease.record(),
            past_derivative_interval=[prior.begin,prior.end])

    def head_from_theta(self,theta):return self.model.hydraulics.inverse_dual(theta,self.tick)
    def curves_at_head(self,h):return self.model.hydraulics.curves(h,self.tick)

    def time_event(self):
        a=self.a;dt=self.dt
        h=self.head_from_theta(V(I(a.theta,self.point.theta)))
        _,k=self.curves_at_head(h)
        E=.12*k*(1-(1-self.owner.seed.calibration['factor'])*((.405-V(I(a.theta,self.point.theta)))/self.range)**decimal(self.alpha))
        minimum=(E*(-h+self.speed*V(I(0,dt)))).v.lo
        T0=self.reference_enclosure(I(a.time));guards=[];youngest=0;self.old_bodies=[]
        for kind,b in [('prefix',b) for b in self.history.anchor.cohorts]+[('future',f) for f in self.history.future[:-1]]:
            self.tick();latest=b.born(b.right);earliest=b.born(b.left)
            if latest<a.time:
                # Uniform bound for the whole old wall: no endpoint-only or
                # unneeded old-Phi derivative premise for an all-Darcy frame.
                if kind=='prefix':
                    x=b.fraction(b.left);y=b.fraction(b.right)
                    if b.reference1<b.reference0:raise WorkLimit('Old prefix counter not monotone')
                    Tb=I(b.reference0)+(b.reference1-b.reference0)*I(x,y)
                else:
                    Tb0=self.reference_enclosure(I(earliest));Tb1=self.reference_enclosure(I(latest))
                    Tb=I(Tb0.lo,Tb1.hi)
                age=I(a.time)-latest
                gap=I(.405-a.theta)+T0+self.derivative_upper*dt-Tb
                phi=I(self.gamma)*self.smax*(gap/self.range)**decimal(self.alpha)/(2*(age**D('.5')))
                if phi.hi>=minimum:raise WorkLimit('Piecewise whole old-frame Darcy bound unresolved')
                self.old_bodies.append((kind,b,True))
                guards.append(dict(kind=kind,earliest_birth=earliest,latest_birth=latest,
                    whole_frame_phi_upper=str(phi.hi),Darcy_lower=str(minimum)))
            else:
                if kind!='future' or latest!=a.time:raise WorkLimit('Piecewise youngest material frontier differs')
                shape=I(.405-self.point.theta)-2*self.alpha*(self.point.time-b.begin)*self.past_derivative_upper
                if shape.lo<=0:raise WorkLimit('Piecewise active old birth-reference shape unresolved')
                Tb=self.reference(latest)
                if abs(Tb-a.reference)>2e-15:raise WorkLimit('Piecewise old-front counter differs')
                youngest+=1;self.old_bodies.append((kind,b,False))
                guards.append(dict(kind=kind,active_front=True,shape=shape.record()))
        if youngest!=1:raise WorkLimit('Piecewise youngest frontier count')
        # Proxy cohorts=() deliberately bypasses original linear-prefix-only
        # guards. Complete old support was bounded above, not discarded.
        event=self.piecewise_event()
        event['other_old_endpoints_always_Darcy']=guards
        event['old_support_proof']='Uniform whole-frame bound for completed old frames; active youngest nonlinear birth-reference shape retained'
        event['constitutive']='Qualified piecewise DRY/rational retention and separate K cap'
        return event

    def piecewise_event(self):
        a=self.a;dt=self.dt;upper=math.sqrt(dt);derivatives=[]
        slope=I(self.point.theta-a.theta)/dt-self.derivative_upper
        if slope.lo<=0:raise WorkLimit('Piecewise event scaled Phi time slope')
        for i in range(8):
            u=V(I(upper*i/8,upper*(i+1)/8),1)
            theta=a.theta+(self.point.theta-a.theta)/dt*u*u
            h=self.head_from_theta(theta);_,K=self.curves_at_head(h)
            factor=1-(1-self.owner.seed.calibration['factor'])*((.405-theta)/self.range)**decimal(self.alpha)
            interface=.12*K*factor*(-h+self.speed*u*u)
            derivative=interface.v+u.v*interface.d
            derivatives.append(dict(u=u.v.record(),u_times_Darcy_derivative=derivative.record()))
            if derivative.lo<=0:raise WorkLimit('Piecewise event product derivative box unresolved')
        initial=I(self.gamma)*self.smax*(I(.405-a.theta)/self.range)**decimal(self.alpha)/2
        end_h=self.head_from_theta(V(I(self.point.theta)));_,end_K=self.curves_at_head(end_h)
        end_E=.12*end_K*(1-(1-self.owner.seed.calibration['factor'])*((.405-self.point.theta)/self.range)**self.alpha)
        end_gap=I(.405-self.point.theta)+self.reference_enclosure(I(self.point.time))-a.reference
        end_upper=I(self.gamma)*self.smax*(end_gap/self.range)**decimal(self.alpha)/2-I(upper)*end_E.v*(-end_h.v+self.speed*dt)
        if initial.lo<=0 or end_upper.hi>=0:raise WorkLimit('Piecewise event endpoint signs')
        def function(value):
            self.tick()
            if value==0:return self.gamma*self.smax*((.405-a.theta)/self.range)**self.alpha/2
            tau=dt if value==upper else value*value
            t=self.point.time if value==upper else a.time+tau
            theta=a.theta+(self.point.theta-a.theta)*tau/dt
            h,k=self.model.inverse(theta,self.tick)
            E=.12*k*(1-(1-self.owner.seed.calibration['factor'])*((.405-theta)/self.range)**self.alpha)
            gap=.405-theta+self.reference(t)-a.reference
            return self.gamma*self.smax*(gap/self.range)**self.alpha/2-value*E*(-h+self.speed*tau)
        root,iterations=ridders(function,0.,upper)
        return dict(status='EXACTLY_ONE_SELECTED_INTERFACE_FLUX_TIME_EVENT',time=a.time+root*root,
            elapsed=root*root,iterations=iterations,initial_scaled_gap=initial.record(),end_scaled_gap_upper=end_upper.record(),
            gap_decreases_margin=slope.record(),u_times_Darcy_positive_derivative_boxes=derivatives,
            geometry='Interface Darcy E*(-h+birth_speed*tau); piecewise retention/K branch union retained.',
            scope='Frozen-real source/shape/branch proof and numerical event; no formal IEEE or quadrature enclosure')


class PiecewiseWater(PreparedHistoryWater):
    tag=b'S3W00004'

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.hydraulics=PiecewiseHydraulics(self.soil)

    def identity(self):
        value=super().identity();value['constitutive_composition']='QUALIFIED_FACTORED_NATIVE_PIECEWISE_UNSATURATED_V1'
        value['structural_pressure_boxes']=8
        return value

    def inverse(self,theta,tick):return self.hydraulics.inverse(theta,tick)

    def source_time_margin(self,tick):
        alpha=self.reference.seed.alpha
        if not .5<=alpha<=1:raise WorkLimit('Piecewise weighted source alpha premise')
        value=I(0)
        for node,w in self.reference.nodes:
            tick();v=I((node+1)/2);q=1-v*v
            value+=I(w)*v*v*(1-q)**decimal(alpha-1)*(I(1.5)-(I(1.5)+alpha)*q)
        return value

    def make_control(self,old,history,point,tick):
        if not old.history.future:raise WorkLimit('Piecewise composition requires selected complete native prefix')
        return PiecewiseControl(self,old,history,point,tick)

    def basis_derivative(self,old,end,head,tick):
        dt=end-old.time;theta,_=self.hydraulics.curves(V(I(head),1),tick);B=V(0);samples=[]
        for node,w in GAUSS:
            f=(node+1)/2;th=old.theta+(theta-old.theta)*f
            h=self.hydraulics.inverse_dual(th,tick);_,k=self.hydraulics.curves(h,tick)
            B+=dt*w/2*.001*(.5-h);samples.append((f,w,h,k,th))
        z=(old.macro+old.matrix-.95*theta+.05*dt+B)/.05;J=V(0)
        for f,w,h,k,th in samples:
            tick();zz=old.macro/.05+(z-old.macro/.05)*f
            E=.12*k*(1-(1-self.reference.seed.calibration['factor'])*((.405-th)/self.reference.seed.range)**decimal(self.reference.seed.alpha))
            J+=dt*w/2*E*(zz*zz/2-h*zz)
        return (.95*theta-old.matrix-B-J).d

    def structure(self,old,end,tick):
        dt=end-old.time;alpha=self.reference.seed.alpha
        if not .5<=alpha<=1:raise WorkLimit('Piecewise structural Phi alpha premise')
        maximum=I(old.theta)+I(dt)*(I(.05)+I(.001)*(I(.5)-old.head))/.95
        if maximum.hi>=decimal(.405):raise WorkLimit('Piecewise structural domain reaches saturated phase')
        upper=self.hydraulics.inverse_dual(V(I(maximum.hi)),tick).v.hi
        # For r=delta_theta*t/(d0*dt) in[0,1], each weighted-source
        # derivative factor f=(1-q*r)^(alpha-1)*(1.5-(1.5+alpha)*q*r)
        # decreases with r: f'=-q*alpha*(1-q*r)^(alpha-2)*
        # (2.5-(1.5+alpha)*q*r)<=0 for0<alpha<=1. Bound the SUM at
        # r=1, rather than requiring every individual bracket positive.
        positivity=self.source_time_margin(tick)
        if positivity.lo<=0:raise WorkLimit('Piecewise source time derivative premise')
        zmax=(I(old.macro)+dt*(I(.05)+I(.001)*(I(.5)-old.head)))/.05
        G=zmax*zmax/2-old.head*zmax;boxes=[]
        lo=decimal(old.head)
        for i in range(8):
            left=lo+(upper-lo)*i/8;right=lo+(upper-lo)*(i+1)/8
            theta,_=self.hydraulics.curves(V(I(left,right),1),tick)
            path_theta=V(I(old.theta,theta.v.hi),I(0,theta.d.hi))
            h=self.hydraulics.inverse_dual(path_theta,tick);_,k=self.hydraulics.curves(h,tick)
            E=.12*k*(1-(1-self.reference.seed.calibration['factor'])*((.405-path_theta)/self.reference.seed.range)**decimal(alpha))
            lower=.95*theta.d-I(dt)*I(max(0,E.d.hi))*G
            boxes.append(dict(head=[str(left),str(right)],derivative_lower=lower.record()))
            if lower.lo<=0:raise WorkLimit('Piecewise continuous full-flux derivative unresolved')
        return dict(status='POSITIVE_PIECEWISE_CONTINUOUS_FULL_FLUX_PRESSURE_DERIVATIVE_BOUND',boxes=boxes,
            new_reference_time_positive_margin=positivity.record(),
            scope='Intended continuous unsaturated source law; frozen-real branch bounds. Rounded seams and all-quadrature/IEEE exact root count not certified.'),float(upper)
