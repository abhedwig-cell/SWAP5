"""Experimental fixed-material-wall memory. Not a SWAP runtime/provider.

Clock, theoretical sorption and accepted water are distinct. See the owning
SCIENCE03_MOVING_CONTACT_CONTRACT.json for physical and integration scope.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict, replace
import hashlib
import json
import math
import secrets

def encoded(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(value):return hashlib.sha256(encoded(value)).hexdigest()

@dataclass(frozen=True)
class Parameters:
    theta_s:float=.4
    theta_r:float=.05
    smax:float=.3
    alpha:float=.5
    wall_to_matrix:float=.4
    depth:float=1.0

@dataclass(frozen=True)
class Wall:
    position:float
    weight:float
    contacts:tuple[tuple[float,float],...]

@dataclass(frozen=True)
class Problem:
    parameters:Parameters
    walls:tuple[Wall,...]
    def validate(self):
        p=self.parameters
        if not all(math.isfinite(x) for x in asdict(p).values()):raise ValueError('Nonfinite parameter')
        if not(p.theta_s>p.theta_r and p.smax>=0 and 0<=p.alpha<=1 and p.wall_to_matrix>0 and p.depth>0):raise ValueError('Unsupported reference parameters')
        if not self.walls or len(self.walls)>4096:raise ValueError('Wall count')
        if abs(sum(w.weight for w in self.walls)-1)>1e-14:raise ValueError('Wall weights')
        previous=-1.0
        for w in self.walls:
            if not(math.isfinite(w.position) and 0<=w.position<=1 and previous<w.position and w.weight>0):raise ValueError('Wall layout')
            previous=w.position;last=-1.0
            for on,off in w.contacts:
                if not(math.isfinite(on) and math.isfinite(off) and 0<=on<off and on>last):raise ValueError('Contact intervals')
                last=off

@dataclass(frozen=True)
class Patch:
    wet:bool=False
    event:int=-1
    age:float=0.0
    initial_sorptivity:float=0.0
    theoretical_theta:float=0.0

@dataclass(frozen=True)
class State:
    time:float
    revision:int
    patches:tuple[Patch,...]
    cumulative_theoretical_cm:float=0.0
    cumulative_sorption_potential_cm:float=0.0
    cumulative_exchange_potential_cm:float=0.0
    cumulative_actual_cm:float=0.0

@dataclass(frozen=True)
class Trial:
    end_time:float
    theta_start:float
    theta_end:float
    darcy_rate:float=0.0
    matrix_unsaturated:bool=True

@dataclass(frozen=True)
class Proposal:
    owner:str
    sequence:int
    base_digest:str
    trial:Trial
    candidate:State
    theoretical_cm:float
    sorption_cm:float
    potential_cm:float
    seal:str=''

def _sqrt_increment(a,dt):
    if dt==0:return 0.0
    return dt/(math.sqrt(a+dt)+math.sqrt(a))

def _sorption_integral(u0,u1,p,initial_sorptivity,theta,left_limit=False):
    if u1<=u0 or p.smax==0 or theta>p.theta_s or (theta==p.theta_s and not left_limit):return 0.0
    b=p.wall_to_matrix*initial_sorptivity;d=p.theta_s-theta
    if b==0:return p.wall_to_matrix*p.smax*(d/(p.theta_s-p.theta_r))**p.alpha*(u1-u0)*p.depth
    power=1+p.alpha;v0=d+b*u0;dv=b*(u1-u0)
    difference=v0**power*math.expm1(power*math.log1p(dv/v0)) if v0>0 else dv**power
    return p.depth*p.wall_to_matrix*p.smax*difference/(b*(p.theta_s-p.theta_r)**p.alpha*power)

def _exchange_integrals(age,dt,p,s0,theta,darcy,unsaturated):
    u0=math.sqrt(age);u1=math.sqrt(age+dt)
    phi=_sorption_integral(u0,u1,p,s0,theta) if unsaturated else 0.0
    if darcy==0:return phi,phi
    if not unsaturated or theta>=p.theta_s or p.smax==0:return phi,darcy*dt
    b=p.wall_to_matrix*s0;d=p.theta_s-theta
    def rate(u):
        if u==0:return math.inf
        return p.depth*p.wall_to_matrix*p.smax*((d+b*u)/(p.theta_s-p.theta_r))**p.alpha/(2*u)
    if rate(u1)>=darcy:return phi,phi
    if rate(u0)<=darcy:return phi,darcy*dt
    lo,hi=u0,u1
    for _ in range(64):
        mid=(lo+hi)/2
        if rate(mid)>darcy:lo=mid
        else:hi=mid
    crossing=(lo+hi)/2
    return phi,_sorption_integral(u0,crossing,p,s0,theta)+darcy*(u1*u1-crossing*crossing)

def validate_state(state,problem):
    p=problem.parameters
    if type(state.revision)!=int or state.revision<0 or len(state.patches)!=len(problem.walls):raise ValueError('State layout/revision')
    scalars=[state.time,state.cumulative_theoretical_cm,state.cumulative_sorption_potential_cm,state.cumulative_exchange_potential_cm,state.cumulative_actual_cm]
    if not all(type(x) in (float,int) and math.isfinite(x) and x>=0 for x in scalars):raise ValueError('Invalid cumulative state')
    if state.cumulative_actual_cm>state.cumulative_exchange_potential_cm+1e-12:raise ValueError('Actual exceeds potential')
    if state.cumulative_sorption_potential_cm>state.cumulative_exchange_potential_cm+1e-12:raise ValueError('Sorption exceeds exchange potential')
    for patch,wall in zip(state.patches,problem.walls):
        if type(patch.wet)!=bool or type(patch.event)!=int:raise ValueError('Patch types')
        if not all(math.isfinite(x) and x>=0 for x in (patch.age,patch.initial_sorptivity,patch.theoretical_theta)):raise ValueError('Patch values')
        if patch.initial_sorptivity>p.smax:raise ValueError('Initial sorptivity bounds')
        active=next((i for i,(on,off) in enumerate(wall.contacts) if on<=state.time<off),-1)
        if patch.wet:
            if patch.event!=active or active<0:raise ValueError('Patch/contact mismatch')
            expected_age=state.time-wall.contacts[active][0]
            if abs(patch.age-expected_age)>2e-12:raise ValueError('Contact age mismatch')
            expected=p.wall_to_matrix*patch.initial_sorptivity*math.sqrt(patch.age)
            if patch.theoretical_theta!=expected:raise ValueError('Theoretical reference mismatch')
        elif patch!=Patch():raise ValueError('Inactive history must be empty')
        elif active>=0 and not(state.time==0 and state.revision==0):raise ValueError('Missing live contact history')
    active_theory=p.depth*sum(w.weight*s.theoretical_theta for s,w in zip(state.patches,problem.walls))
    if active_theory>state.cumulative_theoretical_cm+1e-12:raise ValueError('Theoretical cumulative ledger')

def native(state,problem):
    validate_state(state,problem)
    body=encoded({'problem':asdict(problem),'state':asdict(state)})
    return b'S3H00001'+hashlib.sha256(body).digest()+body

def restore(payload,problem):
    problem.validate()
    if len(payload)<40 or len(payload)>4_000_000 or payload[:8]!=b'S3H00001':raise ValueError('History native header/length')
    body=payload[40:]
    if hashlib.sha256(body).digest()!=payload[8:40]:raise ValueError('History native checksum')
    document=json.loads(body)
    if set(document)!={'problem','state'} or digest(document['problem'])!=digest(asdict(problem)):raise ValueError('History native physical identity')
    values=document['state']
    if set(values)!=set(State.__dataclass_fields__):raise ValueError('State fields')
    patches=[]
    for item in values['patches']:
        if set(item)!=set(Patch.__dataclass_fields__):raise ValueError('Patch fields')
        patches.append(Patch(**item))
    state=State(**dict(values,patches=tuple(patches)))
    validate_state(state,problem)
    return state

def _advance(old,trial,problem):
    p=problem.parameters
    if not all(math.isfinite(x) for x in (trial.end_time,trial.theta_start,trial.theta_end,trial.darcy_rate)):raise ValueError('Nonfinite trial')
    if not(trial.end_time>old.time and p.theta_r<=trial.theta_start<=p.theta_s and p.theta_r<=trial.theta_end<=p.theta_s and trial.darcy_rate>=0):raise ValueError('Trial bounds')
    if type(trial.matrix_unsaturated)!=bool:raise ValueError('Trial phase')
    t0,t1=old.time,trial.end_time;patches=[];theoretical=sorption=potential=0.0
    for previous,wall in zip(old.patches,problem.walls):
        patch=previous
        for event,(on,off) in enumerate(wall.contacts):
            if off<=t0:continue
            if on>t1:break
            start=max(t0,on);end=min(t1,off)
            if end<start:continue
            if not(patch.wet and patch.event==event and start==t0):
                if on<t0:raise ValueError('Missing contact initialization')
                theta=trial.theta_start+(trial.theta_end-trial.theta_start)*(on-t0)/(t1-t0)
                initial=0.0 if theta>=p.theta_s else p.smax*((p.theta_s-theta)/(p.theta_s-p.theta_r))**p.alpha
                patch=Patch(True,event,0.0,initial,0.0)
            duration=end-start;increment=_sqrt_increment(patch.age,duration)
            phi,exchange=_exchange_integrals(patch.age,duration,p,patch.initial_sorptivity,trial.theta_end,trial.darcy_rate,trial.matrix_unsaturated)
            theoretical+=wall.weight*p.depth*p.wall_to_matrix*patch.initial_sorptivity*increment
            sorption+=wall.weight*phi;potential+=wall.weight*exchange
            age=patch.age+duration
            patch=Patch(True,event,age,patch.initial_sorptivity,p.wall_to_matrix*patch.initial_sorptivity*math.sqrt(age))
            if off<=t1:patch=Patch()
        patches.append(patch)
    candidate=State(t1,old.revision+1,tuple(patches),old.cumulative_theoretical_cm+theoretical,old.cumulative_sorption_potential_cm+sorption,old.cumulative_exchange_potential_cm+potential,old.cumulative_actual_cm)
    validate_state(candidate,problem)
    return candidate,theoretical,sorption,potential

class Store:
    def __init__(self,problem,state=None):
        problem.validate();self.problem=problem
        self._state=state if state is not None else State(0.0,0,tuple(Patch() for _ in problem.walls))
        validate_state(self._state,problem);self._owner=secrets.token_hex(16);self._sequence=0;self._retired=set()
    @property
    def state(self):return self._state
    def _seal(self,proposal):return digest(asdict(replace(proposal,seal='')))
    def propose(self,trial):
        candidate,theory,phi,potential=_advance(self._state,trial,self.problem)
        self._sequence+=1
        proposal=Proposal(self._owner,self._sequence,hashlib.sha256(native(self._state,self.problem)).hexdigest(),trial,candidate,theory,phi,potential)
        return replace(proposal,seal=self._seal(proposal))
    def _check(self,proposal,trial):
        if proposal.owner!=self._owner or proposal.trial!=trial or proposal.seal!=self._seal(proposal):raise ValueError('Foreign, altered or wrong-input proposal')
        if proposal.sequence in self._retired:raise ValueError('Retired proposal')
        if proposal.base_digest!=hashlib.sha256(native(self._state,self.problem)).hexdigest():raise ValueError('Stale proposal')
    def reject(self,proposal,trial):
        self._check(proposal,trial);self._retired.add(proposal.sequence)
    def commit(self,proposal,actual,trial):
        self._check(proposal,trial)
        if not(math.isfinite(actual) and 0<=actual<=proposal.potential_cm):raise ValueError('Actual water outside proposed allowance')
        candidate=replace(proposal.candidate,cumulative_actual_cm=self._state.cumulative_actual_cm+actual)
        validate_state(candidate,self.problem);self._state=candidate;self._retired.add(proposal.sequence)
        return {'matrix_increment_cm':actual,'macro_increment_cm':-actual}
