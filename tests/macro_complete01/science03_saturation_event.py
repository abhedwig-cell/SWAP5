"""One common stock/history transaction through a saturation event and pressure DAE."""
from dataclasses import dataclass,asdict,replace
import hashlib
import json
import math

from science03_contact_memory import Parameters,encoded
from science03_rising_cohorts import Model as WallModel,Cohort,State as WallState
from science03_coupled_path import Policy,WorkLimit
from science03_native_head_step import Model as NativeHeadModel,State as NativeHeadState


@dataclass(frozen=True)
class State:
    time:float
    matrix:float
    level:float
    boundary:float
    phase:str
    cohorts:tuple[Cohort,...]
    revision:int=0
    native_head:float | None=None


class Model:
    def __init__(self,p=Parameters(smax=.03),area=.2,inflow=.05,initial_matrix=.35,
                 retention_slope=.1,lateral=.04,vertical=.1,boundary_head=.5,soil=None):
        scalars=(area,inflow,initial_matrix,retention_slope,lateral,vertical,boundary_head)
        if not all(math.isfinite(x) for x in (*asdict(p).values(),*scalars)):
            raise ValueError('Nonfinite event parameters')
        if not (area>0 and inflow>=0 and p.depth>0 and p.theta_r*p.depth<initial_matrix<p.theta_s*p.depth
                and retention_slope>0 and lateral>=0 and vertical>0 and boundary_head>=0
                and 0<=p.alpha<=1 and p.smax>=0 and p.wall_to_matrix>0):
            raise ValueError('Event physical parameters')
        self.p,self.area,self.inflow,self.initial_matrix=p,area,inflow,initial_matrix
        self.retention_slope,self.lateral,self.vertical,self.boundary_head=retention_slope,lateral,vertical,boundary_head
        self.saturated_stock=p.depth*p.theta_s
        self.wall=WallModel(p,area,max(inflow,1e-30),initial_matrix,lateral,retention_slope,True)
        self.soil=soil
        self.saturated_lateral=lateral if soil is None else lateral*soil.evaluate(0.)[1]
        if soil is not None:
            if p.theta_s!=soil.theta_s or p.theta_r!=soil.theta_r:raise ValueError('Saturation native soil identity')
            initial_head=soil.from_theta(initial_matrix/p.depth)[0]
            self.native_owner=NativeHeadModel(soil,initial_head,0.,area,inflow,vertical,boundary_head,lateral,p.depth,p)

    def identity(self):
        return json.loads(encoded(dict(parameters=asdict(self.p),area=self.area,inflow=self.inflow,initial_matrix=self.initial_matrix,
                    retention_slope=self.retention_slope,lateral=self.lateral,
                    vertical=self.vertical,boundary_head=self.boundary_head,
                    soil=None if self.soil is None else self.native_owner.identity())))

    def initial(self):return State(0.,self.initial_matrix,0.,0.,'UNSATURATED',(),0,
                                   None if self.soil is None else self.native_owner.old_head)

    def pressure(self,state):
        if state.phase=='UNSATURATED':
            return (state.matrix/self.p.depth-self.p.theta_s)/self.retention_slope if self.soil is None else state.native_head
        v,k,h=self.vertical,self.saturated_lateral,self.boundary_head
        return (v*h+k*state.level**2/2)/(v+k*state.level)

    def validate(self,state):
        if not all(math.isfinite(x) for x in (state.time,state.matrix,state.level,state.boundary)):
            raise ValueError('Nonfinite event state')
        if type(state.revision) is not int or state.revision<0 or state.time<0 or state.level<0:
            raise ValueError('Event state bounds/revision')
        if not self.initial_matrix<=state.matrix<=self.saturated_stock:
            raise ValueError('Event matrix stock')
        if state.phase not in ('UNSATURATED','SATURATED') or ((state.phase=='SATURATED')!=(state.matrix==self.saturated_stock)):
            raise ValueError('Event phase/stock')
        if self.soil is not None and state.phase=='UNSATURATED':
            if state.native_head is None or not(math.isfinite(state.native_head) and state.native_head<0):
                raise ValueError('Event native unsaturated head')
            if abs(self.soil.evaluate(state.native_head)[0]*self.p.depth-state.matrix)>2e-14:
                raise ValueError('Event native retention/stock')
        elif state.native_head is not None:raise ValueError('Unexpected event native head')
        if abs(state.matrix+self.area*state.level-self.initial_matrix-self.inflow*state.time-state.boundary)>2e-14:
            raise ValueError('Event external water ledger')
        last=level=0.
        for c in state.cohorts:
            if not all(math.isfinite(x) for x in asdict(c).values()):raise ValueError('Event history nonfinite')
            if not(0<=last<=c.begin<c.end<=state.time and c.speed>=0 and 0<=c.initial_sorptivity<=self.p.smax):
                raise ValueError('Event cohort history')
            level+=c.speed*(c.end-c.begin);last=c.end
        if abs(level-state.level)>2e-14:raise ValueError('Event material stock/history')

    def history(self,old,end,level,theta,saturated=False):
        if level>old.level:
            s0=self.p.smax*(max(0.,self.p.theta_s-theta)/(self.p.theta_s-self.p.theta_r))**self.p.alpha
            if saturated:s0=0.
            return old.cohorts+(Cohort(old.time,end,(level-old.level)/(end-old.time),s0),)
        remaining=level;kept=[]
        for c in old.cohorts:
            width=c.speed*(c.end-c.begin)
            if remaining<=0:break
            if width<=remaining:kept.append(c);remaining-=width
            else:
                kept.append(Cohort(c.begin,c.begin+remaining/c.speed,c.speed,c.initial_sorptivity));break
        return tuple(kept)

    def native(self,state):
        self.validate(state);body=encoded(dict(identity=self.identity(),state=asdict(state)))
        return b'S3E00001'+hashlib.sha256(body).digest()+body

    def restore(self,payload):
        if len(payload)<40 or len(payload)>4000000 or payload[:8]!=b'S3E00001':raise ValueError('Event native format')
        if hashlib.sha256(payload[40:]).digest()!=payload[8:40]:raise ValueError('Event native checksum')
        document=json.loads(payload[40:])
        if set(document)!={'identity','state'} or document['identity']!=self.identity():raise ValueError('Event native physics')
        item=document['state'];s=State(**dict(item,cohorts=tuple(Cohort(**x) for x in item['cohorts'])))
        self.validate(s);return s

    def advance(self,old,end,policy=Policy()):
        self.validate(old)
        if not math.isfinite(end) or end<=old.time:raise ValueError('Event time order')
        if not(type(policy.max_evaluations) is int and policy.max_evaluations>0
                and math.isfinite(policy.event_time_tolerance) and policy.event_time_tolerance>0):
            raise ValueError('Event work policy')
        work=0;segments=[];events=[]
        def tick():
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Declared common saturation-event work limit')
        def flux(base,stop,level,theta):
            tick();history=self.history(base,stop,level,theta);height=amount=0.
            for c in history:
                tick();height+=c.speed*(c.end-c.begin)
                amount+=c.speed*self.wall.age_integral(c,stop,theta,level,height,left_limit=(theta==self.p.theta_s),
                    head_override=0. if self.soil is not None else None,
                    darcy_override=self.saturated_lateral if self.soil is not None else None)
            return amount,history
        def accept(base,stop,matrix,level,boundary,phase,history,head,j,native_head=None):
            candidate=State(stop,matrix,level,boundary,phase,history,base.revision,native_head)
            self.validate(candidate)
            dt=stop-base.time;v=self.vertical*(self.boundary_head-head)
            rm=matrix-base.matrix-dt*(v+j)
            rw=self.area*(level-base.level)-dt*(self.inflow-j)
            if max(abs(rm),abs(rw))>2e-14:raise RuntimeError('Common saturation-event physical balance')
            segments.append(dict(begin=base.time,end=stop,phase=phase,integrated_exchange=j*dt,
                                 integrated_boundary=v*dt,matrix_residual=rm,macro_residual=rw))
            return candidate
        def saturated(base,stop):
            tick();dt=stop-base.time;v,k,h,A=self.vertical,self.saturated_lateral,self.boundary_head,self.area
            aa=A*k/dt+v*k/2
            bb=A*v/dt-A*k*base.level/dt-v*k*h-self.inflow*k
            cc=-A*v*base.level/dt-self.inflow*v
            if k==0:level=base.level+self.inflow*dt/A
            elif cc==0:level=0.  # causal zero solution; empty-pore seepage is outside this reference.
            else:
                root=math.sqrt(bb*bb-4*aa*cc)
                level=(-2*cc/(bb+root)) if bb>=0 else ((-bb+root)/(2*aa))
            head=(v*h+k*level*level/2)/(v+k*level)
            j=k*(level*level/2-head*level)
            boundary=base.boundary+dt*v*(h-head)
            return accept(base,stop,self.saturated_stock,level,boundary,'SATURATED',
                          self.history(base,stop,level,self.p.theta_s,saturated=True),head,j)
        def unsaturated(base,stop):
            dt=stop-base.time;p=self.p;v=self.vertical;C=self.retention_slope
            deficit=self.saturated_stock-base.matrix
            def at_event(duration):
                tick();level=base.level+(duration*(self.inflow+v*self.boundary_head)-deficit)/self.area
                if level<0:return -deficit,level,0.,()
                j,history=flux(base,base.time+duration,level,p.theta_s)
                return duration*(v*self.boundary_head+j)-deficit,level,j,history
            e,ez,ej,eh=at_event(dt)
            if e>=-2e-14 and ez>=0:
                lo=0.;hi=dt
                for _ in range(64):
                    duration=(lo+hi)/2
                    residual,level,j,history=at_event(duration)
                    if residual>=0:hi=duration
                    else:lo=duration
                    if abs(residual)<=2e-14 and hi-lo<=policy.event_time_tolerance:break
                else:raise WorkLimit('Saturation-event localization limit')
                stop_event=base.time+duration
                event_state=accept(base,stop_event,self.saturated_stock,level,
                                   base.boundary+duration*v*self.boundary_head,'SATURATED',history,0.,j)
                events.append(dict(time=stop_event,time_bracket=hi-lo,event_balance_residual=residual,
                                   left_head=0.,right_head=self.pressure(event_state),
                                   matrix=self.saturated_stock,macro=self.area*level,
                                   stock_jump=0.,history_jump=False))
                return saturated(event_state,stop) if stop_event<stop else event_state
            if self.soil is not None:
                native_old=NativeHeadState(base.time,base.native_head,base.matrix,base.level,base.boundary,base.revision,base.cohorts)
                remaining=policy.max_evaluations-work
                if remaining<=0:raise WorkLimit('No remaining native event-work budget')
                result,diagnostic=self.native_owner.advance(native_old,stop,replace(policy,max_evaluations=remaining))
                for _ in range(diagnostic['work_evaluations']):tick()
                candidate=accept(base,stop,result.matrix,result.level,result.boundary,'UNSATURATED',result.cohorts,
                                 result.head,diagnostic['native_flux'],result.head)
                segments[-1]['native_certificate']=diagnostic['certificate']
                return candidate
            lower=max(0.,ez)
            upper=base.level+dt*(self.inflow+v*(self.boundary_head-self.pressure(base)))/self.area
            def residual(level):
                theta=(base.matrix+self.area*(base.level-level)+dt*(self.inflow+v*(self.boundary_head+p.theta_s/C)))/(p.depth+dt*v/C)
                if theta>p.theta_s+2e-14:raise RuntimeError('Unsaturated physical bracket')
                theta=min(theta,p.theta_s)
                j,history=flux(base,stop,level,theta)
                return self.area*(level-base.level)/dt+j-self.inflow,theta,j,history
            rlo=residual(lower)[0];rhi=residual(upper)[0]
            if rlo>2e-14 or rhi<-2e-14:raise RuntimeError('Unsaturated event root bracket')
            for _ in range(64):
                level=lower-rlo*(upper-lower)/(rhi-rlo) if rhi!=rlo else (lower+upper)/2
                if not lower<level<upper:level=(lower+upper)/2
                value,theta,j,history=residual(level)
                if abs(value)<=2e-14:break
                if value>0:upper,rhi=level,value
                else:lower,rlo=level,value
            else:raise WorkLimit('Unsaturated event root limit')
            head=(theta-p.theta_s)/C
            return accept(base,stop,theta*p.depth,level,base.boundary+dt*v*(self.boundary_head-head),
                          'UNSATURATED',history,head,j)
        result=saturated(old,end) if old.phase=='SATURATED' else unsaturated(old,end)
        result=replace(result,revision=old.revision+1)
        return result,dict(work_evaluations=work,segments=segments,events=events,
                           external_ledger_error=result.matrix+self.area*result.level-self.initial_matrix-self.inflow*end-result.boundary)
