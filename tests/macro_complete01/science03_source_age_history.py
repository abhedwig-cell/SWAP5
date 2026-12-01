"""Explicit anchor-age source rule; immutable preparation, no native cache.

Old material sources use sqrt(age at anchor); new strip geometry and birth
reference semantics are unchanged. Cache hits reuse only immutable sources.
"""
import hashlib
import math
from science03_reference_history import ReferenceOwner
from science03_contact_memory import encoded


SOURCE_GAUSS32=(
    (-0.9972638618494816, 0.007018610009470136),
    (-0.9856115115452684, 0.01627439473090571),
    (-0.9647622555875064, 0.02539206530926214),
    (-0.9349060759377397, 0.03427386291302141),
    (-0.8963211557660521, 0.042835898022226704),
    (-0.84936761373257, 0.050998059262376154),
    (-0.7944837959679424, 0.05868409347853558),
    (-0.7321821187402897, 0.06582222277636195),
    (-0.6630442669302152, 0.07234579410884862),
    (-0.5877157572407623, 0.07819389578707044),
    (-0.5068999089322294, 0.08331192422694672),
    (-0.42135127613063533, 0.08765209300440374),
    (-0.33186860228212767, 0.0911738786957639),
    (-0.23928736225213706, 0.09384439908080454),
    (-0.1444719615827965, 0.09563872007927485),
    (-0.04830766568773831, 0.09654008851472785),
    (0.04830766568773831, 0.09654008851472785),
    (0.1444719615827965, 0.09563872007927485),
    (0.23928736225213706, 0.09384439908080454),
    (0.33186860228212767, 0.0911738786957639),
    (0.42135127613063533, 0.08765209300440374),
    (0.5068999089322294, 0.08331192422694672),
    (0.5877157572407623, 0.07819389578707044),
    (0.6630442669302152, 0.07234579410884862),
    (0.7321821187402897, 0.06582222277636195),
    (0.7944837959679424, 0.05868409347853558),
    (0.84936761373257, 0.050998059262376154),
    (0.8963211557660521, 0.042835898022226704),
    (0.9349060759377397, 0.03427386291302141),
    (0.9647622555875064, 0.02539206530926214),
    (0.9856115115452684, 0.01627439473090571),
    (0.9972638618494816, 0.007018610009470136),
)


class AgeSources:
    def __init__(self,owner,state,tick):
        owner.validate(state,tick)
        self.identity=hashlib.sha256(encoded(owner.identity())).hexdigest()
        self.anchor=state.anchor
        self.points=tuple(owner.source_points(state.anchor,tick))
        self.values={}
        self.gamma=owner.gamma

    def value(self,owner,state,t,tick):
        if self.identity!=hashlib.sha256(encoded(owner.identity())).hexdigest() or state.anchor!=self.anchor:
            raise ValueError('Prepared source identity differs')
        if t not in self.values:
            elapsed=t-self.anchor.time;amount=0.
            if elapsed<0:raise ValueError('Source clock precedes anchor')
            if elapsed:
                for dx,age,S0 in self.points:
                    tick();amount+=dx*self.gamma*S0*elapsed/(math.sqrt(elapsed+age)+math.sqrt(age))
            self.values[t]=self.anchor.reference+amount/.95
        return self.values[t]


class SourceAgeOwner(ReferenceOwner):
    def __init__(self,*args,source_nodes=SOURCE_GAUSS32,**kwargs):
        super().__init__(*args,**kwargs);self.source_nodes=tuple(tuple(x) for x in source_nodes)
        if not(1<=len(self.source_nodes)<=64 and all(-1<x<1 and w>0 for x,w in self.source_nodes)):
            raise ValueError('Anchor-age source quadrature')

    def identity(self):
        result=super().identity();result['old_source_rule']='SQRT_AGE_AT_IMMUTABLE_ANCHOR'
        result['old_source_quadrature']=self.source_nodes
        return result

    def source_points(self,anchor,tick):
        for b in anchor.cohorts:
            low=math.sqrt(anchor.time-b.born(b.right));high=math.sqrt(anchor.time-b.born(b.left));half=(high-low)/2
            for node,w in self.source_nodes:
                tick();u=low+half*(1+node)
                f=min(b.last,max(b.first,((anchor.time-b.begin)-u*u)/(b.end-b.begin)))
                theta=b.theta0+(b.theta1-b.theta0)*f
                S0=self.seed.smax*((.405-theta)/self.seed.range)**self.seed.alpha
                yield half*w*2*u*b.speed(f),u*u,S0

    def prepare(self,s,tick):return AgeSources(self,s,tick)

    def value(self,s,t,tick,cache=None):
        if not math.isfinite(t) or not s.anchor.time<=t<=s.time:
            raise ValueError('Reference evaluation outside represented history')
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
            duration=frame.end-frame.begin
            low=math.sqrt(max(0.,t-frame.end));high=math.sqrt(t-frame.begin);half=(high-low)/2
            speed=(frame.right-frame.left)/duration
            for node,w in self.nodes:
                tick();u=low+half*(1+node)
                f=min(1.,max(0.,((t-frame.begin)-u*u)/duration))
                theta=frame.theta0+(frame.theta1-frame.theta0)*f
                S0=self.seed.smax*((.405-theta)/self.seed.range)**self.seed.alpha
                dx=half*w*2*u*speed
                future+=dx*self.gamma*S0*u
        return base+future/.95
