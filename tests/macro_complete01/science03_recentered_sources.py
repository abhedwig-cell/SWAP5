"""Bound the full committed source sum around the current physical time.

This derived preparation retains every material map. It covers future queries
of completed sources only; past birth queries still require the original law.
"""
import hashlib
from science03_contact_memory import encoded
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit


class RecenteredSources:
    order=12

    def __init__(self,owner,water,end,tick):
        history=water.history;owner.validate(history,tick)
        if not water.time<end<=1.3:raise ValueError('Completed source preparation range')
        self.identity=hashlib.sha256(encoded(owner.identity())).hexdigest()
        self.anchor=history.anchor;self.completed=history.future
        self.origin=water.time;self.maximum_time=end;self.maximum_elapsed=(I(end)-self.origin).hi
        self.points=[];self.young=[];self.moments=[I(0) for _ in range(self.order+2)]
        self.prefix_derivative_at_anchor=I(0);self.derivative_at_origin=I(0);self.base=I(history.anchor.reference)
        binomial=[I(1)]
        for k in range(1,self.order+2):binomial.append(binomial[-1]*(I('.5')-(k-1))/k)
        self.binomial=binomial;self.deep=0;self.queries={};self.values={};self.rounded_error_upper=D(0)
        for dx,age,S0 in owner.source_points(history.anchor,tick):
            coefficient=I(dx)*owner.gamma*S0/.95
            old_age=I(self.origin)-history.anchor.time+age
            self.base+=coefficient*(I(self.origin)-history.anchor.time)/((old_age**D('.5'))+(I(age)**D('.5')))
            self.prefix_derivative_at_anchor+=coefficient/(2*(I(age)**D('.5')))
            self.add(coefficient,old_age,dict(kind='prefix',dx=dx,age=age,S0=S0))
        for frame in history.future:
            if frame.end>self.origin:raise ValueError('Unfinished source in completed preparation')
            for dx,age,S0 in owner.frame_points(frame,tick):
                coefficient=I(dx)*owner.gamma*S0/.95;old_age=I(self.origin)-frame.end+age
                self.base+=coefficient*(old_age**D('.5'))
                self.add(coefficient,old_age,dict(kind='future',dx=dx,age=age,S0=S0,end=frame.end))
        # Include the published binary64 clock as well as the real finite sum.
        # This exposes initial rounding uncertainty rather than resetting it.
        self.base=I(min(self.base.lo,decimal(water.reference)),max(self.base.hi,decimal(water.reference)))
        tail=self.moments[self.order+1]
        self.error_upper=(I(max(abs(tail.lo),abs(tail.hi)))*(I(self.maximum_elapsed)**(self.order+1))).hi

    def add(self,coefficient,age,raw):
        if age.lo<=0:raise ValueError('Nonpositive represented material age')
        self.points.append(raw);self.derivative_at_origin+=coefficient/(2*(age**D('.5')))
        if age.lo>=8*self.maximum_elapsed:
            self.deep+=1
            for k in range(1,self.order+2):self.moments[k]+=coefficient*self.binomial[k]*(age**(D('.5')-k))
        else:self.young.append((coefficient,age))

    def check(self,owner,history):
        if self.identity!=hashlib.sha256(encoded(owner.identity())).hexdigest() or history.anchor!=self.anchor:
            raise ValueError('Recentered source identity differs')
        if history.future[:len(self.completed)]!=self.completed:raise ValueError('Recentered completed history changed')

    def enclosure(self,owner,history,t,tick):
        self.check(owner,history);t=t if isinstance(t,I) else I(t);key=(t.lo,t.hi)
        if t.lo<decimal(self.origin) or t.hi>decimal(self.maximum_time):
            raise WorkLimit('Recentered source query outside future preparation')
        if key not in self.queries:
            delta=t-self.origin;delta=I(max(D(0),delta.lo),max(D(0),delta.hi));value=I(0)
            for k in range(self.order,0,-1):
                tick();value=(value+self.moments[k])*delta
            for coefficient,age in self.young:
                tick();value+=coefficient*delta/((age+delta)**D('.5')+age**D('.5'))
            self.queries[key]=self.base+value+I(-self.error_upper,self.error_upper)
        return self.queries[key]

    def value(self,owner,history,t,tick):
        if t not in self.values:
            result=self.enclosure(owner,history,t,tick);value=float((result.lo+result.hi)/2)
            self.rounded_error_upper=max(self.rounded_error_upper,abs(decimal(value)-result.lo),abs(result.hi-decimal(value)))
            self.values[t]=value
        return self.values[t]

    def record(self):
        return dict(origin=self.origin,maximum_time=self.maximum_time,completed_frames=len(self.completed),
            material_points=len(self.points),deep_points=self.deep,explicit_young_points=len(self.young),
            moment_coefficients=self.order,uniform_truncation_error_upper=str(self.error_upper),
            initial_clock_enclosure=self.base.record(),queried_rounded_curve_error_upper=str(self.rounded_error_upper),
            policy='One charged visit per completed material point prepares all moments. Every coefficient/young point is charged on a cache miss. Represents only completed sources for t>=origin; never a replacement for past birth maps or new sources.')
