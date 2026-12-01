"""Causal newborn-contact Volterra benchmark with a common matrix reference.

Pure absorption, fixed geometry, rising wall. Birth theta/T are interpolated
together inside each birth interval; no candidate-end theta substitution.
"""
from dataclasses import dataclass,asdict
import hashlib
import json
import math
from science03_common_contact import GAUSS
from science03_native_interval import I,D
from science03_contact_memory import encoded
from science03_coupled_path import Policy,WorkLimit


@dataclass(frozen=True)
class Birth:
    begin:float
    end:float
    speed:float
    reference_begin:float
    reference_end:float


@dataclass(frozen=True)
class State:
    time:float=0.
    level:float=0.
    reference:float=0.
    cohorts:tuple[Birth,...]=()
    revision:int=0


class Model:
    def __init__(self,calibration,theta0,source_identity,constant=False):
        self.calibration=dict(calibration);self.theta0=theta0;self.source_identity=source_identity
        self.smax=calibration['smax'];self.alpha=calibration['alpha']
        self.area=.05;self.fraction=.95;self.gamma=.4*math.sqrt(.95);self.inflow=.05
        self.range=.405-.055;self.constant=constant
        self.initial_s0=self.smax*((.405-theta0)/self.range)**self.alpha
        if not(.055<theta0<.405 and 0<self.alpha<1 and self.smax>0):raise ValueError('Newborn parameters')
    def identity(self):
        return dict(calibration=self.calibration,theta0=self.theta0,source_identity=self.source_identity,
                    area=self.area,fraction=self.fraction,gamma=self.gamma,inflow=self.inflow,
                    constant_initial_s0=self.constant,gauss=GAUSS,
                    law='PURE_ABSORPTION_COMMON_MEAN_CAUSAL_BIRTH_COLLOCATION_V1')
    def initial(self):return State()
    def validate(self,s):
        if not all(math.isfinite(x) for x in (s.time,s.level,s.reference)) or not(0<=s.time and 0<=s.level<1 and 0<=s.reference<.405-self.theta0):
            raise ValueError('Newborn state bounds')
        if type(s.revision) is not int or len(s.cohorts)!=s.revision or s.revision>4096:raise ValueError('Newborn history layout')
        if abs(self.fraction*s.reference+self.area*s.level-self.inflow*s.time)>2e-14:raise ValueError('Newborn independent water ledger')
        last=T=height=0.
        for c in s.cohorts:
            if not all(math.isfinite(x) for x in asdict(c).values()):raise ValueError('Newborn nonfinite history')
            if not(c.begin==last and c.end>c.begin and c.speed>=0 and c.reference_begin==T and c.reference_end>=T):
                raise ValueError('Newborn history order/counter')
            height+=c.speed*(c.end-c.begin);last=c.end;T=c.reference_end
            if abs(self.fraction*T+self.area*height-self.inflow*last)>2e-14:
                raise ValueError('Newborn historical water ledger')
        if last!=s.time or T!=s.reference or abs(height-s.level)>2e-14:raise ValueError('Newborn history/extent')
    def points(self,a,b,end):
        u0=math.sqrt(max(0.,end-b));u1=math.sqrt(end-a);half=(u1-u0)/2
        for node,weight in GAUSS:
            u=u0+half*(1+node)
            f=min(1.,max(0.,(end-u*u-a)/(b-a)))
            yield half*weight*2*u*u,f
    def profile(self,Ta,Tb,a,b,end,interval=False):
        value=I(0) if interval else 0.
        for weight,f in self.points(a,b,end):
            if self.constant:S=I(self.initial_s0) if interval else self.initial_s0
            else:
                theta=(I(self.theta0)+Ta+(Tb-Ta)*f) if interval else self.theta0+Ta+(Tb-Ta)*f
                deficit=(I(.405)-theta)/I(self.range) if interval else (.405-theta)/self.range
                S=self.smax*(deficit**(D.from_float(self.alpha) if interval else self.alpha))
            value=value+S*weight
        return value
    def advance(self,old,end,policy=Policy()):
        self.validate(old)
        if len(old.cohorts)>=4096:raise WorkLimit('Newborn cohort format bound')
        if not math.isfinite(end) or end<=old.time or self.inflow*end/self.fraction>=.405-self.theta0:
            raise ValueError('Newborn time/saturation scope')
        if type(policy.max_evaluations) is not int or policy.max_evaluations<1:raise ValueError('Newborn work policy')
        work=0
        def tick(n=1):
            nonlocal work
            work+=n
            if work>policy.max_evaluations:raise WorkLimit('Newborn history/quadrature work limit')
        dt=end-old.time;past=0.;past_old=0.;pastI=I(0)
        for c in old.cohorts:
            tick(24)
            past+=c.speed*self.profile(c.reference_begin,c.reference_end,c.begin,c.end,end)
            past_old+=c.speed*self.profile(c.reference_begin,c.reference_end,c.begin,c.end,old.time)
            pastI=pastI+self.profile(I(c.reference_begin),I(c.reference_end),c.begin,c.end,end,True)*c.speed
        def residual(z,interval=False):
            tick(8)
            T=(I(self.inflow)*end-I(self.area)*z)/I(self.fraction) if interval else (self.inflow*end-self.area*z)/self.fraction
            speed=(z-old.level)/dt
            integral=self.profile(I(old.reference) if interval else old.reference,T,old.time,end,end,interval)
            amount=(pastI if interval else past)+speed*integral
            theoretical=(I(self.gamma)/I(self.fraction) if interval else self.gamma/self.fraction)*amount
            return T-theoretical,T,integral
        lo=old.level;hi=min(1.,(self.inflow*end-self.fraction*old.reference)/self.area)
        left,_,_=residual(I(lo),True);right,_,_=residual(I(hi),True)
        if not(left.lo>0 and right.hi<0):
            error=WorkLimit('Newborn physical root bracket not certified')
            error.certificate=dict(status='UNKNOWN',left=left.record(),right=right.record());raise error
        cert=dict(status='EXACTLY_ONE_ROOT',level_box=[lo,hi],left=left.record(),right=right.record(),
                  derivative_upper_bound=(-I(self.area)/I(self.fraction)).record(),
                  proof='Tmass strictly decreases with z; nonnegative new speed and every birth SP increase with z. Past births are frozen. Hence residual derivative <= -C/F <0 over the whole selected physical bracket.',
                  scope='Declared real positive-Gauss Volterra collocation equations, not IEEE/libm or full profile.')
        for iterations in range(64):
            z=(lo+hi)/2;r,T,integral=residual(z)
            if abs(r*self.fraction)<=2e-15:break
            if r>0:lo=z
            else:hi=z
        else:raise WorkLimit('Newborn root iteration limit')
        c=Birth(old.time,end,(z-old.level)/dt,old.reference,T)
        s=State(end,z,T,old.cohorts+(c,),old.revision+1);self.validate(s)
        # Form one physical interval exchange from the independently evaluated
        # two cumulative Philip potentials, rather than define it by stock change.
        exchange=self.gamma*(past+c.speed*integral-past_old)
        matrix=self.fraction*(T-old.reference)-exchange
        macro=self.area*(z-old.level)-self.inflow*dt+exchange
        if max(abs(matrix),abs(macro))>2e-14:raise ValueError('Newborn independent stock/potential residuals')
        if self.constant:wrong=integral
        else:
            endS=self.smax*((.405-self.theta0-T)/self.range)**self.alpha
            wrong=endS*(2/3)*dt**1.5
            if integral+1e-16<wrong:raise ValueError('Birth-time sorptivity monotonicity')
        return s,dict(certificate=cert,work_evaluations=work,iterations=iterations+1,
                      matrix_potential_residual=matrix,macro_residual=macro,
                      cumulative_potential_residual=self.fraction*r,
                      integrated_exchange=exchange,newborn_kernel=integral,
                      wrong_endpoint_only_kernel=wrong,birth_profile_counter=asdict(c))
    def native(self,s):
        self.validate(s);body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return b'S3B00001'+hashlib.sha256(body).digest()+body
    def restore(self,data):
        if not(40<=len(data)<=4000000) or data[:8]!=b'S3B00001':raise ValueError('Newborn native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Newborn native checksum')
        doc=json.loads(data[40:])
        if set(doc)!={'identity','state'} or encoded(doc['identity'])!=encoded(self.identity()):raise ValueError('Newborn native physical identity')
        item=doc['state'];s=State(**dict(item,cohorts=tuple(Birth(**c) for c in item['cohorts'])))
        self.validate(s);return s
