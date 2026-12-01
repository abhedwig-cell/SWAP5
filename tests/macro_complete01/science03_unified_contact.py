"""Experimental unsaturated material-wall owner: births, deaths and geometry.

One original layer1 control cell, fixed reference height1cm. Native end-state
hydraulic feedback and a declared conservative within-step mass path. Numerical
roots remain research results; no full-profile/root-count admission is implied.
"""
from dataclasses import dataclass,asdict,replace
import hashlib
import json
import math
from science03_common_contact import GAUSS
from science03_contact_memory import encoded
from science03_coupled_path import Policy,WorkLimit


class EventRequired(WorkLimit):pass


@dataclass(frozen=True)
class Segment:
    left:float
    right:float
    c0:float
    dc:float
    held:bool
    z0:float
    z1:float


@dataclass(frozen=True)
class Birth:
    begin:float
    end:float
    theta0:float
    theta1:float
    reference0:float
    reference1:float
    w0:float
    dw:float
    c0:float
    dc:float
    first:float
    last:float
    left:float
    right:float

    def fraction(self,x):
        # These are known material/time endpoints. Re-inverting them can lose
        # one ulp in time; sqrt(age) then amplifies that to a false flux jump.
        if x==self.extent(self.first):return self.first
        if x==self.extent(self.last):return self.last
        value=(self.w0-x*self.c0)/(x*self.dc-self.dw)
        return min(self.last,max(self.first,value))
    def born(self,x):
        f=self.fraction(x)
        if f==0.:return self.begin
        if f==1.:return self.end
        return self.begin+(self.end-self.begin)*f
    def extent(self,f):return (self.w0+self.dw*f)/(self.c0+self.dc*f)
    def speed(self,f):
        return (self.dw*self.c0-self.w0*self.dc)/((self.end-self.begin)*(self.c0+self.dc*f)**2)


class Path:
    def __init__(self,old,end,theta,w,dynamic):
        self.old,self.end,self.theta,self.w=old,end,theta,w
        self.dt=end-old.time;self.dtheta=theta-old.theta;self.dw=w-old.macro
        self.dynamic=dynamic;cuts=[0.,1.]
        if dynamic and self.dtheta!=0:
            critical=(.385-old.theta)/self.dtheta
            if 0<critical<1:cuts.append(critical)
        cuts.sort();segments=[]
        for a,b in zip(cuts,cuts[1:]):
            if dynamic and old.theta+self.dtheta*(a+b)/2<.385:
                c0=.05+.95*(.385-old.theta)/(1-(.405-.385))
                dc=-.95*self.dtheta/(1-(.405-.385))
            else:c0=.05;dc=0.
            local=[a,b]
            if self.dw!=dc:
                crossing=(c0-old.macro)/(self.dw-dc)
                if a<crossing<b:local.append(crossing)
            local.sort()
            for left,right in zip(local,local[1:]):
                held=old.macro+self.dw*(left+right)/2>=c0+dc*(left+right)/2
                ca,cb=(old.macro,self.dw) if held else (c0,dc)
                za=1. if held else (old.macro+self.dw*left)/(ca+cb*left)
                zb=1. if held else (old.macro+self.dw*right)/(ca+cb*right)
                segments.append(Segment(left,right,ca,cb,held,za,zb))
        self.segments=tuple(segments)
        self.levels=tuple(sorted(set([old.level]+[s.z0 for s in segments]+[s.z1 for s in segments])))
    def at(self,f):
        theta=self.old.theta+self.dtheta*f;w=self.old.macro+self.dw*f
        pred=.05+max(0.,.95*(.385-theta)/(1-(.405-.385))) if self.dynamic else .05
        c=max(pred,w)
        return c,w/c,.4*math.sqrt(1-c)
    def death(self,x,first):
        for s in self.segments:
            if s.right<=first:continue
            if s.z1<s.z0 and s.z1<x<=s.z0:
                f=(self.old.macro-x*s.c0)/(x*s.dc-self.dw)
                if s.left>=first:return min(s.right,max(s.left,f))
        return 1.
    def births(self,T):
        return [Birth(self.old.time,self.end,self.old.theta,self.theta,self.old.reference,T,
                      self.old.macro,self.dw,s.c0,s.dc,s.left,s.right,s.z0,s.z1)
                for s in self.segments if s.z1>s.z0]
    def committed(self,old_cohorts,T):
        result=list(old_cohorts)
        for s in self.segments:
            if s.z1<s.z0:
                result=[replace(c,right=min(c.right,s.z1)) for c in result if c.left<s.z1]
            elif s.z1>s.z0:
                result.append(Birth(self.old.time,self.end,self.old.theta,self.theta,self.old.reference,T,
                                    self.old.macro,self.dw,s.c0,s.dc,s.left,s.right,s.z0,s.z1))
        return tuple(result)


@dataclass(frozen=True)
class State:
    time:float
    head:float
    theta:float
    matrix:float
    macro:float
    boundary:float
    reference:float
    capacity:float
    level:float
    cohorts:tuple[Birth,...]=()
    revision:int=0


class Model:
    def __init__(self,soil,calibration,dynamic=True,darcy=True,vertical=.001,
                 schedule=((.1,.05),(.2,0.)),temporal_rule='integrated',lateral_basis='source_bulk'):
        if soil.layer!=1 or calibration['layer']!=1:raise ValueError('Unified selected layer1 scope')
        self.soil,self.calibration=soil,dict(calibration)
        self.smax,self.alpha=calibration['smax'],calibration['alpha']
        self.dynamic,self.darcy,self.vertical=dynamic,darcy,vertical
        if temporal_rule not in ('integrated','end_rate'):raise ValueError('Unified temporal rule')
        self.temporal_rule=temporal_rule
        if lateral_basis not in ('source_bulk','intrinsic'):raise ValueError('Unified lateral conductivity basis')
        self.lateral_basis=lateral_basis
        self.schedule=tuple(tuple(x) for x in schedule);self.range=soil.coefficients()[24]
        self.theta0=soil.evaluate(-100.)[0];self.initial_matrix=.95*self.theta0
        last=0.
        for stop,rate in self.schedule:
            if not(math.isfinite(stop) and stop>last and math.isfinite(rate) and rate>=0):raise ValueError('Unified forcing')
            last=stop
    def identity(self):
        identity=dict(soil=self.soil.identity(),coefficients=self.soil.coefficients(),calibration=self.calibration,
                    dynamic=self.dynamic,darcy=self.darcy,vertical=self.vertical,schedule=self.schedule,
                    fraction=.95,depth=1.,static_volume=.05,diameter=10.,shape=1.5,boundary_head=.5,
                    quadrature=GAUSS,temporal_rule=self.temporal_rule,law='UNSATURATED_COMMON_MATERIAL_MASS_PATH_V2')
        # Keep the qualified literal-comparison payload identity unchanged.
        # A corrected intrinsic lateral law is explicitly foreign to that law.
        if self.lateral_basis=='intrinsic':identity['lateral_basis']='INTRINSIC_MATRIX_K_MANUAL_6_32_6_35'
        return identity
    def supply(self,t):
        begin=total=0.
        for stop,rate in self.schedule:
            total+=rate*max(0.,min(t,stop)-begin);begin=stop
        return total
    def rate(self,a,b):
        begin=0.
        for stop,rate in self.schedule:
            if begin<=a<stop:
                if b>stop:raise EventRequired('Split at actual inflow boundary')
                return rate
            begin=stop
        raise EventRequired('Beyond selected forcing interval')
    def capacity(self,theta,w):
        predicted=.05+max(0.,.95*(.385-theta)/(1-(.405-.385))) if self.dynamic else .05
        return max(predicted,w)
    def initial(self):
        c=self.capacity(self.theta0,0.)
        return State(0.,-100.,self.theta0,self.initial_matrix,0.,0.,0.,c,0.)
    def validate(self,s):
        if not all(math.isfinite(x) for x in (s.time,s.head,s.theta,s.matrix,s.macro,s.boundary,s.reference,s.capacity,s.level)):
            raise ValueError('Unified nonfinite state')
        if not(0<=s.time and -100<=s.head<0 and self.theta0<=s.theta<.405 and s.macro>=0 and s.reference>=0):
            raise ValueError('Unified unsaturated domain')
        if type(s.revision) is not int or s.revision<0 or len(s.cohorts)>4096:raise ValueError('Unified history bounds')
        native=self.soil.evaluate(s.head)[0];c=self.capacity(s.theta,s.macro)
        if max(abs(native-s.theta),abs(s.matrix-.95*s.theta),abs(c-s.capacity),abs(s.level-s.macro/c))>2e-14:
            raise ValueError('Unified constitutive inventory')
        if abs(s.matrix+s.macro-self.initial_matrix-self.supply(s.time)-s.boundary)>2e-14:
            raise ValueError('Unified independent external inventory')
        height=0.
        for b in s.cohorts:
            if not all(math.isfinite(x) for x in asdict(b).values()):raise ValueError('Unified nonfinite birth profile')
            if not(b.begin<b.end<=s.time and b.left<b.right and 0<=b.first<b.last<=1
                   and self.theta0<=b.theta0<=b.theta1<.405 and 0<=b.reference0<=b.reference1<=s.reference+2e-14):
                raise ValueError('Unified birth history')
            if abs(b.left-height)>2e-14 or b.speed((b.first+b.last)/2)<=0:raise ValueError('Unified material coverage')
            if b.left<b.extent(b.first)-2e-14 or b.right>b.extent(b.last)+2e-14:raise ValueError('Unified retained material bounds')
            height=b.right
        if abs(height-s.level)>2e-14:raise ValueError('Unified wet extent/history')
    def native(self,s):
        self.validate(s);body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return b'S3U00002'+hashlib.sha256(body).digest()+body
    def restore(self,data):
        if not(40<=len(data)<=8000000) or data[:8]!=b'S3U00002':raise ValueError('Unified native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Unified native checksum')
        d=json.loads(data[40:])
        if set(d)!={'identity','state'} or encoded(d['identity'])!=encoded(self.identity()):raise ValueError('Unified native identity')
        item=d['state'];s=State(**dict(item,cohorts=tuple(Birth(**x) for x in item['cohorts'])))
        self.validate(s);return s
    def candidate(self,old,end,head,tick):
        tick();dt=end-old.time;R=self.rate(old.time,end)
        theta,k,_=self.soil.evaluate(head);m=.95*theta;v=self.vertical*(.5-head)
        w=old.macro+(old.matrix-m)+dt*(R+v)
        if not(0<=w<=old.capacity and old.theta<=theta<=.405):raise EventRequired('Outside unsaturated water/capacity bracket')
        path=Path(old,end,theta,w,self.dynamic)
        factor=1-(1-self.calibration['factor'])*((.405-theta)/self.range)**self.alpha
        basis=.95 if self.lateral_basis=='source_bulk' else 1.
        E=(8*1.5/100)*basis*k*factor if self.darcy else 0.
        points=[];theory=0.;births=path.births(0.)
        if self.temporal_rule=='integrated':groups=((False,old.cohorts),(True,births))
        else:
            live=path.committed(old.cohorts,0.)
            groups=((False,tuple(p for p in live if p.end<=old.time)),
                    (True,tuple(p for p in live if p.end==end)))
        for is_new,profiles in groups:
            for profile in profiles:
                cuts=sorted(set([profile.left,profile.right]+[x for x in path.levels if profile.left<x<profile.right]))
                anchor=end if (is_new or self.temporal_rule=='end_rate') else old.time
                for left,right in zip(cuts,cuts[1:]):
                    a=profile.born(left);b=profile.born(right)
                    low=math.sqrt(max(0.,anchor-b));high=math.sqrt(max(0.,anchor-a));half=(high-low)/2
                    for node,weight in GAUSS:
                        tick();u=low+half*(1+node);born=anchor-u*u
                        f=min(profile.last,max(profile.first,(born-profile.begin)/(profile.end-profile.begin)))
                        x=profile.extent(f);dx=half*weight*2*u*profile.speed(f)
                        theta_birth=profile.theta0+(profile.theta1-profile.theta0)*f
                        S0=self.smax*((.405-theta_birth)/self.range)**self.alpha
                        if self.temporal_rule=='end_rate':
                            c,z,gamma=path.at(1.)
                            kernel=dt*gamma/(2*u)
                            theory+=dx*S0*kernel
                            birth_counter=profile.reference0+(profile.reference1-profile.reference0)*f
                            points.append((dx,((dt,gamma/(2*u),E*max(0.,z-head-x)),),is_new,f,birth_counter))
                            continue
                        first=(born-old.time)/dt if is_new else 0.
                        stop=old.time+dt*path.death(x,first)
                        start=born if is_new else old.time
                        lower=math.sqrt(max(0.,start-born));upper=math.sqrt(max(0.,stop-born));h=(upper-lower)/2
                        inner=[];gamma_integral=0.
                        for nd,wt in GAUSS:
                            tick();age=lower+h*(1+nd);time=born+age*age
                            frac=min(1.,max(0.,(time-old.time)/dt));c,z,gamma=path.at(frac)
                            gamma_integral+=h*wt*gamma
                            inner.append((h*wt,gamma,2*age*E*max(0.,z-head-x)))
                        theory+=dx*S0*gamma_integral
                        birth_counter=profile.reference0+(profile.reference1-profile.reference0)*f
                        points.append((dx,inner,is_new,f,birth_counter))
        T=old.reference+theory/.95;amount=0.
        for dx,inner,is_new,f,Tb in points:
            if is_new:Tb=old.reference+f*(T-old.reference)
            deficit=max(0.,.405+T-Tb-theta)
            Sact=self.smax*(deficit/self.range)**self.alpha
            amount+=dx*sum(weight*max(gamma*Sact,darcy) for weight,gamma,darcy in inner)
        c,z,_=path.at(1.)
        state=State(end,head,theta,m,w,old.boundary+dt*v,T,c,z,path.committed(old.cohorts,T),old.revision+1)
        residual=(m-old.matrix)-dt*v-amount
        return residual,state,dict(integrated_exchange=amount,integrated_boundary=dt*v,
                                   theoretical_increment=T-old.reference,path_segments=[asdict(s) for s in path.segments],
                                   born_profiles=len(births),old_profiles=len(old.cohorts),material_nodes=len(points))
    def advance(self,old,end,policy=Policy(),solver='ridders'):
        self.validate(old)
        if not math.isfinite(end) or end<=old.time or type(policy.max_evaluations) is not int or policy.max_evaluations<1:
            raise ValueError('Unified time/work bounds')
        if solver not in ('ridders','bisection'):raise ValueError('Unified numerical solver')
        self.rate(old.time,end);work=0;dt=end-old.time
        def tick():
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Unified quadrature/source work limit')
        def water(h):
            tick();theta=self.soil.evaluate(h)[0]
            return old.macro+(old.matrix-.95*theta)+dt*(self.rate(old.time,end)+self.vertical*(.5-h))
        lo=old.head;hi=0.
        def bound(target):
            a=old.head;b=0.
            for _ in range(64):
                x=(a+b)/2;w=water(x)
                if abs(w-target)<2e-16:return x
                if w>target:a=x
                else:b=x
            return (a+b)/2
        if water(lo)>old.capacity:lo=bound(old.capacity)
        if water(hi)<0:hi=bound(0.)
        # Move only the numerical bracket into its closed physical domain;
        # endpoint roundoff is handled by monotone nextafter, never water clipping.
        while water(lo)>old.capacity:lo=math.nextafter(lo,hi)
        while water(hi)<0:hi=math.nextafter(hi,lo)
        fl,_,_=self.candidate(old,end,lo,tick);fh,_,_=self.candidate(old,end,hi,tick)
        if not(fl<0<fh):raise EventRequired('Unsaturated physical root bracket unavailable; event/controller required')
        root_trace=[]
        for iterations in range(64):
            head=(lo+hi)/2;r,state,info=self.candidate(old,end,head,tick)
            root_trace.append(dict(iteration=iterations,kind='mid',head=head,residual=r,lo=lo,hi=hi,
                                   level=state.level,reference=state.reference,material_nodes=info['material_nodes']))
            if abs(r)<=2e-15:break
            if solver=='ridders':
                denominator=math.sqrt(r*r-fl*fh)
                trial=head-(head-lo)*r/denominator if denominator else head
                if lo<trial<hi and trial!=head:
                    ftrial,candidate_state,candidate_info=self.candidate(old,end,trial,tick)
                    root_trace.append(dict(iteration=iterations,kind='ridders',head=trial,residual=ftrial,
                                           level=candidate_state.level,reference=candidate_state.reference,
                                           material_nodes=candidate_info['material_nodes']))
                    if abs(ftrial)<=2e-15:
                        head,r,state,info=trial,ftrial,candidate_state,candidate_info;break
                    if r*ftrial<0:
                        if trial<head:lo,fl,hi,fh=trial,ftrial,head,r
                        else:lo,fl,hi,fh=head,r,trial,ftrial
                    elif fl*ftrial<0:hi,fh=trial,ftrial
                    else:lo,fl=trial,ftrial
                    continue
            if r>0:hi,fh=head,r
            else:lo,fl=head,r
        else:
            error=WorkLimit('Unified scalar iteration bound');error.root_trace=root_trace;raise error
        self.validate(state)
        matrix=state.matrix-old.matrix-info['integrated_boundary']-info['integrated_exchange']
        macro=state.macro-old.macro-dt*self.rate(old.time,end)+info['integrated_exchange']
        if max(abs(matrix),abs(macro))>2e-14:raise ValueError('Unified independent separate inventories')
        info.update(matrix_residual=matrix,macro_residual=macro,work_evaluations=work,iterations=iterations+1,
                    solver=solver,root_status='NUMERIC_ROOT_FOUND_GLOBAL_ROOT_COUNT_UNKNOWN',
                    qualification_limit='Experimental numerical composition; no inherited full-bracket interval or production admission')
        return state,info
