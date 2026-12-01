"""Current-time source preparation with unchanged complete birth-map history."""
import math
from science03_committed_sources import CommittedSourceOwner
from science03_source_moments import SourceMoments
from science03_recentered_sources import RecenteredSources
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit
from science03_memoized_continuation import MemoizedWater


class HistoryPreparation:
    completed_type=RecenteredSources

    def __init__(self,owner,old,end,tick):
        self.whole=self.completed_type(owner,old,end,tick)
        self.derivative_upper=self.whole.prefix_derivative_at_anchor
        self.old_history=old.history;self.past=None
        self.past_values={};self.past_enclosures={}

    def past_curve(self,owner,tick):
        if self.past is None:self.past=SourceMoments(owner,self.old_history,self.whole.origin,tick)
        return self.past

    def record(self):
        return dict(completed=self.whole.record(),past_prefix=None if self.past is None else self.past.record(),
            policy='Only already completed material is prepared around current time. Past queries use original complete history and prefix preparation. Current trial sources are evaluated separately. No anchor, epoch, material map or published inventory is reset.')


class PreparedHistoryOwner(CommittedSourceOwner):
    def value(self,s,t,tick,cache=None):
        if not isinstance(cache,HistoryPreparation):return super().value(s,t,tick,cache)
        if not math.isfinite(t) or not s.anchor.time<=t<=s.time:raise ValueError('Prepared reference outside history')
        cache.whole.check(self,s)
        if t<cache.whole.origin:
            if t not in cache.past_values:cache.past_values[t]=super().value(s,t,tick,cache.past_curve(self,tick))
            return cache.past_values[t]
        base=cache.whole.value(self,s,t,tick);future=0.
        for frame in s.future:
            if frame.end<=cache.whole.origin or frame.begin>=t:continue
            if frame.begin<cache.whole.origin:raise WorkLimit('Prepared source frame crosses current time')
            if t>frame.end:
                for dx,age,S0 in self.frame_points(frame,tick):future+=dx*self.gamma*S0*math.sqrt(t-frame.end+age)
            else:
                duration=frame.end-frame.begin;high=math.sqrt(t-frame.begin);half=high/2
                speed=(frame.right-frame.left)/duration
                for node,w in self.nodes:
                    tick();u=half*(1+node);f=min(1.,max(0.,((t-frame.begin)-u*u)/duration))
                    theta=frame.theta0+(frame.theta1-frame.theta0)*f
                    S0=self.seed.smax*((.405-theta)/self.seed.range)**self.seed.alpha
                    future+=half*w*2*u*speed*self.gamma*S0*u
        return base+future/.95

    def enclosure(self,s,t,tick,cache):
        if not isinstance(cache,HistoryPreparation):return super().enclosure(s,t,tick,cache)
        cache.whole.check(self,s);t=t if isinstance(t,I) else I(t);origin=decimal(cache.whole.origin)
        if t.hi<origin:
            key=(t.lo,t.hi)
            if key not in cache.past_enclosures:cache.past_enclosures[key]=super().enclosure(s,t,tick,cache.past_curve(self,tick))
            return cache.past_enclosures[key]
        if t.lo<origin:raise WorkLimit('Prepared source interval crosses current time')
        value=cache.whole.enclosure(self,s,t,tick)
        for frame in s.future:
            if frame.end<=cache.whole.origin or t.hi<=decimal(frame.begin):continue
            if frame.begin<cache.whole.origin:raise WorkLimit('Prepared source frame crosses current time')
            if t.lo>=decimal(frame.end):
                for dx,age,S0 in self.frame_points(frame,tick):value+=I(dx)*self.gamma*S0*(t-frame.end+age)**D('.5')/.95
            elif t.hi<=decimal(frame.end) and t.lo>=decimal(frame.begin):
                tau=t-frame.begin;speed=(frame.right-frame.left)/(frame.end-frame.begin)
                for node,w in self.nodes:
                    tick();v=I((node+1)/2);u=(tau**D('.5'))*v
                    f=(tau-u*u)/(frame.end-frame.begin);f=I(max(D(0),f.lo),min(D(1),f.hi))
                    theta=I(frame.theta0)+(frame.theta1-frame.theta0)*f
                    S0=I(self.seed.smax)*((I(.405)-theta)/self.seed.range)**decimal(self.seed.alpha)
                    value+=I(w)*speed*tau*v*self.gamma*S0*u/.95
            else:raise WorkLimit('Prepared current-source interval crosses birth frame')
        return value


class PreparedHistoryWater(MemoizedWater):
    tag=b'S3W00003'
    reference_type=PreparedHistoryOwner

    def identity(self):
        value=super().identity()
        value['old_source_preparation']='Current-time completed-source12binomial moments; original complete past birth maps; explicit current trial sources'
        value['preparation_rounding']='Initial finite-sum enclosure includes published clock; uniform13thterm remainder'
        return value

    def prepare_step(self,old,end,tick):
        self.source_cache=HistoryPreparation(self.reference,old,end,tick) if old.history.future else None
