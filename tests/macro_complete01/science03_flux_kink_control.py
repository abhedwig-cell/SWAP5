"""Selected old/new wall Phi-Darcy splitting at fixed physical paths.

Shape premises use outward frozen coefficients. Root/quadrature values remain
numerical diagnostics, not a fully bounded continuous-flux water acceptance.
"""
import math
from science03_native_interval import I,V,decimal,D,Equations
from science03_coupled_path import WorkLimit


def ridders(function,lo,hi):
    fl=function(lo);fh=function(hi)
    if not fl>0>fh:raise WorkLimit('Flux crossover bracket unavailable')
    for iteration in range(64):
        mid=(lo+hi)/2;fm=function(mid)
        if abs(fm)<=2e-15:return mid,iteration+1
        q=fm*fm-fl*fh
        if q<=0:raise WorkLimit('Flux crossover Ridders square')
        trial=mid+(mid-lo)*fm/math.sqrt(q) # fl>fh
        if not lo<trial<hi:raise WorkLimit('Flux crossover Ridders bracket')
        ft=function(trial)
        if abs(ft)<=2e-15:return trial,iteration+1
        if fm*ft<0:
            if mid<trial:lo,fl,hi,fh=mid,fm,trial,ft
            else:lo,fl,hi,fh=trial,ft,mid,fm
        elif fl*ft<0:hi,fh=trial,ft
        else:lo,fl=trial,ft
        if hi-lo<=8*math.ulp((lo+hi)/2):return (lo+hi)/2,iteration+1
    raise WorkLimit('Flux crossover numerical iteration cap')


class KinkControl:
    def __init__(self,model,history,point,tick,quadrature,narrow=False,bounded_cut=False):
        self.model,self.owner,self.history,self.point,self.tick=model,model.reference,history,point,tick
        self.a=history.anchor;self.dt=point.time-self.a.time
        self.frame=history.future[0]
        self.speed=(self.frame.right-self.frame.left)/self.dt
        self.quadrature=quadrature
        self.narrow=narrow
        self.bounded_cut=bounded_cut;self.enclosures={}
        self.cache=self.owner.prepare(history,tick)
        self.gamma=self.owner.gamma;self.alpha=self.owner.seed.alpha;self.range=self.owner.seed.range;self.smax=self.owner.seed.smax
        if self.alpha<.5:raise WorkLimit('Selected old-wall shape requires alpha>=.5')
        L=I(0)
        for dx,age,S0 in self.cache.points:
            tick();L+=I(dx)*self.gamma*S0/(2*I(.95)*(I(age)**D('.5')))
        initial_s0=self.smax*((.405-self.a.theta)/self.range)**self.alpha
        moment=sum((I(w)*I((x+1)/2)*I((x+1)/2) for x,w in self.owner.nodes),I(0))
        L+=I(1.5)*self.gamma/.95*self.speed*(I(self.dt)**D('.5'))*initial_s0*moment
        positivity=I(1.5)-I(self.alpha)*I(point.theta-self.a.theta)/I(.405-point.theta)
        decrease=I(.405-point.theta)-2*I(self.alpha)*self.dt*L
        if positivity.lo<=0 or decrease.lo<=0:raise WorkLimit('New wall sorption shape premise unresolved')
        self.premises=dict(theory_derivative_upper=L.record(),new_theory_positive_derivative_margin=positivity.record(),
            new_Phi_decreasing_margin=decrease.record(),scope='Selected frozen real reference functional; not formal IEEE/libm enclosure')
        self.derivative_upper=L

    def head_from_theta(self,theta):
        c=self.model.coefficients
        return -((c[24]/((theta-c[0])*c[27]))**decimal(1/c[6])-1)**decimal(1/c[5])/c[3]

    def curves_at_head(self,h):
        eq=Equations(self.model.coefficients,self.a.matrix,self.a.level,self.dt,.33)
        return eq.curves(h,'DRY')

    def time_event(self):
        a=self.a;dt=self.dt;c=self.model.coefficients
        eq=Equations(c,a.matrix,a.level,dt,.33)
        upper=math.sqrt(dt);u=V(I(0,upper),1)
        theta=a.theta+(self.point.theta-a.theta)/dt*u*u
        h=self.head_from_theta(theta)
        self.tick();_,K=self.curves_at_head(h)
        factor=1-(1-self.owner.seed.calibration['factor'])*((.405-theta)/self.range)**decimal(self.alpha)
        E=.12*K*factor
        # Interface is the old wet front x=z_anchor, not the advancing front.
        interface=E*(-h+self.speed*u*u)
        product_derivative=interface.v+u.v*interface.d
        slope=I(self.point.theta-a.theta)/dt-self.derivative_upper
        if product_derivative.lo<=0 or slope.lo<=0:
            raise WorkLimit('Initial flux-event time monotonicity unresolved')
        other_endpoints=[]
        for b in a.cohorts:
            self.tick()
            B=I(b.reference1-b.reference0)/(b.end-b.begin)
            Amin=I(.405)-self.point.theta+a.reference-b.reference0-B*(self.point.time-b.begin)
            shape=Amin-(2*I(self.alpha)-1)*B*(self.point.time-b.born(b.left))
            if shape.lo<=0:raise WorkLimit('Old wall all-time shape unresolved')
            for x in (b.left,b.right):
                self.tick()
                born=b.born(x);f=b.fraction(x);Tb=b.reference0+(b.reference1-b.reference0)*f
                if born==a.time:
                    if Tb!=a.reference:raise WorkLimit('Initial-front reference identity differs')
                    continue
                age=I(a.time)-born
                gap=I(.405)-a.theta+a.reference+self.derivative_upper*dt-Tb
                phi=I(self.gamma)*self.smax*(gap/self.range)**decimal(self.alpha)/(2*(age**D('.5')))
                if phi.hi>=interface.v.lo:raise WorkLimit('Additional old endpoint time event unresolved')
                other_endpoints.append(dict(birth=born,phi_upper=str(phi.hi),darcy_lower=str(interface.v.lo),shape_margin=shape.record()))
        initial=I(self.gamma)*self.smax*(I(.405-a.theta)/self.range)**decimal(self.alpha)/2
        end_h=self.head_from_theta(V(I(self.point.theta)))
        self.tick();_,end_K=self.curves_at_head(end_h)
        end_E=.12*end_K*(1-(1-self.owner.seed.calibration['factor'])*((.405-self.point.theta)/self.range)**self.alpha)
        end_gap=I(.405-self.point.theta)+self.derivative_upper*dt
        end_upper=I(self.gamma)*self.smax*(end_gap/self.range)**decimal(self.alpha)/2-I(upper)*end_E.v*(-end_h.v+self.speed*dt)
        if initial.lo<=0 or end_upper.hi>=0:raise WorkLimit('Initial flux-event endpoint signs unresolved')
        def function(value):
            self.tick()
            if value==0:return self.gamma*self.smax*((.405-a.theta)/self.range)**self.alpha/2
            tau=dt if value==upper else value*value
            t=self.point.time if value==upper else a.time+tau
            th=a.theta+(self.point.theta-a.theta)*tau/dt
            hh,kk=self.model.inverse(th,self.tick)
            ee=.12*kk*(1-(1-self.owner.seed.calibration['factor'])*((.405-th)/self.range)**self.alpha)
            gap=.405-th+self.reference(t)-a.reference
            return self.gamma*self.smax*(gap/self.range)**self.alpha/2-value*ee*(-hh+self.speed*tau)
        root,iterations=ridders(function,0.,upper)
        return dict(status='EXACTLY_ONE_SELECTED_INTERFACE_FLUX_TIME_EVENT',time=a.time+root*root,
            elapsed=root*root,iterations=iterations,initial_scaled_gap=initial.record(),end_scaled_gap_upper=end_upper.record(),
            gap_decreases_margin=slope.record(),u_times_Darcy_positive_derivative=product_derivative.record(),
            other_old_endpoints_always_Darcy=other_endpoints,
            geometry='Interface Darcy is E*(-h+birth_speed*tau), including advance beyond the old wet front.',
            scope='Frozen-real reference derivative/shape proof and numerical event localization; not formal IEEE/libm or quadrature error proof')

    def reference(self,t):return self.owner.value(self.history,t,self.tick,cache=self.cache)

    def reference_enclosure(self,t):
        t=t if isinstance(t,I) else I(t);key=(t.lo,t.hi)
        if key in self.enclosures:return self.enclosures[key]
        if t.lo<decimal(self.a.time) or t.hi>decimal(self.point.time):
            raise WorkLimit('Reference enclosure outside represented path')
        elapsed=t-self.a.time;value=I(self.a.reference)
        if elapsed.hi==0:return value
        for dx,age,S0 in self.cache.points:
            self.tick();value+=I(dx)*self.gamma*S0*elapsed/((elapsed+age)**D('.5')+I(age)**D('.5'))/.95
        for frame in self.history.future:
            if t.hi<=decimal(frame.begin):continue
            tau=t-frame.begin
            if tau.lo<0 or t.hi>decimal(frame.end):raise WorkLimit('Selected source enclosure interval')
            for node,w in self.owner.nodes:
                self.tick();v=I((node+1)/2);u=(tau**D('.5'))*v
                f=(tau-u*u)/(frame.end-frame.begin)
                f=I(max(D(0),f.lo),min(D(1),f.hi))
                theta=I(frame.theta0)+(frame.theta1-frame.theta0)*f
                S0=I(self.smax)*((I(.405)-theta)/self.range)**decimal(self.alpha)
                dx=I(w)*(frame.right-frame.left)/(frame.end-frame.begin)*tau*v
                value+=dx*self.gamma*S0*u/.95
        self.enclosures[key]=value
        return value

    def enclosed_cut(self,t,theta,h,E,age):
        if not .5<=self.alpha<=1:raise WorkLimit('Crossover enclosure alpha domain')
        d=I(.405)-theta;C0=I(self.gamma)*self.smax*(d/self.range)**decimal(self.alpha)/2
        low_bound=C0/(I(E)*(-h+self.speed*age))
        high_bound=I(self.gamma)*self.smax*((d+self.derivative_upper*age)/self.range)**decimal(self.alpha)/(2*I(E)*(-h))
        low=max(0.,math.nextafter(float(low_bound.lo),-math.inf))
        high=min(math.sqrt(age),math.nextafter(float(high_bound.hi),math.inf))
        if not low<high:raise WorkLimit('Crossover enclosure bracket')
        mid=(low+high)/2;u=I(mid)
        T=self.reference_enclosure(I(t));Tb=self.reference_enclosure(I(t)-u*u)
        gap=I(.405)+T-Tb-theta
        value=I(self.gamma)*self.smax*(gap/self.range)**decimal(self.alpha)/2-u*E*(-h+self.speed*u*u)
        derivative_low=-I(E)*(-h+3*I(self.speed)*I(high)*high)
        positive=I(self.gamma)*self.smax*self.alpha/self.range*(d/self.range)**decimal(self.alpha-1)*high*self.derivative_upper
        derivative_high=positive-I(E)*(-h+3*I(self.speed)*I(low)*low)
        derivative=I(derivative_low.lo,derivative_high.hi)
        if derivative.hi>=0:raise WorkLimit('Crossover enclosure derivative')
        root=I(mid)-value/derivative
        root=I(max(root.lo,decimal(low)),min(root.hi,decimal(high)))
        cut=float((root.lo+root.hi)/2)
        radius=max(abs(decimal(cut)-root.lo),abs(root.hi-decimal(cut)))
        error=I(self.speed)*max(abs(derivative.lo),abs(derivative.hi))*I(radius)*radius
        if (error*self.dt).hi>decimal(math.ulp(self.a.matrix)):
            raise WorkLimit('Crossover integral error exceeds one inventory ULP')
        return cut,dict(root=root.record(),scaled_function=value.record(),derivative=derivative.record(),
            flux_error_upper=str(error.hi),whole_step_error_upper=str((error*self.dt).hi),
            policy='One interval-Newton evaluation; moving max boundary integral error <=speed*max|g_prime|*radius^2. Frozen real reference, not IEEE/libm proof.')

    def rate(self,t):
        a=self.a;age=t-a.time;fraction=age/self.dt
        theta=a.theta+(self.point.theta-a.theta)*fraction
        h,k=self.model.inverse(theta,self.tick)
        E=.12*k*(1-(1-self.owner.seed.calibration['factor'])*((.405-theta)/self.range)**self.alpha)
        z=a.level+self.speed*age;T=self.reference(t);old_flux=0.;old_rows=[]
        for b in a.cohorts:
            B=(b.reference1-b.reference0)/(b.end-b.begin)
            A=.405-theta+T-b.reference0-B*(t-b.begin)
            young=t-b.born(b.right);old=t-b.born(b.left)
            margin=I(A)-(2*I(self.alpha)-1)*B*old
            if margin.lo<=0:raise WorkLimit('Old wall sorption shape premise unresolved')
            def x_at(u):
                f=min(b.last,max(b.first,((t-b.begin)-u*u)/(b.end-b.begin)))
                return b.extent(f),f
            def difference(u):
                self.tick();x,_=x_at(u)
                return self.gamma*self.smax*((A+B*u*u)/self.range)**self.alpha/(2*u)-E*(z-h-x)
            low,high=math.sqrt(young),math.sqrt(old)
            if difference(low)<=0:cut=low;kind='DARCY';iterations=0
            elif difference(high)>=0:cut=high;kind='PHI';iterations=0
            else:cut,iterations=ridders(difference,low,high);kind='CROSSOVER'
            xcut,_=x_at(cut)
            phi=0.;half=(cut-low)/2
            for node,w in self.quadrature:
                self.tick();u=low+half*(1+node);_,f=x_at(u)
                phi+=half*w*self.gamma*self.smax*((A+B*u*u)/self.range)**self.alpha*b.speed(f)
            darcy=E*((z-h)*(xcut-b.left)-(xcut*xcut-b.left*b.left)/2)
            old_flux+=phi+darcy
            old_rows.append(dict(kind=kind,cut_age=cut*cut,iterations=iterations,phi=phi,darcy=darcy,
                shape_margin=margin.record()))
        def new_difference(u):
            self.tick()
            birth=a.time if u==maximum else t-u*u
            gap=.405-theta if u==0 else .405+T-self.reference(birth)-theta
            return self.gamma*self.smax*(max(0.,gap)/self.range)**self.alpha/2-u*E*(-h+self.speed*u*u)
        maximum=math.sqrt(age)
        cut_certificate=None
        if new_difference(maximum)>=0:cut=maximum;kind='PHI';iterations=0
        elif self.bounded_cut:
            cut,cut_certificate=self.enclosed_cut(t,theta,h,E,age);kind='CROSSOVER';iterations=1
        else:
            low,high=0.,maximum
            if self.narrow:
                # Positive source derivative and its bound give a physical
                # bracket before any expensive birth-reference evaluation.
                d=.405-theta
                low=self.gamma*self.smax*(d/self.range)**self.alpha/(2*E*(-h+self.speed*age))
                high=min(maximum,self.gamma*self.smax*((d+float(self.derivative_upper.hi)*age)/self.range)**self.alpha/(2*E*(-h)))
            cut,iterations=ridders(new_difference,low,high);kind='CROSSOVER'
        phi=0.
        for node,w in self.quadrature:
            self.tick();u=cut*(node+1)/2
            gap=.405+T-self.reference(t-u*u)-theta
            phi+=cut*w/2*self.gamma*self.speed*self.smax*(max(0.,gap)/self.range)**self.alpha
        darcy=E*self.speed*(-h*(age-cut*cut)+self.speed*(age*age-cut**4)/2)
        return dict(time=t,head=h,theta=theta,reference=T,flux=old_flux+phi+darcy,
            old=old_rows,new=dict(kind=kind,cut_age=cut*cut,iterations=iterations,phi=phi,darcy=darcy,cut_certificate=cut_certificate),
            boundary=.001*(.5-h))
