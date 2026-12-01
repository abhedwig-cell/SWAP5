"""Self-contained selected static-growth common-reference component.

This owns reference/material state only. It accepts no physical water step;
extensions describe prescribed paths pending qualification of the water owner.
"""
from dataclasses import dataclass,asdict
import hashlib
import json
import math
from science03_unified_contact import Birth,State
from science03_unified_phase import PhaseModel
from science03_contact_memory import encoded
from science03_common_contact import GAUSS
from science03_coupled_path import WorkLimit


@dataclass(frozen=True)
class FutureMaterial:
    begin:float
    end:float
    theta0:float
    theta1:float
    left:float
    right:float
    reference_law:str='COMMON_ANCHORED_HISTORY'

    def born(self,x):
        if x==self.left:return self.begin
        if x==self.right:return self.end
        return self.begin+(self.end-self.begin)*(x-self.left)/(self.right-self.left)

    def theta_at_birth(self,x):
        return self.theta0+(self.theta1-self.theta0)*(x-self.left)/(self.right-self.left)


@dataclass(frozen=True)
class ReferenceHistory:
    anchor:State
    future:tuple[FutureMaterial,...]=()
    revision:int=0

    @property
    def time(self):return self.future[-1].end if self.future else self.anchor.time

    @property
    def theta(self):return self.future[-1].theta1 if self.future else self.anchor.theta

    @property
    def level(self):return self.future[-1].right if self.future else self.anchor.level


class ReferenceOwner:
    tag=b'S3R00001'

    def __init__(self,soil,calibration,anchor_sha256,nodes=GAUSS):
        self.seed=PhaseModel(soil,calibration)
        if not (type(anchor_sha256) is str and len(anchor_sha256)==64
                and all(c in '0123456789abcdef' for c in anchor_sha256)):
            raise ValueError('Expected immutable physical-anchor identity')
        if not(self.seed.alpha>0 and self.seed.smax>=0):raise ValueError('Reference source premise')
        self.anchor_sha256=anchor_sha256;self.nodes=tuple(tuple(v) for v in nodes)
        if not(self.nodes and len(self.nodes)<=32 and all(-1<x<1 and w>0 for x,w in self.nodes)):
            raise ValueError('Reference quadrature domain')
        self.gamma=.4*math.sqrt(.95)

    def identity(self):
        return dict(component='STATIC_GROWING_COMMON_REFERENCE_HISTORY_V1',native=self.tag.decode(),
            source=self.seed.soil.identity(),calibration=self.seed.calibration,
            anchor_sha256=self.anchor_sha256,F=.95,capacity=.05,gamma=self.gamma,
            normalized_range=self.seed.range,quadrature=self.nodes,
            prefix_reference='Supplied frozen linear material maps at anchor',
            future_reference='Reconstruct common analytic-time history at actual material birth',
            scope='Reference component only, fully surviving anchor and subsequent strictly growing support')

    def validate(self,s,tick):
        if type(s) is not ReferenceHistory or type(s.anchor) is not State:
            raise ValueError('Complete reference history required')
        if hashlib.sha256(encoded(asdict(s.anchor))).hexdigest()!=self.anchor_sha256:
            raise ValueError('Reference physical anchor differs')
        # The unchanged native anchor check performs one soil query and one
        # material validation per prefix frame. Charge those before calling.
        tick()
        for _ in s.anchor.cohorts:tick()
        self.seed.validate(s.anchor)
        if not(s.anchor.time==.5 and .385<s.anchor.theta<.405 and s.anchor.capacity==.05
               and s.anchor.reference>0 and s.anchor.cohorts):
            raise ValueError('Selected active static anchor required')
        if type(s.revision) is not int or s.revision!=len(s.future) or len(s.future)>4096:
            raise ValueError('Reference history bounds')
        t,theta,height=s.anchor.time,s.anchor.theta,s.anchor.level
        for frame in s.future:
            tick()
            if type(frame) is not FutureMaterial or frame.reference_law!='COMMON_ANCHORED_HISTORY':
                raise ValueError('Unknown future material reference law')
            if not all(math.isfinite(x) for x in (frame.begin,frame.end,frame.theta0,frame.theta1,frame.left,frame.right)):
                raise ValueError('Nonfinite future material')
            if not(frame.begin==t<frame.end<=1.3 and frame.theta0==theta<.405 and theta<=frame.theta1<=.405
                   and frame.left==height<frame.right<=1.):
                raise ValueError('Static growing material continuity required')
            t,theta,height=frame.end,frame.theta1,frame.right

    def initial(self,anchor):
        s=ReferenceHistory(anchor);_,tick=self.budget(20000);self.validate(s,tick);return s

    @staticmethod
    def budget(cap):
        if type(cap) is not int or not 1<=cap<=20000:raise ValueError('Reference work cap')
        used=[0]
        def tick():
            used[0]+=1
            if used[0]>cap:raise WorkLimit('Reference-history material work limit')
        return used,tick

    def value(self,s,t,tick):
        # Validated callers may query earlier births using the same immutable
        # completed history. Sources born after t contribute exactly zero.
        if not math.isfinite(t) or not s.anchor.time<=t<=s.time:
            raise ValueError('Reference evaluation outside represented history')
        if t==s.anchor.time:return s.anchor.reference
        amount=0.
        for frame in s.anchor.cohorts:
            for node,weight in self.nodes:
                tick();x=(frame.left+frame.right)/2+(frame.right-frame.left)*node/2
                f=frame.fraction(x);born=frame.born(x)
                theta=frame.theta0+(frame.theta1-frame.theta0)*f
                S0=self.seed.smax*((.405-theta)/self.seed.range)**self.seed.alpha
                difference=(t-s.anchor.time)/(math.sqrt(t-born)+math.sqrt(s.anchor.time-born))
                amount+=weight*(frame.right-frame.left)/2*self.gamma*S0*difference
        for frame in s.future:
            if frame.begin>=t:continue
            duration=frame.end-frame.begin
            low=math.sqrt(max(0.,t-frame.end));high=math.sqrt(t-frame.begin);half=(high-low)/2
            speed=(frame.right-frame.left)/duration
            for node,weight in self.nodes:
                tick();u=low+half*(1+node)
                # Relative age avoids reconstructing an absolute birth clock
                # before its fraction is needed.
                f=min(1.,max(0.,((t-frame.begin)-u*u)/duration))
                theta=frame.theta0+(frame.theta1-frame.theta0)*f
                S0=self.seed.smax*((.405-theta)/self.seed.range)**self.seed.alpha
                dx=half*weight*2*u*speed
                amount+=dx*self.gamma*S0*u
        return s.anchor.reference+amount/.95

    def reference(self,s,t=None,cap=20000):
        used,tick=self.budget(cap);self.validate(s,tick)
        value=self.value(s,s.time if t is None else t,tick)
        return value,dict(work_evaluations=used[0],work_cap=cap)

    def birth_reference(self,s,index,x,cap=20000):
        used,tick=self.budget(cap);self.validate(s,tick)
        if type(index) is not int or not 0<=index<len(s.anchor.cohorts)+len(s.future):
            raise ValueError('Material index')
        count=len(s.anchor.cohorts)
        frame=s.anchor.cohorts[index] if index<count else s.future[index-count]
        if not math.isfinite(x) or not frame.left<=x<=frame.right:raise ValueError('Material coordinate')
        if index<count:
            tick();f=frame.fraction(x)
            value=frame.reference0+(frame.reference1-frame.reference0)*f
        else:value=self.value(s,frame.born(x),tick)
        return value,dict(work_evaluations=used[0],work_cap=cap)

    def extend_prescribed(self,s,end,theta,level,cap=20000):
        used,tick=self.budget(cap);self.validate(s,tick)
        frame=FutureMaterial(s.time,end,s.theta,theta,s.level,level)
        candidate=ReferenceHistory(s.anchor,s.future+(frame,),s.revision+1)
        self.validate(candidate,tick)
        value=self.value(candidate,candidate.time,tick)
        info=dict(work_evaluations=used[0],work_cap=cap)
        info.update(reference=value,accepted_water_step=False)
        return candidate,info

    def native(self,s):
        self.reference(s) # Bounded source reconstruction must be possible.
        body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return self.tag+hashlib.sha256(body).digest()+body

    def restore(self,data):
        if not 40<=len(data)<=8000000 or data[:8]!=self.tag:raise ValueError('Reference native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Reference native checksum')
        value=json.loads(data[40:])
        if set(value)!={'identity','state'} or encoded(value['identity'])!=encoded(self.identity()):
            raise ValueError('Reference native identity')
        state=value['state']
        if set(state)!={'anchor','future','revision'}:raise ValueError('Reference native fields')
        anchor=state['anchor']
        s=ReferenceHistory(State(**dict(anchor,cohorts=tuple(Birth(**b) for b in anchor['cohorts']))),
            tuple(FutureMaterial(**f) for f in state['future']),state['revision'])
        self.reference(s)
        return s
