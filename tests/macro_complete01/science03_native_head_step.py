"""Source-native Darcy limit, committing only inside a real-equation root certificate."""
from dataclasses import dataclass,asdict
import hashlib
import json
import math
from science03_contact_memory import encoded
from science03_coupled_path import Policy,WorkLimit
from science03_native_interval import Equations


@dataclass(frozen=True)
class State:
    time:float
    head:float
    matrix:float
    level:float
    boundary:float
    revision:int=0


class Model:
    def __init__(self,soil,old_head=-100.,old_level=.15,area=.2,inflow=.05,
                 vertical=.001,boundary_head=.5,geometry=.0001,depth=1.):
        self.soil=soil
        values=(old_head,old_level,area,inflow,vertical,boundary_head,geometry,depth)
        if not all(math.isfinite(x) for x in values) or not(old_head<-10.5 and old_level>=0 and area>0 and inflow>=0 and vertical>0 and boundary_head>=0 and geometry>=0 and depth>0):
            raise ValueError('Native head-step parameters')
        self.old_head,self.old_level,self.area,self.inflow,self.vertical,self.boundary_head,self.geometry,self.depth=values
        self.coefficients=soil.coefficients()
        self.initial_matrix=depth*soil.evaluate(old_head)[0]

    def identity(self):
        return json.loads(encoded(dict(soil=self.soil.identity(),coefficients=self.coefficients,
            old_head=self.old_head,old_level=self.old_level,area=self.area,inflow=self.inflow,
            vertical=self.vertical,boundary_head=self.boundary_head,geometry=self.geometry,depth=self.depth)))

    def initial(self):return State(0.,self.old_head,self.initial_matrix,self.old_level,0.)

    def validate(self,state):
        if not all(math.isfinite(x) for x in (state.time,state.head,state.matrix,state.level,state.boundary)):
            raise ValueError('Native head state nonfinite')
        if type(state.revision) is not int or state.revision<0 or state.time<0 or not self.old_head<=state.head<0 or state.level<0:
            raise ValueError('Native head state bounds')
        if abs(state.matrix-self.depth*self.soil.evaluate(state.head)[0])>2e-14:
            raise ValueError('Native head constitutive stock')
        if abs(state.matrix+self.area*state.level-self.initial_matrix-self.area*self.old_level-self.inflow*state.time-state.boundary)>2e-14:
            raise ValueError('Native head external water ledger')

    def advance(self,old,end,policy=Policy()):
        self.validate(old);dt=end-old.time
        if not math.isfinite(dt) or dt<=0 or type(policy.max_evaluations) is not int or policy.max_evaluations<1:
            raise ValueError('Native head step/work bounds')
        equation=Equations(self.coefficients,old.matrix,old.level,dt,self.soil.parallel,
                           self.area,self.inflow,self.vertical,self.boundary_head,self.geometry,self.depth)
        certificate=equation.certify(old.head,budget=min(256,policy.max_evaluations))
        work=certificate['boxes_used']
        if certificate['status']!='EXACTLY_ONE_ROOT':
            raise WorkLimit('Native coefficient root not certified: '+certificate['status'])
        lo,hi=map(float,certificate['roots'][0]['head'])
        def residual(head):
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Native head-step source evaluation limit')
            theta,k,_=self.soil.evaluate(head)
            v=self.vertical*(self.boundary_head-head)
            level=old.level+(old.matrix-self.depth*theta+dt*(self.inflow+v))/self.area
            factor=1-(1-self.soil.parallel)*((self.soil.theta_s-theta)/(self.soil.theta_s-self.soil.theta_r))**.5
            j=self.geometry*k*factor*(level*level/2-head*level)
            return (old.matrix-self.depth*theta)/dt+v+j,theta,level,v,j
        if residual(lo)[0]<=0 or residual(hi)[0]>=0:
            raise ValueError('Source-native endpoints disagree with certified real-equation signs')
        for iterations in range(1,65):
            head=(lo+hi)/2;f,theta,level,v,j=residual(head)
            if abs(f*dt)<=2e-15:break
            if f>0:lo=head
            else:hi=head
        else:raise WorkLimit('Native head-step scalar iteration limit')
        state=State(end,head,self.depth*theta,level,old.boundary+dt*v,old.revision+1)
        self.validate(state)
        rm=state.matrix-old.matrix-dt*(v+j)
        rw=self.area*(state.level-old.level)-dt*(self.inflow-j)
        if max(abs(rm),abs(rw))>2e-14:raise RuntimeError('Source-native physical water balance')
        return state,dict(certificate=certificate,work_evaluations=work,iterations=iterations,
                           matrix_residual=rm,macro_residual=rw,native_flux=j,native_theta=theta,native_head=head,
                           equation_scope='Darcy-only source-native step inside a real-equation certificate; no full original/operator root claim')

    def native(self,state):
        self.validate(state);body=encoded(dict(identity=self.identity(),state=asdict(state)))
        return b'S3N00001'+hashlib.sha256(body).digest()+body

    def restore(self,payload):
        if len(payload)<40 or len(payload)>4000000 or payload[:8]!=b'S3N00001':raise ValueError('Native head format')
        if hashlib.sha256(payload[40:]).digest()!=payload[8:40]:raise ValueError('Native head checksum')
        document=json.loads(payload[40:])
        if set(document)!={'identity','state'} or document['identity']!=self.identity():raise ValueError('Native head physics')
        state=State(**document['state']);self.validate(state);return state
