"""Numerical integrals of complete positive parts of derived clock bounds.

Contact roots are scanned here; separate interval controls must certify their
completeness. No proposed fill state can be admitted from this helper alone.
"""
import math
from audit_science03_active_reference_error import gauss
from science03_flux_kink_control import ridders


class ClockBoundFlux:
    def __init__(self,probe,profile,tau):
        self.probe=probe;self.profile=profile;self.tau=tau;self.q=probe.geometry(tau);self.o=probe.o

    def endpoint(self,s,label):
        p=self.probe;o=self.o;f,h,E,_=p.at_pressure(s);p.tick()
        gap=p.d0*(1-f)+self.profile.difference(label,0.,f)
        return o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/2-math.sqrt(self.tau*f)*E*(-h+self.q*f)

    def rate(self,s,label,orders=(8,16)):
        p=self.probe;o=self.o;f,h,E,measure=p.at_pressure(s);d=p.d0*(1-f)
        maximum=math.sqrt(self.tau*f);speed=self.q/self.tau;cache={}
        def scaled(v):
            if v not in cache:
                p.tick();u=v*maximum;birth=f*(1-v*v)
                gap=d+self.profile.difference(label,birth,f)
                cache[v]=o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/2-u*E*(-h+speed*u*u)
            return cache[v]
        knots=[math.sqrt(1-b/f) for b in self.profile.grid if 0<b<f]
        grid=sorted(set([0.,1.]+knots+[2.**(-k) for k in range(1,21)]+[k/64 for k in range(1,64)]))
        values=[scaled(v) for v in grid];cuts=[0.]
        for left,right,fl,fr in zip(grid,grid[1:],values,values[1:]):
            if fl*fr<0:
                sign=1 if fl>0 else -1;cuts.append(ridders(lambda v:sign*scaled(v),left,right)[0])
        cuts=sorted(cuts+[1.]+knots);parts=[];integrals={order:0. for order in orders}
        for left,right in zip(cuts,cuts[1:]):
            positive=scaled((left+right)/2)>0
            parts.append(dict(left=left,right=right,kind='PHI' if positive else 'DARCY'))
            if positive:
                for order in orders:
                    for node,w in gauss(order):
                        v=(left+right)/2+(right-left)*node/2
                        integrals[order]+=2*speed*maximum*(right-left)*w/2*max(scaled(v),0.)
        return integrals,dict(fraction=f,head=h,E=E,measure=measure,parts=parts)
