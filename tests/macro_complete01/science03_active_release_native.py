"""Typed active absorption epoch after the qualified integrated first release.

Selected process owner only. Physical wet history and closed absorption history
remain in the parent state; activation age and active reference are separate.
"""
from dataclasses import dataclass,asdict
import hashlib
import hmac
import json
import math
import secrets
from science03_closed_fill_phase import FilledState,ClosedEpoch,WetSaturated
from science03_reference_history import ReferenceHistory,FutureMaterial
from science03_unified_contact import State,Birth
from science03_contact_memory import encoded
from science03_integrated_release import IntegratedRelease
from science03_coupled_path import WorkLimit


@dataclass(frozen=True)
class ActivationBirth:
    begin:float
    end:float
    theta0:float
    theta1:float
    left:float
    right:float


@dataclass(frozen=True)
class AbsorptionEpoch:
    begin:float
    theta_activation:float
    inherited_level:float
    reference:float
    births:tuple[ActivationBirth,...]


@dataclass(frozen=True)
class ActiveState:
    time:float
    head:float
    theta:float
    matrix:float
    macro:float
    boundary:float
    inflow:float
    exchange:float
    epoch:AbsorptionEpoch
    parent:FilledState
    revision:int
    phase:str='ABSORBING'


class ObservedRelease(IntegratedRelease):
    def rate(self,b,f):
        self.active_progress=dict(active_counter=b['K'],fraction=f,deficit=b['d'])
        return super().rate(b,f)


class ActiveReleaseOwner:
    tag=b'S3A00001'

    def __init__(self,parent_owner):
        self.parent_owner=parent_owner;self.reference=parent_owner.reference

    def identity(self):
        return dict(native=self.tag.decode(),parent=self.parent_owner.identity(),
            law='SELECTED_INTEGRATED_FIRST_RELEASE_ACTIVE_ABSORPTION_EPOCH_V1',
            forcing_event='At parent.time boundary head changes from+.5to-.5; inflow remains.05',
            inherited_wet='Original physical wet births retained; absorption activation age starts at event, S0_activation=0,Tbirth_active=0',
            new_wet='Actual linear birth geometry/theta; nonlinear common finite8source reference at actual birth',
            clocks='Independent zero-origin active reference and immutable full closed theoretical history',
            supported='First integrated drainage step only; no active water continuation or general cycle admission')

    def counter(self,s,tick):
        b=s.epoch.births[0];o=self.reference
        d=.405-b.theta1;width=b.right-b.left;dt=b.end-b.begin;moment=0.
        for node,w in o.nodes:
            tick();v=(node+1)/2;moment+=w*v*v*(1-v*v)**o.seed.alpha
        A=o.gamma*o.seed.smax/o.seed.range**o.seed.alpha
        return A/.95*width*math.sqrt(dt)*d**o.seed.alpha*moment

    def birth_reference(self,s,time,tick):
        tick();b=s.epoch.births[0]
        if not math.isfinite(time) or not b.begin<=time<=b.end:raise ValueError('Active birth reference time')
        if time==b.begin:return 0.
        if time==b.end:return s.epoch.reference
        return s.epoch.reference*((time-b.begin)/(b.end-b.begin))**(self.reference.seed.alpha+1.5)

    def validate(self,s,tick):
        if type(s) is not ActiveState or type(s.epoch) is not AbsorptionEpoch or type(s.parent) is not FilledState:
            raise ValueError('Complete typed active/closed physical state required')
        self.parent_owner.validate(s.parent,tick);e=s.epoch;p=s.parent
        if not all(math.isfinite(x) for x in (s.time,s.head,s.theta,s.matrix,s.macro,s.boundary,s.inflow,s.exchange,
                e.begin,e.theta_activation,e.inherited_level,e.reference)):
            raise ValueError('Nonfinite active epoch state')
        if not(s.phase=='ABSORBING' and len(e.births)==1 and e.begin==p.time<s.time<=1.3
                and e.theta_activation==.405 and e.inherited_level==p.macro/.05
                and type(s.revision) is int and s.revision==p.revision+1
                and .385<s.theta<.405 and -10<s.head<0 and 0<s.macro<.05):
            raise ValueError('Selected first active epoch domain')
        b=e.births[0];tick()
        if type(b) is not ActivationBirth or not all(math.isfinite(x) for x in asdict(b).values()):
            raise ValueError('Finite typed activation birth frame')
        if not(b.begin==e.begin and b.end==s.time and b.theta0==.405 and b.theta1==s.theta
                and b.left==e.inherited_level<b.right==s.macro/.05<1.):
            raise ValueError('Active physical birth/stock continuity')
        if e.reference!=self.counter(s,tick):raise ValueError('Active nonlinear source counter differs')
        c=self.parent_owner.water.coefficients;d=.405-s.theta
        if s.head!=-d/(c[41]+c[40]*d) or s.matrix!=.95*s.theta:
            raise ValueError('Same-state active pressure/storage differs')
        tick();native=self.parent_owner.water.soil.evaluate(s.head)[0]
        if abs(native-s.theta)>2e-14:raise ValueError('Original native active retention differs')
        dt=s.time-p.time;mean=0.;term=1.;r=c[40]*d/c[41]
        if not 0<r<.1:raise ValueError('Selected active rational retention domain')
        for k in range(16):tick();mean+=term/(k+2);term*=-r
        B=dt*.001*(-.5+d/c[41]*mean)
        if max(abs((s.boundary-p.boundary)-B),
               abs(s.matrix-p.matrix-(s.boundary-p.boundary)-(s.exchange-p.exchange)),
               abs(s.macro-p.macro-(s.inflow-p.inflow)+(s.exchange-p.exchange)),
               abs((s.inflow-p.inflow)-.05*dt))>2e-14:
            raise ValueError('Separate active water/forcing inventory differs')
        a=p.closed.history.anchor
        if max(abs(s.matrix-a.matrix-(s.boundary-a.boundary)-s.exchange),
               abs(s.macro-a.macro-s.inflow+s.exchange),abs(s.inflow-.05*(s.time-a.time)))>2e-14:
            raise ValueError('Cumulative active/closed water inventory differs')

    def release(self,old,end,cap=20000):
        if type(old) is not FilledState:raise WorkLimit('Active water continuation not yet qualified; activation must not reset')
        used,tick=self.reference.budget(cap);model=None
        try:
            model=ObservedRelease(self.parent_owner,old,end,tick,24,16)
            candidate,info=model.solve(used)
            b=candidate['active_source']
            epoch=AbsorptionEpoch(old.time,.405,old.macro/.05,candidate['active_reference'],
                (ActivationBirth(*(b[k] for k in ('begin','end','theta0','theta1','left','right'))),))
            state=ActiveState(*(candidate[k] for k in ('time','head','theta','matrix','macro','boundary','inflow','exchange')),
                epoch,old,old.revision+1)
            self.validate(state,tick)
        except WorkLimit as exc:
            exc.work=used[0];exc.active_progress=getattr(model,'active_progress',{})
            exc.rate_queries=getattr(model,'rate_queries',0);exc.age_root_queries=getattr(model,'age_root_queries',0)
            raise
        return state,dict(root=info,work=used[0],selected_active_native_state=True,
            closed_history_and_physical_wet_births_retained=True,
            active_water_continuation_qualified=False)

    def native(self,s):
        _,tick=self.reference.budget(20000);self.validate(s,tick)
        body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return self.tag+hashlib.sha256(body).digest()+body

    def restore(self,data):
        if not 40<=len(data)<=8000000 or data[:8]!=self.tag:raise ValueError('Active native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Active native checksum')
        def unique(items):
            result={}
            for k,v in items:
                if k in result:raise ValueError('Duplicate active native field')
                result[k]=v
            return result
        v=json.loads(data[40:],object_pairs_hook=unique)
        if set(v)!={'identity','state'} or encoded(v['identity'])!=encoded(self.identity()):raise ValueError('Active native identity')
        def fields(value,kind):
            if set(value)!=set(kind.__dataclass_fields__):raise ValueError('Missing or foreign typed active native fields')
        s=v['state'];fields(s,ActiveState);e=s['epoch'];fields(e,AbsorptionEpoch)
        for b in e['births']:fields(b,ActivationBirth)
        p=s['parent'];fields(p,FilledState);c=p['closed'];fields(c,ClosedEpoch)
        h=c['history'];fields(h,ReferenceHistory);a=h['anchor'];fields(a,State)
        for b in a['cohorts']:fields(b,Birth)
        for f in h['future']:fields(f,FutureMaterial)
        for f in p['wet_saturated']:fields(f,WetSaturated)
        a=State(**dict(a,cohorts=tuple(Birth(**b) for b in a['cohorts'])))
        h=ReferenceHistory(a,tuple(FutureMaterial(**f) for f in h['future']),h['revision'])
        c=ClosedEpoch(**dict(c,history=h));p=FilledState(**dict(p,closed=c,wet_saturated=tuple(WetSaturated(**f) for f in p['wet_saturated'])))
        e=AbsorptionEpoch(**dict(e,births=tuple(ActivationBirth(**b) for b in e['births'])))
        state=ActiveState(**dict(s,epoch=e,parent=p))
        _,tick=self.reference.budget(20000);self.validate(state,tick)
        return state


class ActiveSession:
    def __init__(self,owner,state):
        self.owner,self.state=owner,state;self.key=secrets.token_bytes(32);self.sequence=0

    def bytes(self):
        return self.owner.native(self.state) if type(self.state) is ActiveState else self.owner.parent_owner.native(self.state)

    def propose(self,end,cap=20000):
        base=hashlib.sha256(encoded(asdict(self.state))).hexdigest()
        state,info=self.owner.release(self.state,end,cap)
        body=encoded(dict(base=base,sequence=self.sequence,state=asdict(state),info=info))
        return state,info,base,self.sequence,hmac.digest(self.key,body,'sha256')

    def commit(self,p):
        state,info,base,sequence,seal=p
        body=encoded(dict(base=base,sequence=sequence,state=asdict(state),info=info))
        if not hmac.compare_digest(seal,hmac.digest(self.key,body,'sha256')) or sequence!=self.sequence or base!=hashlib.sha256(encoded(asdict(self.state))).hexdigest():
            raise ValueError('Foreign, altered, stale or consumed active proposal')
        self.state=state;self.sequence+=1
        return state
