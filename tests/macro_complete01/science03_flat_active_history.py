"""Flat original-law active history for targeted time/source refinement.

One physical/closed parent, one activation, chronological material recipes and
actual signed increments. Counter values are reconstructible positive finite
source sums; stored endpoint values never replace a nonlinear birth history.
"""
from dataclasses import dataclass,asdict
import hashlib
import hmac
import json
import math
import secrets
from types import SimpleNamespace
from audit_science03_active_reference_error import gauss
from science03_closed_fill_phase import FilledState,ClosedEpoch,WetSaturated
from science03_reference_history import ReferenceHistory,FutureMaterial
from science03_unified_contact import State,Birth
from science03_integrated_release import IntegratedRelease
from science03_temporal_invariant import temporal_proof,check_head
from science03_contact_memory import encoded
from science03_coupled_path import WorkLimit


@dataclass(frozen=True)
class HistoryFrame:
    begin:float
    end:float
    theta0:float
    theta1:float
    left:float
    right:float
    boundary:float
    exchange:float


@dataclass(frozen=True)
class FlatEpoch:
    begin:float
    theta_activation:float
    inherited_level:float
    reference:float
    births:tuple[HistoryFrame,...]


@dataclass(frozen=True)
class FlatState:
    time:float
    head:float
    theta:float
    matrix:float
    macro:float
    boundary:float
    inflow:float
    exchange:float
    epoch:FlatEpoch
    parent:FilledState
    revision:int
    phase:str='ABSORBING'


class FlatOwner:
    tag=b'S3H00003'

    def __init__(self,parent_owner,active_nodes=None):
        self.parent_owner=parent_owner;base=parent_owner.reference
        nodes=base.nodes if active_nodes is None else tuple(tuple(x) for x in active_nodes)
        if not(1<=len(nodes)<=64 and all(-1<x<1 and w>0 for x,w in nodes) and abs(sum(w for x,w in nodes)-2)<1e-12):
            raise ValueError('Positive normalized active material quadrature required')
        self.reference=SimpleNamespace(seed=base.seed,gamma=base.gamma,nodes=nodes,budget=base.budget)

    def identity(self):
        return dict(native=self.tag.decode(),parent=self.parent_owner.identity(),
            law='SELECTED_FLAT_ORIGINAL_ACTIVE_MATERIAL_HISTORY_V1',
            source='Positive finite sqrt(end-age)material rule; partial current sources use actual nonlinear common history',
            active_material_quadrature=self.reference.nodes,
            counter='Canonical positive sum of all active material sources from zero activation; only the current counter is stored. Past birth references reconstruct from raw material history.',
            ownership='One activation and immutable physical/closed parent; no nested per-step state copies or clock resets',
            temporal_contract='SELECTED_CONTINUOUS_MAX_LAW_INVARIANT_V1',
            scope='Static surviving growing unsaturated history; targeted refinement, not production or arbitrary long-history admission')

    def points(self,b,tick):
        duration=b.end-b.begin;width=b.right-b.left;d0=.405-b.theta0;d1=.405-b.theta1;o=self.reference
        for node,w in o.nodes:
            tick();v=(node+1)/2;deficit=d0+(d1-d0)*(1-v*v)
            S0=o.seed.smax*(deficit/o.seed.range)**o.seed.alpha
            yield width*w*v*o.gamma*S0/.95,duration*v*v

    def value(self,frames,time,tick):
        result=0.;o=self.reference
        for b in frames:
            if time<=b.begin:break
            if time>=b.end:
                for coefficient,age in self.points(b,tick):result+=coefficient*math.sqrt(time-b.end+age)
            else:
                duration=b.end-b.begin;elapsed=time-b.begin;width=(b.right-b.left)*elapsed/duration
                d0=.405-b.theta0;d1=.405-b.theta1
                for node,w in o.nodes:
                    tick();v=(node+1)/2;age=elapsed*v*v;f=(elapsed-age)/duration
                    deficit=d0+(d1-d0)*f;S0=o.seed.smax*(deficit/o.seed.range)**o.seed.alpha
                    result+=width*w*v*o.gamma*S0/.95*math.sqrt(age)
                break
        return result

    def boundary_amount(self,b,tick):
        """Original integrated-path boundary rule (subclasses bind alternatives)."""
        c=self.parent_owner.water.coefficients;B=0.
        d0=.405-b.theta0;d1=.405-b.theta1;dt=b.end-b.begin
        for x,w in gauss(16):
            tick();d=d0+(d1-d0)*(x+1)/2;H=d/(c[41]+c[40]*d)
            B+=dt*w/2*.001*(-.5+H)
        return B

    def validate(self,s,tick):
        if type(s) is not FlatState or type(s.epoch) is not FlatEpoch or type(s.parent) is not FilledState:
            raise ValueError('Typed flat active history required')
        self.parent_owner.validate(s.parent,tick);e=s.epoch;p=s.parent
        if not all(math.isfinite(x) for x in (s.time,s.head,s.theta,s.matrix,s.macro,s.boundary,s.inflow,s.exchange,
                e.begin,e.theta_activation,e.inherited_level,e.reference)):
            raise ValueError('Nonfinite flat active state')
        if not(s.phase=='ABSORBING' and e.begin==p.time<s.time<=1.3 and e.theta_activation==.405
                and e.inherited_level==p.macro/.05 and 1<=len(e.births)<=4096
                and type(s.revision) is int and s.revision==p.revision+len(e.births)):
            raise ValueError('Flat activation/history domain')
        c=self.parent_owner.water.coefficients;t=p.time;theta=.405;z=p.macro/.05
        boundary=p.boundary;exchange=p.exchange
        for b in e.births:
            tick()
            if type(b) is not HistoryFrame or not all(math.isfinite(x) for x in asdict(b).values()):raise ValueError('Finite typed material frame')
            if not(b.begin==t<b.end<=s.time and b.theta0==theta and .385<b.theta1<.405
                    and b.left==z<b.right<1.):
                raise ValueError('Chronological physical/source continuity')
            d0=.405-b.theta0;d1=.405-b.theta1;dt=b.end-b.begin
            if min(-d/(c[41]+c[40]*d) for d in (d0,d1))<=-10:raise ValueError('Flat active Ksat/rational branch')
            B=self.boundary_amount(b,tick)
            if max(abs(B-b.boundary),abs(.95*(b.theta1-b.theta0)-b.boundary-b.exchange),
                    abs(.05*(b.right-b.left)-.05*dt+b.exchange))>2e-14:
                raise ValueError('Per-frame physical water/forcing inventory')
            boundary+=b.boundary;exchange+=b.exchange;t,theta,z=b.end,b.theta1,b.right
        if e.reference!=self.value(e.births,s.time,tick):raise ValueError('Canonical original source sum differs')
        if not(t==s.time and theta==s.theta and z==s.macro/.05
                and s.matrix==.95*s.theta and boundary==s.boundary and exchange==s.exchange):
            raise ValueError('Flat endpoint water/source state differs')
        d=.405-s.theta
        if s.head!=-d/(c[41]+c[40]*d):raise ValueError('Same-state flat pressure differs')
        tick();native=self.parent_owner.water.soil.evaluate(s.head)[0]
        if abs(native-s.theta)>2e-14:raise ValueError('Native flat retention differs')
        a=p.closed.history.anchor
        if max(abs(s.matrix-a.matrix-(s.boundary-a.boundary)-s.exchange),
               abs(s.macro-a.macro-s.inflow+s.exchange),abs(s.inflow-.05*(s.time-a.time)))>2e-14:
            raise ValueError('Complete flat current/closed water inventory')
        proof=temporal_proof(self.parent_owner,p,s.time,tick,self.reference.nodes)
        for b in e.births:
            d=.405-b.theta1;check_head(proof,-d/(c[41]+c[40]*d))

    def state(self,old,candidate,B,J,tick):
        if type(old) is FilledState:
            parent=old;frames=();begin=old.time;level=old.macro/.05;theta0=.405
        else:
            parent=old.parent;frames=old.epoch.births;begin=old.epoch.begin;level=old.epoch.inherited_level
            theta0=old.theta
        temporary=HistoryFrame(old.time,candidate['time'],theta0,candidate['theta'],old.macro/.05,candidate['macro']/.05,B,J)
        T=self.value(frames+(temporary,),candidate['time'],tick)
        epoch=FlatEpoch(begin,.405,level,T,frames+(temporary,))
        return FlatState(*(candidate[k] for k in ('time','head','theta','matrix','macro','boundary','inflow','exchange')),
            epoch,parent,parent.revision+len(epoch.births))

    def advance(self,old,end,cap=20000):
        used,tick=self.reference.budget(cap);model=None
        try:
            if type(old) is FilledState:
                # The closed parent keeps its original source identity. Only
                # the new activation receives the selected source refinement.
                view=SimpleNamespace(reference=self.reference,water=self.parent_owner.water,E=self.parent_owner.E,validate=self.parent_owner.validate)
                model=IntegratedRelease(view,old,end,tick,24,16);candidate,info=model.solve(used)
                B=(end-old.time)*info['flux']['Bbar'];J=info['flux']['J']
            elif type(old) is FlatState:
                from science03_general_active_continuation import GeneralContinuation
                model=GeneralContinuation(self,old,end,tick,24,16);candidate,info=model.solve(used)
                B=(end-old.time)*info['flux']['Bbar'];J=sum(info['flux']['exchange_cm'])/2
            else:raise ValueError('Known active/filled state required')
            state=self.state(old,candidate,B,J,tick);self.validate(state,tick)
        except WorkLimit as exc:
            exc.work=used[0];exc.rate_queries=getattr(model,'rate_queries',0);exc.age_queries=getattr(model,'age_queries',0)
            raise
        return state,dict(root=info,work=used[0],frames=len(state.epoch.births),original_activation_preserved=True,
            source_evaluation='Canonical raw positive source sum; cached published endpoints never used as physical reference interpolation')

    def native(self,s):
        _,tick=self.reference.budget(20000);self.validate(s,tick)
        body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return self.tag+hashlib.sha256(body).digest()+body

    def restore(self,data):
        if not 40<=len(data)<=8000000 or data[:8]!=self.tag:raise ValueError('Flat native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Flat native checksum')
        def unique(items):
            result={}
            for k,v in items:
                if k in result:raise ValueError('Duplicate flat native key')
                result[k]=v
            return result
        v=json.loads(data[40:],object_pairs_hook=unique)
        if set(v)!={'identity','state'} or encoded(v['identity'])!=encoded(self.identity()):raise ValueError('Flat native identity')
        def fields(value,kind):
            if set(value)!=set(kind.__dataclass_fields__):raise ValueError('Missing or foreign typed flat fields')
        s=v['state'];fields(s,FlatState);e=s['epoch'];fields(e,FlatEpoch)
        for b in e['births']:fields(b,HistoryFrame)
        p=s['parent'];fields(p,FilledState);c=p['closed'];fields(c,ClosedEpoch);h=c['history'];fields(h,ReferenceHistory);a=h['anchor'];fields(a,State)
        for b in a['cohorts']:fields(b,Birth)
        for f in h['future']:fields(f,FutureMaterial)
        for f in p['wet_saturated']:fields(f,WetSaturated)
        a=State(**dict(a,cohorts=tuple(Birth(**b) for b in a['cohorts'])))
        h=ReferenceHistory(a,tuple(FutureMaterial(**f) for f in h['future']),h['revision']);c=ClosedEpoch(**dict(c,history=h))
        p=FilledState(**dict(p,closed=c,wet_saturated=tuple(WetSaturated(**f) for f in p['wet_saturated'])))
        e=FlatEpoch(**dict(e,births=tuple(HistoryFrame(**b) for b in e['births'])))
        state=FlatState(**dict(s,parent=p,epoch=e));_,tick=self.reference.budget(20000);self.validate(state,tick)
        return state


class FlatSession:
    def __init__(self,owner,state):
        self.owner,self.state=owner,state;self.key=secrets.token_bytes(32);self.sequence=0

    def bytes(self):
        return self.owner.native(self.state) if type(self.state) is FlatState else self.owner.parent_owner.native(self.state)

    def propose(self,end,cap=20000):
        base=hashlib.sha256(encoded(asdict(self.state))).hexdigest();physics=hashlib.sha256(encoded(self.owner.identity())).hexdigest()
        state,info=self.owner.advance(self.state,end,cap)
        body=encoded(dict(base=base,physics=physics,sequence=self.sequence,state=asdict(state),info=info))
        return state,info,base,physics,self.sequence,hmac.digest(self.key,body,'sha256')

    def commit(self,p):
        state,info,base,physics,sequence,seal=p
        body=encoded(dict(base=base,physics=physics,sequence=sequence,state=asdict(state),info=info))
        if not hmac.compare_digest(seal,hmac.digest(self.key,body,'sha256')) or sequence!=self.sequence or base!=hashlib.sha256(encoded(asdict(self.state))).hexdigest() or physics!=hashlib.sha256(encoded(self.owner.identity())).hexdigest():
            raise ValueError('Foreign, altered, stale, changed-physics or consumed flat proposal')
        self.state=state;self.sequence+=1
        return state
