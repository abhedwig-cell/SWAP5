"""Explicit absorption epoch on the same material/pressure process components.

Selected wet -> saturated -> forced drainage control. General release,
renewed wet support, overflow and field topology remain separate gates.
"""
from dataclasses import dataclass,asdict,fields,replace
from decimal import Decimal as D
import hashlib
import json
import math
from science03_unified_contact import State,Birth,Path,EventRequired
from science03_unified_phase import PhaseModel
from science03_native_interval import Equations,I,V,decimal,nonnegative
from science03_contact_memory import encoded
from science03_coupled_path import Policy,WorkLimit


@dataclass(frozen=True)
class EpochState(State):
    activation_time:float|None=0.
    closed_reference:float=0.


def core(s,reference=None):
    return State(**{f.name:(reference if f.name=='reference' and reference is not None else getattr(s,f.name)) for f in fields(State)})


class DrainEquations(Equations):
    def __init__(self,model,old,end,tick):
        super().__init__(model.seed.soil.coefficients(),old.matrix,old.level,end-old.time,.33,
            area=.05,inflow=0.,vertical=.001,boundary_head=model.boundary(end),geometry=.12,depth=.95)
        self.owner,self.old,self.end,self.tick=model,old,end,tick

    def evaluate(self,box,region,derivative=False):
        self.tick();h=V(box,1 if derivative else 0);theta,k=self.curves(h,region)
        A=self.depth*theta-self.old_matrix-self.dt*self.vertical*(self.boundary_head-h)
        level=self.old_level-A/self.area
        if level.v.hi<0:return None,level.v
        # If A<0, stock mass alone requires Wnew>Wold, whereas R=0 and
        # all admitted unsaturated exchange is into the matrix. No root.
        if A.v.hi<0:return V(I(-A.v.hi,'Infinity')),level.v
        if theta.v.lo<decimal(.385):
            if derivative:raise ValueError('Drain geometry boundary unresolved')
            # Retain this box for subdivision; no constant-C inheritance.
            return V(I('-Infinity','Infinity')),level.v
        if level.v.lo<0:
            if derivative:raise ValueError('Drain stock boundary unresolved')
            z=V(I(0,level.v.hi))
        else:z=level
        deficit=(self.c[1]-theta)/self.c[24]
        if deficit.v.lo<0:
            if derivative:raise ValueError('Drain fractional derivative at saturation')
            deficit=V(nonnegative(deficit.v))
        p=self.owner.seed
        factor=1-(1-decimal(p.calibration['factor']))*(deficit**decimal(p.alpha))
        effective=decimal(.12)*k*factor
        age=I(self.end)-decimal(self.owner.release)
        phi=I(self.owner.gamma*p.smax)*(deficit.v**decimal(p.alpha))/(2*(age**D('.5')))
        darcy=effective*(z*z/2-h*z)
        # Positive integrands: max of the whole-wall integrals is a lower
        # bound, their sum an upper bound for the spatial pointwise maximum.
        sorption=phi*z.v
        flux=I(max(sorption.lo,darcy.v.lo),sorption.hi+darcy.v.hi)
        residual=-A.v+self.dt*flux
        if derivative:
            gradient=z*z/2-h*z
            upper=-self.depth*theta.d-self.dt*self.vertical+self.dt*I(0,max(D(0),effective.d.hi))*I(0,max(D(0),gradient.v.hi))
            return V(residual,I('-Infinity',upper.hi)),level.v
        return V(residual),level.v


class EpochModel:
    release=1.3
    stop=1.5
    native_tag=b'S3P00002'

    def __init__(self,soil,calibration,seepage='youngs'):
        self.seed=PhaseModel(soil,calibration,seepage)
        if not (math.isfinite(self.seed.alpha) and self.seed.alpha>0
                and math.isfinite(self.seed.smax) and self.seed.smax>=0
                and math.isfinite(calibration['factor']) and 0<=calibration['factor']<=1):
            raise ValueError('Epoch root proof requires nonnegative sorption and Darcy factors')
        self.gamma=.4*math.sqrt(.95)

    def identity(self):
        return dict(component=self.seed.identity(),law='EXPLICIT_ABSORPTION_EPOCH_RECEDING_DRAIN_V1',
            release=self.release,stop=self.stop,post_release_macro_rate=0.,post_release_boundary_head=-100.,
            active_reference='Local absorption epoch, closed totals retained separately',
            admissible_drain='Receding existing wet support, static capacity and no rewet births; other regimes refuse')

    def initial(self):return EpochState(**asdict(self.seed.initial()))

    def supply(self,t):return .05*min(t,self.release)

    def boundary(self,t):return -100.

    def validate(self,s):
        if type(s) is not EpochState:raise ValueError('Explicit epoch state required')
        if not (math.isfinite(s.closed_reference) and s.closed_reference>=0 and math.isfinite(s.reference) and s.reference>=0):
            raise ValueError('Epoch counter domain')
        if s.closed_reference>0 and abs(s.closed_reference-max((b.reference1 for b in s.cohorts),default=0.))>2e-14:
            raise ValueError('Closed epoch contribution differs from retained birth-frame witness')
        if s.time<=self.release:
            if s.head<0:
                if s.activation_time!=0. or s.closed_reference!=0.:raise ValueError('Initial absorption epoch ownership')
            elif s.activation_time is not None or s.reference!=0.:raise ValueError('Saturated absorption must be inactive')
            self.seed.validate(core(s,s.reference+s.closed_reference));return
        if not(self.release<s.time<=self.stop and s.activation_time==self.release and s.reference==0.
               and -100<=s.head<0 and .385<s.theta<.405 and 0<s.macro<=.05 and s.capacity==.05):
            raise ValueError('Reactivated drainage domain/epoch')
        if not all(math.isfinite(x) for x in (s.time,s.head,s.theta,s.matrix,s.macro,s.boundary,s.level)):
            raise ValueError('Nonfinite epoch stock')
        theta=self.seed.soil.evaluate(s.head)[0]
        if max(abs(theta-s.theta),abs(s.matrix-.95*s.theta),abs(s.level-s.macro/.05))>2e-14:
            raise ValueError('Epoch constitutive inventory')
        if abs(s.matrix+s.macro-self.seed.initial_matrix-self.supply(s.time)-s.boundary)>2e-14:
            raise ValueError('Epoch independent external inventory')
        if type(s.revision) is not int or s.revision<0 or len(s.cohorts)>4096:raise ValueError('Epoch history bounds')
        height=0.
        for b in s.cohorts:
            if not all(math.isfinite(x) for x in asdict(b).values()):raise ValueError('Nonfinite epoch birth')
            if not(b.begin<b.end<=self.release and b.left<b.right and 0<=b.first<b.last<=1
                   and self.seed.theta0<=b.theta0<=b.theta1<=.405
                   and 0<=b.reference0<=b.reference1<=s.closed_reference+2e-14):raise ValueError('Historical wet birth')
            if abs(b.left-height)>2e-14 or b.speed((b.first+b.last)/2)<=0:raise ValueError('Epoch wet coverage')
            if b.left<b.extent(b.first)-2e-14 or b.right>b.extent(b.last)+2e-14:raise ValueError('Epoch material bounds')
            height=b.right
        if abs(height-s.level)>2e-14:raise ValueError('Epoch wet extent')

    def native(self,s):
        self.validate(s);body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return self.native_tag+hashlib.sha256(body).digest()+body

    def restore(self,data):
        if not(40<=len(data)<=8000000) or data[:8]!=self.native_tag:raise ValueError('Epoch native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Epoch native checksum')
        d=json.loads(data[40:])
        if set(d)!={'identity','state'} or encoded(d['identity'])!=encoded(self.identity()):raise ValueError('Epoch native identity')
        item=d['state']
        if set(item)!={f.name for f in fields(EpochState)}:raise ValueError('Incomplete epoch native fields')
        s=EpochState(**dict(item,cohorts=tuple(Birth(**x) for x in item['cohorts'])))
        self.validate(s);return s

    def candidate(self,old,end,head,tick):
        tick();dt=end-old.time;theta,k,_=self.seed.soil.evaluate(head)
        m=.95*theta;v=.001*(self.boundary(end)-head);A=m-old.matrix-dt*v;w=old.macro-A
        if A<0:return -A,None,None  # rigorous positive sign exclusion, no candidate
        if not(0<=w<=old.macro and theta>.385):raise EventRequired('Drain storage/geometry event required')
        z=w/.05;age=end-self.release
        phi=self.gamma*self.seed.smax*((.405-theta)/self.seed.range)**self.seed.alpha/(2*math.sqrt(age))
        sf=1-(1-self.seed.calibration['factor'])*((.405-theta)/self.seed.range)**self.seed.alpha
        E=.12*k*sf
        cross=min(z,max(0.,z-head-phi/E)) if E>0 else 0.
        J=dt*(E*((z-head)*cross-cross*cross/2)+phi*(z-cross))
        path=Path(old,end,theta,w,True)
        if path.births(0.):raise EventRequired('Renewed wet birth requires full epoch composition')
        state=EpochState(end,head,theta,m,w,old.boundary+dt*v,0.,.05,z,
            path.committed(old.cohorts,0.),old.revision+1,self.release,old.closed_reference)
        return -A+J,state,dict(integrated_exchange=J,integrated_boundary=dt*v,
            absorption_age=age,active_theoretical_increment=0.,phi_rate=phi,spatial_crossing=cross,
            reactivated_wet_profiles=len(state.cohorts))

    def advance(self,old,end,policy=Policy()):
        self.validate(old)
        if not math.isfinite(end) or not old.time<end<=self.stop or type(policy.max_evaluations) is not int or policy.max_evaluations<1:
            raise ValueError('Epoch time/work bound')
        if old.time<self.release<end:raise EventRequired('Split at explicit boundary forcing jump')
        if end<=self.release:
            # This is an explicit counter-coordinate view of the same stocks,
            # not a foreign-native restore or an average of branch states.
            before=core(old,old.closed_reference+old.reference)
            value,info=self.seed.advance(before,end,policy)
            if value.head<0:
                state=EpochState(**{f.name:getattr(value,f.name) for f in fields(State)})
            else:
                births=tuple(replace(b,reference0=0.,reference1=0.) if b.theta0==b.theta1==.405 else b for b in value.cohorts)
                state=EpochState(**dict(asdict(value),cohorts=births,reference=0.,activation_time=None,closed_reference=value.reference))
            self.validate(state);info['epoch_total']=state.closed_reference+state.reference
            return state,info
        work=0
        def tick():
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Absorption epoch proposal work limit')
        release=None
        if old.activation_time is None:
            if old.time!=self.release:raise EventRequired('Unlocated absorption release')
            right=(.001*(-100)+self.seed.E*old.level**2/2)/(.001+self.seed.E*old.level+self.seed.dry_conductance(old.level))
            if right>=0:raise EventRequired('Drain pressure remains saturated; new phase proof required')
            release=dict(time=self.release,left_head=old.head,inadmissible_saturated_right_head=right,
                unsaturated_right_limit=0.,stock_jump=0.,closed_reference=old.closed_reference,
                reason='Explicit boundary forcing jump, negative algebraic saturated pressure')
        eq=DrainEquations(self,old,end,tick);certificate=eq.certify(-100.,budget=256)
        if certificate['status']!='EXACTLY_ONE_ROOT':
            exc=WorkLimit('Drain root certificate '+certificate['status']);exc.certificate=certificate;raise exc
        lo=-100.;hi=0.
        fl,_,_=self.candidate(old,end,lo,tick);fh,_,_=self.candidate(old,end,hi,tick)
        if not(fl>0>fh):raise EventRequired('Drain numerical physical bracket unavailable')
        for _ in range(64):
            head=(lo+hi)/2;r,state,info=self.candidate(old,end,head,tick)
            if state is not None and abs(r)<=2e-15:break
            if r>0:lo=head
            else:hi=head
        else:raise WorkLimit('Drain numerical scalar iteration limit')
        self.validate(state)
        rm=state.matrix-old.matrix-info['integrated_boundary']-info['integrated_exchange']
        rw=state.macro-old.macro+info['integrated_exchange']
        if max(abs(rm),abs(rw))>2e-14:raise ValueError('Epoch separate water inventories')
        info.update(work_evaluations=work,certificate=certificate,release=release,matrix_residual=rm,macro_residual=rw,
            root_scope='Complete selected head domain[-100,0], source seams and all stock-admissible roots; real frozen coefficient equations, not IEEE/libm or full profile')
        return state,info
