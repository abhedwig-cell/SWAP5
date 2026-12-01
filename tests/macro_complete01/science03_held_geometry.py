"""Conservative fully wet, water-held-open geometry/history composition.

Selected original layer-1 normal-shrink branch, one unit-height cell. This is
an experimental owner, not a production provider or a general contact solver.
Matrix water uses the original fixed static matrix fraction. Theoretical
sorption reference retains its original moisture normalization; it is not water.
"""
from dataclasses import dataclass,asdict
import hashlib
import json
import math
from science03_native_interval import Equations,I,V,D
from science03_contact_memory import encoded
from science03_coupled_path import Policy,WorkLimit


def positive(x):
    if x.v.hi<=0:return V(0)
    if x.v.lo>=0:return x
    return V(I(0,x.v.hi),x.d.hull(0))


class Equation(Equations):
    def __init__(self,model,old,end):
        super().__init__(model.soil.coefficients(),old.matrix,0.,end-old.time,
                         model.soil.parallel,depth=.95)
        self.model,self.old,self.end=model,old,end
        self.age0=D.from_float(.5+old.time);self.age1=D.from_float(.5+end)
        self.du=(I(self.age1)**D('.5'))-(I(self.age0)**D('.5'))
        # Integral of a linearly interpolated Gamma against d sqrt(age).
        self.weight=self.du*self.du*((I(self.age1)**D('.5'))+2*(I(self.age0)**D('.5')))/(3*self.dt)

    def evaluate(self,box,region,derivative=False):
        h=V(box,1 if derivative else 0);theta,k=self.curves(h,region)
        M=self.depth*theta
        w=self.old.macro+self.old.matrix-M+self.dt*self.vertical*(self.boundary_head-h)
        # Original layer1 is in its normal-shrink region on this head box.
        # S=thetaS-theta; minimum subsidence .02 dominates natural subsidence.
        predicted=V(.05)+positive(V(.95)*(V(.405)-theta-V(self.model.submin)) / V(1-self.model.submin))
        margins=[w.v,predicted.v*0+self.old.macro-w.v,w.v-predicted.v]
        margin=I(min(x.lo for x in margins),min(x.hi for x in margins))
        if margin.hi<0:return None,margin
        if derivative and margin.lo<=0:raise ValueError('Unresolved held-open geometry domain')
        gamma=V(.4)*((1-w)**D('.5'))
        old_gamma=self.model.gamma(self.old.macro)
        B=V(self.old.reference)+self.model.s0*(V(old_gamma)*self.du+(gamma-old_gamma)*self.weight)
        deficit=positive((V(.405)+B-theta)/V(self.model.theta_range))
        phi=gamma*self.model.smax*(deficit**D('.5'))/(2*(I(self.age1)**D('.5')))
        factor=1-(V(1)-self.parallel)*(positive((V(.405)-theta)/V(self.model.theta_range))**D('.5'))
        effective=self.geometry*k*factor
        cross=positive(1-h-phi/effective).cap(1)
        flux=effective*((1-h)*cross-cross*cross/2)+phi*(1-cross)
        residual=(self.old.matrix-M)/self.dt+self.vertical*(self.boundary_head-h)+flux
        return residual,margin


@dataclass(frozen=True)
class State:
    time:float
    head:float
    matrix:float
    macro:float
    boundary:float
    reference:float
    epochs:tuple[tuple[float,float],...]
    revision:int=0


class Model:
    def __init__(self,soil,smax=.03):
        if soil.layer!=1 or not math.isfinite(smax) or smax<0:raise ValueError('Held-geometry input scope')
        self.soil,self.smax=soil,smax
        theta=soil.evaluate(-100.)[0]
        self.initial_matrix=.95*theta
        self.initial_macro=self.predicted(theta)
        self.theta_range=soil.coefficients()[24]
        self.s0=smax*((.405-theta)/self.theta_range)**.5

    submin=.405-.385
    @staticmethod
    def predicted(theta):return .05+max(0.,.95*(.405-theta-Model.submin)/(1-Model.submin))
    @staticmethod
    def gamma(water):return .4*math.sqrt(1-water)
    def identity(self):
        return dict(soil=self.soil.identity(),coefficients=self.soil.coefficients(),
                    smax=self.smax,s0=self.s0,static_fraction=.05,depth=1.,polygon_diameter=10.,
                    initial_head=-100.,initial_age=.5,inflow=0.,vertical=.001,boundary_head=.5,
                    darcy_geometry=.0001,minimum_subsidence=self.submin,theta_range=self.theta_range,
                    geometry_branch='LAYER1_NORMAL_SHRINK_MINIMUM_SUBSIDENCE_WATER_HELD_OPEN_FULL_WALL')
    def initial(self):
        g=self.gamma(self.initial_macro)
        return State(0.,-100.,self.initial_matrix,self.initial_macro,0.,g*self.s0*math.sqrt(.5),((0.,g),))

    def validate(self,s):
        if not all(math.isfinite(x) for x in (s.time,s.head,s.matrix,s.macro,s.boundary,s.reference)):
            raise ValueError('Held geometry nonfinite')
        if not(0<=s.time and -100<=s.head<0 and .05<=s.macro<=self.initial_macro and s.reference>=0):
            raise ValueError('Held geometry state bounds')
        theta=self.soil.evaluate(s.head)[0]
        if theta < .320705 or s.macro+2e-14<self.predicted(theta):raise ValueError('Held geometry branch')
        if abs(s.matrix-.95*theta)>2e-14:raise ValueError('Fixed matrix reference stock')
        if abs(s.matrix+s.macro-self.initial_matrix-self.initial_macro-s.boundary)>2e-14:
            raise ValueError('Held geometry external mass')
        if type(s.revision) is not int or s.revision<0 or len(s.epochs)!=s.revision+1 or len(s.epochs)>20001:
            raise ValueError('Held geometry history length/revision')
        if s.epochs[0]!=(0.,self.gamma(self.initial_macro)) or s.epochs[-1]!=(s.time,self.gamma(s.macro)):
            raise ValueError('Held geometry history endpoint')
        # Reconstruct the independent theoretical reference from accepted epochs.
        reference=self.gamma(self.initial_macro)*self.s0*math.sqrt(.5);previous=-1.
        for t,g in s.epochs:
            if not(math.isfinite(t) and math.isfinite(g) and t>previous and .0<g<.4):raise ValueError('Held geometry epochs')
            previous=t
        for (t0,g0),(t1,g1) in zip(s.epochs,s.epochs[1:]):
            u0=math.sqrt(.5+t0);u1=math.sqrt(.5+t1);du=(t1-t0)/(u1+u0)
            reference+=self.s0*(g0*du+(g1-g0)*du*du*(u1+2*u0)/(3*(t1-t0)))
        if abs(reference-s.reference)>2e-14:raise ValueError('Held geometry theoretical memory')

    def native(self,s):
        self.validate(s);body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return b'S3G10001'+hashlib.sha256(body).digest()+body
    def restore(self,data):
        if not(40<=len(data)<=4000000) or data[:8]!=b'S3G10001':raise ValueError('Held geometry native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Held geometry native checksum')
        doc=json.loads(data[40:])
        if set(doc)!={'identity','state'} or encoded(doc['identity'])!=encoded(self.identity()):raise ValueError('Held geometry native physics')
        item=doc['state'];s=State(**dict(item,epochs=tuple(tuple(x) for x in item['epochs'])))
        self.validate(s)
        if self.native(s)!=data:raise ValueError('Held geometry noncanonical native')
        return s

    def advance(self,old,end,policy=Policy()):
        self.validate(old)
        if not math.isfinite(end) or end<=old.time or type(policy.max_evaluations) is not int or policy.max_evaluations<1:
            raise ValueError('Held geometry time/policy')
        equation=Equation(self,old,end)
        certificate=equation.certify(old.head,min(256,policy.max_evaluations))
        certificate['physical_domain_quantity']='min(W,Cold-W,W-Cpred), not water level'
        certificate['scope']='Selected fully wet held-open geometry/history real equations'
        if certificate['status']!='EXACTLY_ONE_ROOT':
            error=WorkLimit('Held geometry root '+certificate['status']);error.certificate=certificate;raise error
        work=certificate['boxes_used'];dt=end-old.time
        def at(h):
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Held geometry source work')
            theta,k,_=self.soil.evaluate(h);m=.95*theta;v=.001*(.5-h)
            w=old.macro+old.matrix-m+dt*v
            if not self.predicted(theta)<=w<=old.macro:raise ValueError('Source held-open stock domain')
            gamma=self.gamma(w);g0=self.gamma(old.macro)
            u0=math.sqrt(.5+old.time);u1=math.sqrt(.5+end);du=dt/(u1+u0)
            reference=old.reference+self.s0*(g0*du+(gamma-g0)*du*du*(u1+2*u0)/(3*dt))
            phi=gamma*self.smax*((.405+reference-theta)/self.theta_range)**.5/(2*u1)
            effective=.0001*k*(1-(1-self.soil.parallel)*((.405-theta)/self.theta_range)**.5)
            cross=min(1.,max(0.,1-h-phi/effective))
            j=effective*((1-h)*cross-cross*cross/2)+phi*(1-cross)
            return (old.matrix-m)/dt+v+j,m,w,v,j,reference
        lo,hi=map(float,certificate['roots'][0]['head'])
        if at(lo)[0]<=0 or at(hi)[0]>=0:raise ValueError('Held geometry native/real root signs')
        for iteration in range(64):
            h=(lo+hi)/2;f,m,w,v,j,ref=at(h)
            if abs(f*dt)<=2e-15:break
            if f>0:lo=h
            else:hi=h
        else:raise WorkLimit('Held geometry root iterations')
        s=State(end,h,m,w,old.boundary+dt*v,ref,old.epochs+((end,self.gamma(w)),),old.revision+1)
        self.validate(s)
        rm=m-old.matrix-dt*(v+j);rw=w-old.macro+dt*j
        if max(abs(rm),abs(rw))>2e-14:raise ValueError('Held geometry separate stock residuals')
        return s,dict(certificate=certificate,work_evaluations=work,matrix_residual=rm,macro_residual=rw,
                      exchange=j,boundary=v,predicted_capacity=self.predicted(m/.95),actual_capacity=w,
                      wall_gamma=self.gamma(w),theoretical_reference=ref,level=1.,iterations=iteration+1)
