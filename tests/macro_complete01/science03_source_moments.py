"""Bounded old-source finite-sum preparation; no new material history law.

For age>=8*maximum_elapsed use12binomial moments of sqrt(age+elapsed).
The alternating13thterm bounds the omitted tail uniformly. Younger sources
remain explicit. One material read prepares all its moment coefficients.
"""
import hashlib
from science03_native_interval import I,D,decimal
from science03_contact_memory import encoded
from science03_coupled_path import WorkLimit


class SourceMoments:
    order=12

    def __init__(self,owner,state,maximum_time,tick):
        owner.validate(state,tick)
        if not state.anchor.time<maximum_time<=1.3:raise ValueError('Prepared source time range')
        self.identity=hashlib.sha256(encoded(owner.identity())).hexdigest();self.anchor=state.anchor
        self.maximum_time=maximum_time
        self.maximum_elapsed=(I(maximum_time)-state.anchor.time).hi
        self.points=tuple(owner.source_points(state.anchor,tick));self.young=[];self.moments=[I(0) for _ in range(self.order+2)]
        binomial=[I(1)]
        for k in range(1,self.order+2):binomial.append(binomial[-1]*(I('.5')-(k-1))/k)
        self.derivative_upper=I(0);self.deep=0
        for dx,age,S0 in self.points:
            coefficient=I(dx)*owner.gamma*S0/.95
            self.derivative_upper+=coefficient/(2*(I(age)**D('.5')))
            if decimal(age)>=8*self.maximum_elapsed:
                self.deep+=1
                for k in range(1,self.order+2):
                    self.moments[k]+=coefficient*binomial[k]*(I(age)**(D('.5')-k))
            else:self.young.append((coefficient,age))
        tail=self.moments[self.order+1]
        self.error_upper=(I(max(abs(tail.lo),abs(tail.hi)))*(I(self.maximum_elapsed)**(self.order+1))).hi
        self.bounds={};self.values={};self.rounded_error_upper=D(0)

    def enclosure(self,owner,state,t,tick):
        if self.identity!=hashlib.sha256(encoded(owner.identity())).hexdigest() or state.anchor!=self.anchor:
            raise ValueError('Prepared moment source identity differs')
        t=t if isinstance(t,I) else I(t);key=(t.lo,t.hi)
        if t.lo<decimal(self.anchor.time) or t.hi>decimal(self.maximum_time):
            raise WorkLimit('Source moment query outside prepared range')
        if key not in self.bounds:
            delta=t-self.anchor.time;delta=I(max(D(0),delta.lo),max(D(0),delta.hi))
            value=I(0)
            for k in range(self.order,0,-1):
                tick();value=(value+self.moments[k])*delta
            for coefficient,age in self.young:
                tick();value+=coefficient*delta/((I(age)+delta)**D('.5')+I(age)**D('.5'))
            remainder=I(-self.error_upper,self.error_upper)
            self.bounds[key]=I(self.anchor.reference)+value+remainder
        return self.bounds[key]

    def value(self,owner,state,t,tick):
        if t not in self.values:
            result=self.enclosure(owner,state,t,tick)
            self.values[t]=float((result.lo+result.hi)/2)
            rounded=decimal(self.values[t])
            self.rounded_error_upper=max(self.rounded_error_upper,abs(rounded-result.lo),abs(result.hi-rounded))
        return self.values[t]

    def record(self):
        return dict(order=self.order,total_material_points=len(self.points),explicit_young_points=len(self.young),
            deep_points=self.deep,moment_coefficients=self.order,uniform_truncation_error_upper=str(self.error_upper),
            queried_rounded_curve_error_upper=str(self.rounded_error_upper),
            maximum_time=self.maximum_time,work_policy='Prepare all moments in one visit per fixed material point; every polynomial coefficient and explicit young source visited on a cache miss is charged. No native/state history cache required.')
