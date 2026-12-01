"""Stable material-source continuation after a birth frame has completed.

Each completed frame retains its end-age material nodes. Partial current frames
still use the already qualified age transform on their growing birth support.
"""
import math
from science03_source_age_history import SourceAgeOwner
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit


class CommittedSourceOwner(SourceAgeOwner):
    def identity(self):
        value=super().identity()
        value['committed_future_rule']='FIXED_MATERIAL_AT_FRAME_END_AGE_V1'
        return value

    def frame_points(self,frame,tick):
        duration=frame.end-frame.begin;half=math.sqrt(duration)/2
        speed=(frame.right-frame.left)/duration
        for node,w in self.nodes:
            tick();u=half*(1+node)
            f=min(1.,max(0.,(duration-u*u)/duration))
            theta=frame.theta0+(frame.theta1-frame.theta0)*f
            S0=self.seed.smax*((.405-theta)/self.seed.range)**self.seed.alpha
            yield half*w*2*u*speed,u*u,S0

    def value(self,s,t,tick,cache=None):
        if not math.isfinite(t) or not s.anchor.time<=t<=s.time:
            raise ValueError('Committed reference outside represented history')
        if t==s.anchor.time:return s.anchor.reference
        if cache is None:
            amount=0.;elapsed=t-s.anchor.time
            for dx,age,S0 in self.source_points(s.anchor,tick):
                amount+=dx*self.gamma*S0*elapsed/(math.sqrt(elapsed+age)+math.sqrt(age))
            base=s.anchor.reference+amount/.95
        else:base=cache.value(self,s,t,tick)
        future=0.
        for frame in s.future:
            if frame.begin>=t:continue
            if t>frame.end:
                for dx,age,S0 in self.frame_points(frame,tick):
                    future+=dx*self.gamma*S0*math.sqrt(t-frame.end+age)
            else:
                duration=frame.end-frame.begin
                high=math.sqrt(t-frame.begin);half=high/2
                speed=(frame.right-frame.left)/duration
                for node,w in self.nodes:
                    tick();u=half*(1+node)
                    f=min(1.,max(0.,((t-frame.begin)-u*u)/duration))
                    theta=frame.theta0+(frame.theta1-frame.theta0)*f
                    S0=self.seed.smax*((.405-theta)/self.seed.range)**self.seed.alpha
                    dx=half*w*2*u*speed
                    future+=dx*self.gamma*S0*u
        return base+future/.95

    def enclosure(self,s,t,tick,cache):
        t=t if isinstance(t,I) else I(t)
        if t.lo<decimal(s.anchor.time) or t.hi>decimal(s.time):raise WorkLimit('Committed enclosure time range')
        if hasattr(cache,'enclosure'):value=cache.enclosure(self,s,t,tick)
        else:
            elapsed=t-s.anchor.time;elapsed=I(max(D(0),elapsed.lo),max(D(0),elapsed.hi));value=I(s.anchor.reference)
            for dx,age,S0 in cache.points:
                tick();value+=I(dx)*self.gamma*S0*elapsed/((elapsed+age)**D('.5')+I(age)**D('.5'))/.95
        for frame in s.future:
            if t.hi<=decimal(frame.begin):continue
            if t.lo>=decimal(frame.end):
                for dx,age,S0 in self.frame_points(frame,tick):
                    value+=I(dx)*self.gamma*S0*(t-frame.end+age)**D('.5')/.95
            elif t.hi<=decimal(frame.end) and t.lo>=decimal(frame.begin):
                tau=t-frame.begin;speed=(frame.right-frame.left)/(frame.end-frame.begin)
                for node,w in self.nodes:
                    tick();v=I((node+1)/2);u=(tau**D('.5'))*v
                    f=(tau-u*u)/(frame.end-frame.begin);f=I(max(D(0),f.lo),min(D(1),f.hi))
                    theta=I(frame.theta0)+(frame.theta1-frame.theta0)*f
                    S0=I(self.seed.smax)*((I(.405)-theta)/self.seed.range)**decimal(self.seed.alpha)
                    value+=I(w)*speed*tau*v*self.gamma*S0*u/.95
            else:raise WorkLimit('Committed source enclosure crosses material boundary')
        return value
