"""Derived complete nonlinear birth-reference curves from the actual old history.

Each accepted old birth frame gets the same bounded completed-source expansion
on its own interval, plus its original partial eight-node source. No endpoint
interpolation, native history replacement, epoch reset or accepted state change.
"""
from types import SimpleNamespace
import math
from science03_centered_sources import CenteredSources
from science03_reference_history import ReferenceHistory
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit


class BirthCurve:
    def __init__(self,owner,old,index,tick):
        self.owner=owner;self.history=old.history;self.index=index;self.frame=old.history.future[index]
        frame=self.frame;prefix=ReferenceHistory(old.history.anchor,old.history.future[:index],index)
        reference=owner.value(old.history,frame.begin,tick)
        seed=SimpleNamespace(history=prefix,time=frame.begin,reference=reference)
        self.completed=CenteredSources(owner,seed,frame.end,tick)
        self.values={};self.bounds={};self.max_rounding_error=D(0)
        self.duration=frame.end-frame.begin
        self.speed=(I(frame.right)-frame.left)/(I(frame.end)-frame.begin)
        moment=sum((I(w)*I((x+1)/2)**2 for x,w in owner.nodes),I(0))
        S0=I(owner.seed.smax)*((I(.405)-frame.theta0)/owner.seed.range)**decimal(owner.seed.alpha)
        self.derivative_upper=self.completed.derivative_at_origin+I(1.5)*owner.gamma/.95*self.speed*(I(self.duration)**D('.5'))*S0*moment

    def enclosure(self,t,tick):
        t=t if isinstance(t,I) else I(t);key=(t.lo,t.hi);f=self.frame;o=self.owner
        if t.lo<decimal(f.begin) or t.hi>decimal(f.end):raise WorkLimit('Birth curve query outside original frame')
        if key not in self.bounds:
            value=self.completed.enclosure(o,self.history,t,tick)
            if t.hi>decimal(f.begin):
                elapsed=t-f.begin;elapsed=I(max(D(0),elapsed.lo),max(D(0),elapsed.hi))
                for node,w in o.nodes:
                    tick();v=I((node+1)/2)
                    born_fraction=elapsed*(1-v*v)/(I(f.end)-f.begin)
                    theta=I(f.theta0)+(I(f.theta1)-f.theta0)*born_fraction
                    S0=I(o.seed.smax)*((I(.405)-theta)/o.seed.range)**decimal(o.seed.alpha)
                    value+=I(w)*self.speed*elapsed*v*o.gamma*S0*(elapsed**D('.5'))*v/.95
            self.bounds[key]=value
        return self.bounds[key]

    def value(self,t,tick):
        if t not in self.values:
            bound=self.enclosure(t,tick);value=float((bound.lo+bound.hi)/2)
            self.max_rounding_error=max(self.max_rounding_error,abs(decimal(value)-bound.lo),abs(bound.hi-decimal(value)))
            self.values[t]=value
        return self.values[t]

    def monotone_enclosure(self,t,tick):
        t=t if isinstance(t,I) else I(t)
        low=self.enclosure(I(t.lo),tick);high=self.enclosure(I(t.hi),tick)
        return I(low.lo,high.hi)

    def record(self):
        return dict(index=self.index,begin=self.frame.begin,end=self.frame.end,completed=self.completed.record(),
            counter_derivative_upper=self.derivative_upper.record(),max_queried_rounding_error=str(self.max_rounding_error),
            policy='Derived on the original frame from all earlier actual sources. The frame partial source remains nonlinear; complete original history remains authoritative.')


class BirthOracle:
    completed_type=CenteredSources

    def __init__(self,model,old,maximum_duration,tick):
        self.model=model;self.owner=model.reference;self.old=old
        model.validate(old,tick)
        self.future_end=math.nextafter(old.time+maximum_duration,math.inf)
        self.completed=self.completed_type(self.owner,old,self.future_end,tick)
        self.curves=tuple(BirthCurve(self.owner,old,i,tick) for i in range(len(old.history.future)))
        self.source_time_positive=model.source_time_margin(tick)
        if self.source_time_positive.lo<=0:raise WorkLimit('Birth oracle finite-source monotonicity premise')

    def future_completed(self,elapsed,tick):
        elapsed=elapsed if isinstance(elapsed,I) else I(elapsed)
        return self.completed.enclosure(self.owner,self.old.history,I(self.old.time)+elapsed,tick)

    def record(self):
        return dict(completed=self.completed.record(),curves=[c.record() for c in self.curves],
            weighted_source_positive_time_margin=self.source_time_positive.record(),
            scope='Bounded derived evaluation of the old nonlinear birth clocks and held-old future source. No native state, contact geometry or active epoch is reset; not a new flow quadrature or a saturation admission.')
