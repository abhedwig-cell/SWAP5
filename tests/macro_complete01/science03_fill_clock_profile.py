"""Derived local derivative bounds of the unchanged finite common clock.

Completed source derivatives decrease. The current finite partial-source
derivative is K*sqrt(f)*B(f), with B positive and decreasing on [0,1].
Bounds are integrable auxiliaries, never committed replacement clock states.
"""
import bisect
import math
from science03_native_interval import I,D,decimal


class FillClockProfile:
    def __init__(self,probe,tau,blocks=4):
        self.tau=tau;self.tick=probe.tick;self.grid=[k/blocks for k in range(blocks+1)]
        o=probe.o;q=probe.geometry(tau);alpha=decimal(o.seed.alpha);self.bounds=[];self.cache={}
        assert 0<alpha<1 and q>0
        points=[]
        for point in probe.oracle.completed.points:
            self.tick();age=I(point['age'])+I(probe.old.time)-(probe.old.history.anchor.time if point['kind']=='prefix' else point['end'])
            coefficient=I(point['dx'])*o.gamma*point['S0']/.95
            points.append((coefficient,age))
        completed=[];partial=[]
        for f in self.grid:
            value=I(0)
            for coefficient,age in points:
                self.tick();value+=coefficient/(2*(age+I(tau)*f)**D('.5'))
            completed.append(value);B=I(0)
            for node,w in o.nodes:
                self.tick();v=I((node+1)/2);b=1-v*v;y=1-b*f
                B+=I(w)*v*v*(I('1.5')*y**alpha-alpha*b*f*y**(alpha-1))
            partial.append(B)
        # B'(f)=-2.5*alpha*b*y^(alpha-1)+alpha*(alpha-1)*b^2*f*y^(alpha-2)<0.
        assert partial[-1].lo>0
        K=I(o.gamma)/.95*q/(I(tau)**D('.5'))*o.seed.smax*(I(probe.d0)/o.seed.range)**alpha
        for k,(left,right) in enumerate(zip(self.grid,self.grid[1:])):
            low=completed[k+1]+K*(I(left)**D('.5'))*partial[k+1]
            high=completed[k]+K*(I(right)**D('.5'))*partial[k]
            assert low.lo>0 and low.lo<=high.hi
            self.bounds.append(I(low.lo,high.hi))
        self.coefficients={
            'lower':[math.nextafter(float(b.lo),-math.inf) for b in self.bounds],
            'upper':[math.nextafter(float(b.hi),math.inf) for b in self.bounds]}
        self.prefix={}
        for label,coefficients in self.coefficients.items():
            prefix=[I(0)]
            for left,right,L in zip(self.grid,self.grid[1:],coefficients):
                self.tick();prefix.append(prefix[-1]+I(tau)*(I(right)-left)*L)
            self.prefix[label]=prefix
        self.partial_endpoint_B=partial[-1]

    def primitive(self,label,f):
        assert 0<=f<=1;key=(label,f)
        if key not in self.cache:
            k=min(len(self.bounds)-1,bisect.bisect_right(self.grid,f)-1)
            self.tick();self.tick()  # One prefix value and one local derivative coefficient.
            value=self.prefix[label][k]+I(self.tau)*(I(f)-self.grid[k])*self.coefficients[label][k]
            self.cache[key]=float((value.lo+value.hi)/2)
        return self.cache[key]

    def difference(self,label,birth,f):
        return self.primitive(label,f)-self.primitive(label,birth)

    def record(self):
        return dict(grid=self.grid,derivative_bounds=[b.record() for b in self.bounds],
            directed_coefficients=self.coefficients,partial_source_endpoint_B=self.partial_endpoint_B.record(),
            proof='Each completed coefficient/(2*sqrt(age+tau*f)) decreases. The finite current source has derivative K*sqrt(f)*B(f). Every node has b=1-v^2 in(0,1). B is decreasing for0<alpha<1, and its outward endpoint sum B(1)>0 proves positivity over the entire interval. On each block use sqrt(left)*B(right) and sqrt(right)*B(left).',
            policy='Derived source derivative bounds only. Original nonlinear history and native clock remain authoritative. Every preparation source point, primitive prefix and derivative coefficient visit is charged.')
