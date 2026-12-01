"""Bound the young Phi excess without assuming globally decreasing Phi(age).

Old-flow and temporal quadrature are still research controls. Unresolved new
topology is explicitly returned to the direct sampler, never admitted as proof.
"""
import math
from science03_fill_duration_probe import FillProbe
from science03_flux_kink_control import ridders
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit


class YoungCutProbe(FillProbe):
    def new_excess(self,tau,f,h,E,T,q,L):
        d=self.d0*(1-f);elapsed=tau*f;maximum=math.sqrt(elapsed);speed=q/tau;o=self.o
        A=I(o.gamma)*o.seed.smax*(I(d)/o.seed.range)**decimal(o.seed.alpha)/2
        B=I(o.gamma)*o.seed.smax*(L/o.seed.range)**decimal(o.seed.alpha)/2
        remainder=B*I(elapsed)**decimal(o.seed.alpha-.5)
        floor=I(E)*(-h)-remainder
        if floor.lo>0:
            upper=min(maximum,math.nextafter(float((A/floor).hi),math.inf))
            positive=I(upper)*o.gamma*o.seed.smax*o.seed.alpha/o.seed.range*(I(d)/o.seed.range)**decimal(o.seed.alpha-1)*L
            derivative=positive-I(E)*(-h)
            if derivative.hi<0:
                def function(u):
                    self.tick()
                    if u==0:return float((A.lo+A.hi)/2)
                    birth=max(0.,min(f,f-u*u/tau));gap=d+T-self.theory(tau,birth)
                    return o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/2-u*E*(-h+speed*u*u)
                endpoint=function(upper)
                if upper==maximum and endpoint>=0:cut=maximum;mode='ALL_PHI_WITH_NEGATIVE_SCALED_DERIVATIVE'
                else:
                    if endpoint>=0:raise WorkLimit('Young-cut upper sign despite global tail bound')
                    cut,_=ridders(function,0.,upper);mode='ONE_YOUNG_CUT_WITH_GLOBAL_DARCY_TAIL'
                phi=0.
                for node,w in self.new_nodes:
                    self.tick();u=cut*(node+1)/2;gap=d+T-self.theory(tau,f-u*u/tau)
                    phi+=cut*w/2*o.gamma*speed*o.seed.smax*(gap/o.seed.range)**o.seed.alpha
                darcy=speed*E*(-h*cut*cut+speed*cut**4/2)
                return phi-darcy,dict(mode=mode,cut_physical_age=cut*cut,global_tail_floor=floor.record(),
                    scaled_derivative_upper=derivative.record(),theory_derivative_upper=L.record())
        # A diagnostic fallback, not a certified contact classification.
        amount=0.
        for node,w in self.new_nodes:
            self.tick();u=math.sqrt(f)*(node+1)/2;birth=f-u*u;gap=d+T-self.theory(tau,birth)
            Phi=o.gamma*q*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/math.sqrt(tau)
            Dvalue=2*q*u*E*(-h+q*u*u)
            amount+=math.sqrt(f)*w/2*max(Phi-Dvalue,0.)
        return amount,dict(mode='DIRECT_SAMPLED_UNRESOLVED_TOPOLOGY',global_tail_floor=floor.record())

    def evaluate(self,tau,panel=None):
        q=self.geometry(tau);old_total=0.;new_total=0.;rows=[]
        S0=self.o.seed.smax*(self.d0/self.o.seed.range)**self.o.seed.alpha
        moment=sum((I(w)*I((x+1)/2)**2 for x,w in self.o.nodes),I(0))
        L=self.oracle.completed.derivative_at_origin+I(1.5)*self.o.gamma/.95*(q/tau)*math.sqrt(tau)*S0*moment
        nodes=self.time_nodes if panel is None else self.time_nodes[panel*self.time_order:(panel+1)*self.time_order]
        for f,h,E,measure in nodes:
            T=self.theory(tau,f);d=self.d0*(1-f);z=self.z0+q*f;old_excess=0.;active=0
            for point in self.old_table:
                self.tick();gap=d+T-point['reference']
                Phi=self.o.gamma*self.o.seed.smax*(gap/self.o.seed.range)**self.o.seed.alpha/(2*math.sqrt(point['age']+tau*f))
                Darcy=E*(z-h-point['x']);old_excess+=point['dx']*max(Phi-Darcy,0.);active+=Phi>Darcy
            new_excess,proof=self.new_excess(tau,f,h,E,T,q,L)
            old_total+=tau*measure*old_excess;new_total+=tau*measure*new_excess
            rows.append(dict(fraction=f,head=h,old_Phi_dominant_points=active,old_excess=old_excess,new_excess=new_excess,new_contact=proof))
        Jd=self.darcy(tau);J=Jd+old_total+new_total;stock=self.old.macro-self.need+self.P*tau
        return self.need-self.B*tau-J,dict(duration=tau,macro=stock,old_excess=old_total,new_excess=new_total,
            integrated_darcy=Jd,integrated_exchange=J,integrated_boundary=self.B*tau,rows=rows)
