"""Whole-support young-cut guard for the derived local clock bounds.

When the tail and scaled derivative guards pass, the complete positive support
has one cut. Otherwise keep the general multi-cut evaluator unchanged.
"""
import math
from audit_science03_active_reference_error import gauss
from science03_fill_clock_flux import ClockBoundFlux
from science03_native_interval import I,D,decimal
from science03_flux_kink_control import ridders


class FastClockFlux(ClockBoundFlux):
    def __init__(self,*args):
        super().__init__(*args);self.maximum_derivatives={}
        for label,coefficients in self.profile.coefficients.items():
            for value in coefficients:self.probe.tick()
            self.maximum_derivatives[label]=max(coefficients)

    def outer_cuts(self,label):
        p=self.probe;o=self.o
        late,_=ridders(lambda s:self.endpoint(s,label),0.,math.sqrt(.1))
        def oldest(u):
            p.tick();f=u*u/self.tau;d=p.d0*(1-f);H=d/(p.ab+p.a*d)
            E=.12*p.model.coefficients[2]*(1-(1-o.seed.calibration['factor'])*(d/o.seed.range)**o.seed.alpha)
            gap=d+self.profile.difference(label,0.,f)
            return o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/2-u*E*(H+self.q*f)
        age_root,_=ridders(oldest,0.,math.sqrt(self.tau*.01));f=age_root*age_root/self.tau
        d=p.d0*(1-f);early=math.sqrt(d/(p.ab+p.a*d));initial=math.sqrt(p.d0/(p.ab+p.a*p.d0))
        cuts=[0.,late]+list(p.pressure_cuts[1:-1])+[early,initial]
        assert all(a<b for a,b in zip(cuts,cuts[1:]))
        return cuts,dict(late_head=-late*late,initial_elapsed_age=age_root*age_root,initial_head=-early*early,
            initial_path_head=-initial*initial)

    def rate(self,s,label,orders=(4,8)):
        p=self.probe;o=self.o;f,h,E,measure=p.at_pressure(s);d=p.d0*(1-f);elapsed=self.tau*f
        maximum=math.sqrt(elapsed);speed=self.q/self.tau;L=I(self.maximum_derivatives[label]);alpha=decimal(o.seed.alpha)
        p.tick();C=I(o.gamma)*o.seed.smax/(2*I(o.seed.range)**alpha)
        A=C*I(d)**alpha;Q=C*L**alpha*I(elapsed)**(alpha-D('.5'));floor=I(E)*(-h)-Q
        if floor.lo>0:
            upper=min(maximum,math.nextafter(float((A/floor).hi),math.inf))
            derivative=2*I(upper)*C*alpha*I(d)**(alpha-1)*L-I(E)*(-h)
            if derivative.hi<0:
                cache={}
                def scaled(u):
                    if u not in cache:
                        p.tick();birth=f*(1-(u/maximum)**2)
                        # The exact normalized coordinate lies in[0,1].
                        birth=max(0.,min(f,birth));gap=d+self.profile.difference(label,birth,f)
                        cache[u]=o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/2-u*E*(-h+speed*u*u)
                    return cache[u]
                endpoint=scaled(upper)
                if upper==maximum and endpoint>=0:cut=maximum
                else:
                    if endpoint>=0:raise ValueError('Young clock bound contradicts global Darcy tail')
                    cut,_=ridders(scaled,0.,upper)
                knots=[math.sqrt(self.tau*(f-b)) for b in self.profile.grid if 0<b<f and self.tau*(f-b)<cut*cut]
                cuts=sorted([0.,cut]+knots);integrals={order:0. for order in orders}
                for left,right in zip(cuts,cuts[1:]):
                    for order in orders:
                        for node,w in gauss(order):
                            u=(left+right)/2+(right-left)*node/2
                            integrals[order]+=2*speed*(right-left)*w/2*max(scaled(u),0.)
                return integrals,dict(fraction=f,head=h,E=E,measure=measure,
                    mode='WHOLE_SUPPORT_YOUNG_CUT',cut_physical_age=cut*cut,global_Darcy_tail_floor=floor.record(),scaled_derivative_upper=derivative.record())
        return self.general_rate(s,label,orders)

    def general_rate(self,s,label,orders):
        values,row=super().rate(s,label,orders)
        row['mode']='GENERAL_CONTACT_SCAN_NOT_TOPOLOGY_CERTIFICATE'
        return values,row
