"""Selected two-frame active native owner; one original absorption activation."""
from dataclasses import dataclass,asdict
import hashlib
import hmac
import json
import math
import secrets
from audit_science03_active_reference_error import gauss
from science03_active_release_native import ActiveState,AbsorptionEpoch,ActivationBirth
from science03_closed_fill_phase import FilledState,ClosedEpoch,WetSaturated
from science03_reference_history import ReferenceHistory,FutureMaterial
from science03_unified_contact import State,Birth
from science03_contact_memory import encoded
from science03_active_continuation import ActiveContinuation
from science03_coupled_path import WorkLimit


@dataclass(frozen=True)
class ContinuedBirth:
    begin:float
    end:float
    theta0:float
    theta1:float
    left:float
    right:float
    reference0:float
    reference1:float


@dataclass(frozen=True)
class ContinuedState:
    time:float
    head:float
    theta:float
    matrix:float
    macro:float
    boundary:float
    inflow:float
    exchange:float
    activation_time:float
    active_reference:float
    source:ContinuedBirth
    previous:ActiveState
    revision:int
    phase:str='ABSORBING'


class ObservedContinuation(ActiveContinuation):
    def rate(self,b,L,f,old_active):
        self.active_progress=dict(existing_reference=self.T0,clock_derivative_bound=L,endpoint_deficit=b['d'],fraction=f)
        return super().rate(b,L,f,old_active)


class ContinuedOwner:
    tag=b'S3A00002'

    def __init__(self,first_owner):
        self.first_owner=first_owner;self.reference=first_owner.reference

    def identity(self):
        return dict(native=self.tag.decode(),first_active=self.first_owner.identity(),
            law='SELECTED_INTEGRATED_TWO_FRAME_ORIGINAL_ACTIVE_HISTORY_V1',
            clock='Same activation; recentered completed8source increments and nonlinear current8partial source. Actual common Tbirth at every new material birth; no affine physical clock.',
            parent='Complete immutable first-active/physical-saturated/closed-source history retained once',
            scope='One qualified continuation from first-active state; further active steps and general cycles require additional qualification')

    def value_fraction(self,s,f,tick):
        if not math.isfinite(f) or not 0<=f<=1:raise ValueError('Continued reference fraction')
        old=s.previous;b=s.source;o=self.reference;first=old.epoch.births[0]
        value=old.epoch.reference
        if f==0:return value
        tau=b.end-b.begin;elapsed=tau*f;duration=first.end-first.begin;width=first.right-first.left
        d0=.405-old.theta;d1=.405-s.theta
        for node,w in o.nodes:
            tick();v=(node+1)/2;age=duration*v*v
            coefficient=width*w*v*o.gamma*o.seed.smax*(d0*(1-v*v)/o.seed.range)**o.seed.alpha/.95
            value+=coefficient*elapsed/(math.sqrt(age+elapsed)+math.sqrt(age))
        amount=0.
        for node,w in o.nodes:
            tick();v=(node+1)/2;birth_deficit=d0+(d1-d0)*f*(1-v*v)
            amount+=w*v*v*o.seed.smax*(birth_deficit/o.seed.range)**o.seed.alpha
        return value+o.gamma/.95*(b.right-b.left)*math.sqrt(tau)*f**1.5*amount

    def validate(self,s,tick):
        if type(s) is not ContinuedState or type(s.source) is not ContinuedBirth or type(s.previous) is not ActiveState:
            raise ValueError('Complete continued active state required')
        old=s.previous;self.first_owner.validate(old,tick);b=s.source
        if not all(math.isfinite(x) for x in (s.time,s.head,s.theta,s.matrix,s.macro,s.boundary,s.inflow,s.exchange,s.activation_time,s.active_reference,*asdict(b).values())):
            raise ValueError('Nonfinite continued active state')
        if not(s.phase=='ABSORBING' and s.activation_time==old.epoch.begin and old.time<s.time<=1.3
                and type(s.revision) is int and s.revision==old.revision+1 and -10<s.head<0 and .385<s.theta<.405
                and b.begin==old.time and b.end==s.time and b.theta0==old.theta and b.theta1==s.theta
                and b.left==old.macro/.05<b.right==s.macro/.05<1.
                and b.reference0==old.epoch.reference and b.reference1==s.active_reference):
            raise ValueError('Same activation/physical birth/source continuity required')
        if s.active_reference!=self.value_fraction(s,1.,tick):raise ValueError('Continued original nonlinear active counter differs')
        c=self.first_owner.parent_owner.water.coefficients;d=.405-s.theta
        if s.head!=-d/(c[41]+c[40]*d) or s.matrix!=.95*s.theta:raise ValueError('Same-state continued pressure/storage differs')
        tick();native=self.first_owner.parent_owner.water.soil.evaluate(s.head)[0]
        if abs(native-s.theta)>2e-14:raise ValueError('Native continued retention differs')
        dt=s.time-old.time;d0=.405-old.theta;B=0.
        for x,w in gauss(16):
            tick();dd=d0+(d-d0)*(x+1)/2;H=dd/(c[41]+c[40]*dd)
            B+=dt*w/2*.001*(-.5+H)
        if max(abs((s.boundary-old.boundary)-B),
               abs(s.matrix-old.matrix-(s.boundary-old.boundary)-(s.exchange-old.exchange)),
               abs(s.macro-old.macro-(s.inflow-old.inflow)+(s.exchange-old.exchange)),
               abs(s.inflow-old.inflow-.05*dt))>2e-14:raise ValueError('Separate continued water/forcing inventory differs')
        a=old.parent.closed.history.anchor
        if max(abs(s.matrix-a.matrix-(s.boundary-a.boundary)-s.exchange),
               abs(s.macro-a.macro-s.inflow+s.exchange),abs(s.inflow-.05*(s.time-a.time)))>2e-14:
            raise ValueError('Complete continued period inventory differs')

    def advance(self,old,end,cap=20000):
        if type(old) is not ActiveState:raise WorkLimit('Further active history not yet qualified; existing activation must not reset')
        used,tick=self.reference.budget(cap);model=None
        try:
            model=ObservedContinuation(self.first_owner,old,end,tick,24,16)
            candidate,info=model.solve(used);b=candidate['source_frame']
            source=ContinuedBirth(*(b[k] for k in ('begin','end','theta0','theta1','left','right','reference0','reference1')))
            state=ContinuedState(*(candidate[k] for k in ('time','head','theta','matrix','macro','boundary','inflow','exchange','activation_time','active_reference')),
                source,old,old.revision+1)
            self.validate(state,tick)
        except WorkLimit as exc:
            exc.work=used[0];exc.active_progress=getattr(model,'active_progress',{})
            exc.rate_queries=getattr(model,'rate_queries',0);exc.age_queries=getattr(model,'age_queries',0)
            raise
        return state,dict(root=info,work=used[0],selected_native_followup=True,
            original_activation_preserved=state.activation_time==old.epoch.begin,complete_previous_physical_history_unchanged=state.previous==old)

    def native(self,s):
        _,tick=self.reference.budget(20000);self.validate(s,tick)
        body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return self.tag+hashlib.sha256(body).digest()+body

    def restore(self,data):
        if not 40<=len(data)<=8000000 or data[:8]!=self.tag:raise ValueError('Continued active native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Continued active native checksum')
        def unique(items):
            result={}
            for k,v in items:
                if k in result:raise ValueError('Duplicate continued native field')
                result[k]=v
            return result
        value=json.loads(data[40:],object_pairs_hook=unique)
        if set(value)!={'identity','state'} or encoded(value['identity'])!=encoded(self.identity()):raise ValueError('Continued active native identity')
        def fields(v,kind):
            if set(v)!=set(kind.__dataclass_fields__):raise ValueError('Missing or foreign typed continued native fields')
        s=value['state'];fields(s,ContinuedState);fields(s['source'],ContinuedBirth)
        previous=s['previous'];fields(previous,ActiveState);epoch=previous['epoch'];fields(epoch,AbsorptionEpoch)
        for b in epoch['births']:fields(b,ActivationBirth)
        parent=previous['parent'];fields(parent,FilledState);closed=parent['closed'];fields(closed,ClosedEpoch)
        history=closed['history'];fields(history,ReferenceHistory);anchor=history['anchor'];fields(anchor,State)
        for b in anchor['cohorts']:fields(b,Birth)
        for f in history['future']:fields(f,FutureMaterial)
        for f in parent['wet_saturated']:fields(f,WetSaturated)
        anchor=State(**dict(anchor,cohorts=tuple(Birth(**b) for b in anchor['cohorts'])))
        history=ReferenceHistory(anchor,tuple(FutureMaterial(**f) for f in history['future']),history['revision'])
        closed=ClosedEpoch(**dict(closed,history=history));parent=FilledState(**dict(parent,closed=closed,wet_saturated=tuple(WetSaturated(**f) for f in parent['wet_saturated'])))
        epoch=AbsorptionEpoch(**dict(epoch,births=tuple(ActivationBirth(**b) for b in epoch['births'])))
        previous=ActiveState(**dict(previous,parent=parent,epoch=epoch))
        state=ContinuedState(**dict(s,previous=previous,source=ContinuedBirth(**s['source'])))
        _,tick=self.reference.budget(20000);self.validate(state,tick)
        return state


class ContinuedSession:
    def __init__(self,owner,state):
        self.owner,self.state=owner,state;self.key=secrets.token_bytes(32);self.sequence=0

    def bytes(self):
        return self.owner.native(self.state) if type(self.state) is ContinuedState else self.owner.first_owner.native(self.state)

    def propose(self,end,cap=20000):
        base=hashlib.sha256(encoded(asdict(self.state))).hexdigest();state,info=self.owner.advance(self.state,end,cap)
        body=encoded(dict(base=base,sequence=self.sequence,state=asdict(state),info=info))
        return state,info,base,self.sequence,hmac.digest(self.key,body,'sha256')

    def commit(self,p):
        state,info,base,sequence,seal=p;body=encoded(dict(base=base,sequence=sequence,state=asdict(state),info=info))
        if not hmac.compare_digest(seal,hmac.digest(self.key,body,'sha256')) or sequence!=self.sequence or base!=hashlib.sha256(encoded(asdict(self.state))).hexdigest():
            raise ValueError('Foreign, altered, stale or consumed continued proposal')
        self.state=state;self.sequence+=1
        return state
