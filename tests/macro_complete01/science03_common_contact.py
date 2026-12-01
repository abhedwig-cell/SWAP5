"""Experimental common-mean reference and space-time receding contact owner.

One uniform material event; actual layer1 constitutive coefficients. No births,
rewetting, empty pore, saturation or production provider are silently added.
"""
from dataclasses import dataclass,asdict
import hashlib
import json
import math
from science03_native_interval import Equations,I,V,D
from science03_held_geometry import positive
from science03_contact_memory import encoded
from science03_coupled_path import Policy,WorkLimit

GAUSS=((-.9602898564975363,.1012285362903763),(-.7966664774136267,.2223810344533745),
       (-.5255324099163290,.3137066458778873),(-.1834346424956498,.3626837833783620),
       (.1834346424956498,.3626837833783620),(.5255324099163290,.3137066458778873),
       (.7966664774136267,.2223810344533745),(.9602898564975363,.1012285362903763))


def pos(x):return positive(x) if isinstance(x,V) else max(0.,x)
def minimum(a,b):
    if not isinstance(a,V) and not isinstance(b,V):return min(a,b)
    a=a if isinstance(a,V) else V(a);b=b if isinstance(b,V) else V(b)
    if a.v.hi<=b.v.lo:return a
    if b.v.hi<=a.v.lo:return b
    return V(I(min(a.v.lo,b.v.lo),min(a.v.hi,b.v.hi)),a.d.hull(b.d))


def geometry(theta,w):
    sub=.405-.385
    predicted=.05+pos(.95*(.405-theta-sub)/(1-sub))
    if isinstance(w,V):
        if w.v.lo>=predicted.v.hi:return w,V(1)
        if w.v.hi<=predicted.v.lo:return predicted,pos(w/predicted)
    c=predicted+pos(w-predicted)
    return c,minimum(1.,pos(w/c))


def power(x,a,derivative):
    # Value-only enclosure at the saturation endpoint needs no undefined
    # fractional-power derivative. Actual derivative boxes still refuse there.
    if isinstance(x,V) and not derivative:return V(x.v**D.from_float(a))
    return x**a


def candidate(model,old,end,h,theta,k,derivative=False):
    dt=end-old.time;m=.95*theta;v=model.vertical*(.5-h)
    w=old.macro+(old.matrix-m)+dt*v
    c,z=geometry(theta,w);g=.4*((1-c)**.5)
    u0=math.sqrt(old.time);u1=math.sqrt(end);half=(u1-u0)/2
    points=[];theory=0.
    for node,weight in GAUSS:
        u=u0+half*(1+node);f=(u*u-old.time)/dt
        gi=old.gamma+(g-old.gamma)*f;zi=old.level+(z-old.level)*f
        points.append((u,half*weight,gi,zi));theory+=half*weight*gi*zi
    T=old.reference+model.s0/.95*theory
    Sact=model.smax*power(pos((.405+T-theta)/model.range),model.alpha,derivative)
    sf=1-(1-.33)*power(pos((.405-theta)/model.range),model.alpha,derivative)
    effective=(8*1.5/100)*.95*k*sf
    amount=0.
    for u,weight,gi,zi in points:
        phi=gi*Sact
        if model.pure:J=phi*zi
        else:
            e=2*u*effective
            cross=minimum(zi,pos(zi-h-phi/e))
            J=e*((zi-h)*cross-cross*cross/2)+phi*(zi-cross)
        amount+=weight*J
    return m,w,c,z,g,T,amount/dt,v


class Equation(Equations):
    def __init__(self,model,old,end):
        super().__init__(model.soil.coefficients(),old.matrix,0.,end-old.time,
                         model.soil.parallel,depth=.95,vertical=model.vertical)
        self.model,self.old,self.end=model,old,end
    def evaluate(self,box,region,derivative=False):
        h=V(box,1 if derivative else 0);theta,k=self.curves(h,region)
        m,w,c,z,g,T,j,v=candidate(self.model,self.old,self.end,h,theta,k,derivative)
        margins=[w.v,I(self.old.macro)-w.v]
        if self.old.level<1:margins.append(I(self.old.level)-z.v)
        margin=I(min(x.lo for x in margins),min(x.hi for x in margins))
        if margin.hi<0:return None,margin
        if derivative and margin.lo<=0:raise ValueError('Unresolved receding stock/contact domain')
        return (self.old.matrix-m)/self.dt+v+j,margin


@dataclass(frozen=True)
class State:
    time:float
    head:float
    matrix:float
    macro:float
    boundary:float
    reference:float
    capacity:float
    level:float
    gamma:float
    revision:int=0


class Model:
    def __init__(self,soil,calibration,pure=False):
        self.soil,self.calibration,self.pure=soil,dict(calibration),pure
        if soil.layer!=1 or calibration['layer']!=1:raise ValueError('Common contact soil scope')
        self.smax,self.alpha=calibration['smax'],calibration['alpha']
        if not (math.isfinite(self.smax) and self.smax>0 and 0<self.alpha<1):raise ValueError('Common contact coefficients')
        self.vertical=0. if pure else .001;self.range=soil.coefficients()[24]
        self.theta0=soil.evaluate(-100.)[0]
        self.initial_matrix=.95*self.theta0
        self.initial_macro=.05+.95*(.405-self.theta0-(.405-.385))/(1-(.405-.385))
        self.s0=self.smax*((.405-self.theta0)/self.range)**self.alpha
    def identity(self):
        return dict(soil=self.soil.identity(),coefficients=self.soil.coefficients(),calibration=self.calibration,
                    initial_head=-100.,event_birth=0.,event_birth_counter=0.,event_s0=self.s0,
                    fixed_matrix_fraction=.95,static_volume=.05,depth=1.,polygon_diameter=10.,shape=1.5,
                    vertical=self.vertical,boundary_head=.5,inflow=0.,pure_philip=self.pure,gauss=GAUSS,
                    closure='COMMON_MATRIX_REFERENCE_SPACE_TIME_OVERLAP_UNIFORM_RECEDING_EVENT_V1')
    def initial(self):
        c=self.initial_macro
        return State(0.,-100.,self.initial_matrix,c,0.,0.,c,1.,.4*math.sqrt(1-c))
    def validate(self,s):
        if not all(math.isfinite(x) for x in asdict(s).values()):raise ValueError('Common contact nonfinite')
        if type(s.revision) is not int or s.revision<0 or not(0<=s.time and -100<=s.head<0 and 0<s.macro<=self.initial_macro and s.reference>=0):
            raise ValueError('Common contact state domain')
        theta=self.soil.evaluate(s.head)[0]
        c,z=geometry(theta,s.macro)
        if max(abs(s.matrix-.95*theta),abs(s.capacity-c),abs(s.level-z),abs(s.gamma-.4*math.sqrt(1-c)))>2e-14:
            raise ValueError('Common contact constitutive state')
        if abs(s.matrix+s.macro-self.initial_matrix-self.initial_macro-s.boundary)>2e-14:
            raise ValueError('Common contact external water')
        if self.pure and abs(theta-self.theta0-s.reference)>2e-13:raise ValueError('Pure Philip reference invariant')
    def native(self,s):
        self.validate(s);body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return b'S3R00001'+hashlib.sha256(body).digest()+body
    def restore(self,data):
        if not(40<=len(data)<=100000) or data[:8]!=b'S3R00001':raise ValueError('Common contact native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Common contact native checksum')
        doc=json.loads(data[40:])
        if set(doc)!={'identity','state'} or encoded(doc['identity'])!=encoded(self.identity()):raise ValueError('Common contact native identity')
        s=State(**doc['state']);self.validate(s)
        if self.native(s)!=data:raise ValueError('Common contact native canonical')
        return s
    def advance(self,old,end,policy=Policy()):
        self.validate(old)
        if not math.isfinite(end) or end<=old.time or type(policy.max_evaluations) is not int or policy.max_evaluations<1:
            raise ValueError('Common contact proposal domain')
        eq=Equation(self,old,end);cert=eq.certify(old.head,min(256,policy.max_evaluations))
        cert['scope']='Declared positive-quadrature real equations; physical quantity is minimum receding/contact/stock margin'
        if cert['status']!='EXACTLY_ONE_ROOT':
            error=WorkLimit('Common contact root '+cert['status']);error.certificate=cert;raise error
        work=cert['boxes_used'];dt=end-old.time
        def at(h):
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Common contact source work')
            theta,k,_=self.soil.evaluate(h);values=candidate(self,old,end,h,theta,k)
            m,w,c,z,g,T,j,v=values
            if not (0<w<=old.macro and z<=old.level+1e-14):raise ValueError('Common native receding domain')
            return (old.matrix-m)/dt+v+j,values
        lo,hi=map(float,cert['roots'][0]['head'])
        if at(lo)[0]<=0 or at(hi)[0]>=0:raise ValueError('Native/certificate endpoint signs')
        for iteration in range(64):
            h=(lo+hi)/2;f,values=at(h)
            if abs(f*dt)<=2e-15:break
            if f>0:lo=h
            else:hi=h
        else:raise WorkLimit('Common contact scalar iterations')
        m,w,c,z,g,T,j,v=values
        s=State(end,h,m,w,old.boundary+dt*v,T,c,z,g,old.revision+1)
        self.validate(s);rm=m-old.matrix-dt*(v+j);rw=w-old.macro+dt*j
        if max(abs(rm),abs(rw))>2e-14:raise ValueError('Common contact separate water')
        return s,dict(certificate=cert,work_evaluations=work,matrix_residual=rm,macro_residual=rw,
                      integrated_exchange=dt*j,integrated_boundary=dt*v,reference_increment=T-old.reference,
                      constant_size_uniform_event_native=True,iterations=iteration+1)
