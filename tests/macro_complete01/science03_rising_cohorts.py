"""Variable-theta rising continuum wall, bounded unique scalar process solve."""
from dataclasses import dataclass,asdict
import hashlib
import json
import math
import sys
import time
from pathlib import Path

from science03_contact_memory import Parameters, encoded, _sorption_integral
from science03_rising_abel import Physics, State as AbelState, advance as abel_advance
from run_science03_coupled_path import RAW, OUT


@dataclass(frozen=True)
class Cohort:
    begin:float
    end:float
    speed:float
    initial_sorptivity:float


@dataclass(frozen=True)
class State:
    time:float=0.
    level:float=0.
    cohorts:tuple[Cohort,...]=()


class Model:
    def __init__(self,p=Parameters(smax=.03),area=.2,inflow=.05,initial_matrix=.2,
                 darcy=0.,retention_slope=.1,receding=False,schedule=()):
        self.p,self.area,self.inflow,self.initial_matrix=p,area,inflow,initial_matrix
        if not (math.isfinite(darcy) and darcy>=0 and math.isfinite(retention_slope) and retention_slope>0):
            raise ValueError('Cohort Darcy parameters')
        self.darcy,self.retention_slope=darcy,retention_slope
        self.receding,self.schedule=receding,tuple(tuple(x) for x in schedule)
        last=0.
        for end,rate in self.schedule:
            if not(math.isfinite(end) and end>last and math.isfinite(rate) and rate>=0):
                raise ValueError('Cohort forcing schedule')
            last=end
        if not (p.theta_r*p.depth<initial_matrix<p.theta_s*p.depth and area>0 and inflow>0 and 0<=p.alpha<=1):
            raise ValueError('Cohort physical bounds')

    def identity(self):return dict(parameters=asdict(self.p),area=self.area,inflow=self.inflow,initial_matrix=self.initial_matrix,
                                   darcy=self.darcy,retention_slope=self.retention_slope,
                                   receding=self.receding,schedule=[list(x) for x in self.schedule])

    def supply(self,t):
        if not self.schedule:return self.inflow*t
        total=begin=0.
        for end,rate in self.schedule:
            total+=rate*max(0.,min(t,end)-begin)
            begin=end
        return total

    def interval_rate(self,begin,end):
        if not self.schedule:return self.inflow
        last=0.
        for boundary,rate in self.schedule:
            if last<=begin<boundary:
                if end>boundary:raise ValueError('Split at actual forcing boundary')
                return rate
            last=boundary
        return 0.

    def age_integral(self,c,end,theta,level,cohort_end_level,left_limit=False,
                     head_override=None,darcy_override=None):
        p=self.p;u0=math.sqrt(end-c.end);u1=math.sqrt(end-c.begin)
        def phi(a,b):return _sorption_integral(a,b,p,c.initial_sorptivity,theta,left_limit=left_limit)
        coefficient=self.darcy if darcy_override is None else darcy_override
        if coefficient==0:return phi(u0,u1)
        head=(theta-p.theta_s)/self.retention_slope if head_override is None else head_override
        basehead=level-cohort_end_level-head
        if basehead < -8*math.ulp(max(abs(level),abs(cohort_end_level),abs(head),1.)):
            raise ValueError('Unsupported Darcy contact head')
        basehead=max(0.,basehead)
        age0=end-c.end
        offset=basehead-c.speed*age0
        def darcy(a,b):
            aa=max(0.,a*a-age0);bb=max(0.,b*b-age0)
            return coefficient*(basehead*(bb-aa)+c.speed*(bb*bb-aa*aa)/2)
        def difference(u):
            if u==0:
                if p.smax==0:limit=0.
                elif theta<p.theta_s or p.alpha==0:limit=math.inf
                elif c.initial_sorptivity>0 and p.alpha<1:limit=math.inf
                elif p.alpha==1:limit=p.depth*p.wall_to_matrix*p.smax*p.wall_to_matrix*c.initial_sorptivity/(2*(p.theta_s-p.theta_r))
                else:limit=0.
                return limit-coefficient*basehead
            reference=p.theta_s+p.wall_to_matrix*c.initial_sorptivity*u
            sorption=p.depth*p.wall_to_matrix*p.smax*((reference-theta)/(p.theta_s-p.theta_r))**p.alpha/(2*u)
            return sorption-coefficient*(basehead+c.speed*max(0.,u*u-age0))
        if difference(u1)>=0:return phi(u0,u1)
        if difference(u0)<=0:return darcy(u0,u1)
        lo,hi=u0,u1
        for _ in range(64):
            mid=(lo+hi)/2
            if difference(mid)>0:lo=mid
            else:hi=mid
        crossing=(lo+hi)/2
        return phi(u0,crossing)+darcy(crossing,u1)

    def theta(self,state):return (self.initial_matrix+self.supply(state.time)-self.area*state.level)/self.p.depth

    def validate(self,state):
        if not all(math.isfinite(x) and x>=0 for x in (state.time,state.level)):
            raise ValueError('Cohort state bounds')
        last=level=0.
        for c in state.cohorts:
            if not all(math.isfinite(x) for x in asdict(c).values()):raise ValueError('Cohort nonfinite')
            ordered=c.begin>=last if self.receding else c.begin==last
            if not ordered or c.end<=c.begin or c.speed<0 or not 0<=c.initial_sorptivity<=self.p.smax:
                raise ValueError('Cohort history')
            level+=c.speed*(c.end-c.begin);last=c.end
        time_valid=last<=state.time if self.receding else last==state.time
        if not time_valid or abs(level-state.level)>2e-14:raise ValueError('Cohort stock/history')
        if not self.initial_matrix/self.p.depth<=self.theta(state)<self.p.theta_s:
            raise ValueError('Cohort matrix bounds')
        if self.supply(state.time)-self.area*state.level < -2e-14:raise ValueError('Cohort water ledger')

    def advance(self,old,end,budget=20000):
        self.validate(old)
        dt=end-old.time;p=self.p
        if not math.isfinite(dt) or dt<=0:raise ValueError('Cohort time order')
        # This experiment deliberately refuses saturation rather than hiding a gate jump.
        inflow=self.interval_rate(old.time,end)
        maximum_theta=(self.initial_matrix+self.supply(end))/p.depth if self.receding else self.theta(old)+inflow*dt/p.depth
        if maximum_theta>=p.theta_s:
            raise ValueError('Cohort saturation event needs separate contract')
        calls=0
        def history(level,s0):
            if not self.receding or level>old.level:
                speed=(level-old.level)/dt
                return old.cohorts+(Cohort(old.time,end,speed,s0),)
            remaining=level;kept=[]
            for c in old.cohorts:
                width=c.speed*(c.end-c.begin)
                if remaining<=0:break
                if width<=remaining:
                    kept.append(c);remaining-=width
                else:
                    kept.append(Cohort(c.begin,c.begin+remaining/c.speed,c.speed,c.initial_sorptivity))
                    break
            return tuple(kept)
        def residual(level):
            nonlocal calls
            theta=(self.initial_matrix+self.supply(end)-self.area*level)/p.depth
            s0=p.smax*((p.theta_s-theta)/(p.theta_s-p.theta_r))**p.alpha
            speed=(level-old.level)/dt
            amount=0.
            cohort_level=0.
            for c in history(level,s0):
                calls+=1
                if calls>budget:raise RuntimeError('Declared cohort age-integral work limit')
                cohort_level+=c.speed*(c.end-c.begin)
                amount+=c.speed*self.age_integral(c,end,theta,level,cohort_level)
            return self.area*speed+amount-inflow,s0,speed,theta
        lo=0. if self.receding else old.level;hi=old.level+inflow*dt/self.area
        if hi==0.:
            candidate=State(end,0.,())
            self.validate(candidate)
            return candidate,dict(balance_residual=0.,iterations=0,age_integrals=0,theta=self.theta(candidate),macro=0.,matrix_gain=self.supply(end))
        rlo=residual(lo)[0];rhi=residual(hi)[0]
        if rlo>2e-14:raise ValueError('Outside monotone rising regime')
        if rhi<-2e-14:raise RuntimeError('Invalid rising bracket')
        for iterations in range(1,65):
            level=lo-rlo*(hi-lo)/(rhi-rlo) if rhi!=rlo else (lo+hi)/2
            if not lo<level<hi:level=(lo+hi)/2
            r,s0,speed,theta=residual(level)
            if abs(r)<2e-14:break
            if r>0:hi,rhi=level,r
            else:lo,rlo=level,r
        else:raise RuntimeError('Declared cohort bisection limit')
        candidate=State(end,level,history(level,s0))
        self.validate(candidate)
        return candidate,dict(balance_residual=r,iterations=iterations,age_integrals=calls,theta=theta,
                              macro=self.area*level,matrix_gain=self.supply(end)-self.area*level)

    def native(self,state):
        self.validate(state);body=encoded(dict(identity=self.identity(),state=asdict(state)))
        return b'S3V00001'+hashlib.sha256(body).digest()+body

    def restore(self,payload):
        if len(payload)<40 or len(payload)>4000000 or payload[:8]!=b'S3V00001':raise ValueError('Cohort native format')
        if hashlib.sha256(payload[40:]).digest()!=payload[8:40]:raise ValueError('Cohort native checksum')
        d=json.loads(payload[40:])
        if d['identity']!=self.identity():raise ValueError('Cohort native physics')
        s=d['state'];state=State(s['time'],s['level'],tuple(Cohort(**v) for v in s['cohorts']))
        self.validate(state);return state


def run(selected_alpha):
    start=time.monotonic();controls=[]
    model=Model(Parameters(alpha=0.,smax=.03))
    a=AbelState();s=State()
    physics=Physics(sorption=.012)
    for j in range(64):
        end=(j+1)/64;s,info=model.advance(s,end);a,_=abel_advance(a,end,physics)
        assert abs(s.level-a.level)<2e-13
    controls.append(dict(alpha=0.,Abel_discrete_level_difference=s.level-a.level))
    rows=[]
    for alpha in (selected_alpha,):
        model=Model(Parameters(alpha=alpha,smax=.03));refinements=[]
        for n in (16,32,64,128,256,512):
            state=State();max_residual=0.
            for j in range(n):state,info=model.advance(state,(j+1)/n);max_residual=max(max_residual,abs(info['balance_residual']))
            (RAW/f'cohort-alpha{alpha}-n{n}.bin').write_bytes(model.native(state))
            refinements.append(dict(steps=n,level=state.level,theta=model.theta(state),max_balance_residual=max_residual))
        gaps=[abs(a['level']-b['level']) for a,b in zip(refinements,refinements[1:])]
        assert all(a>b for a,b in zip(gaps,gaps[1:])) and gaps[-1]<2e-5,(alpha,gaps)
        rows.append(dict(alpha=alpha,refinement=refinements,last_level_gap=gaps[-1]))
    model=Model();warm=State()
    for j in range(16):warm,_=model.advance(warm,(j+1)/32)
    before=model.native(warm);(RAW/'cohort-checkpoint.bin').write_bytes(before)
    try:model.advance(warm,.6,budget=1)
    except RuntimeError as error:refusal=str(error)
    else:raise AssertionError('Expected work refusal')
    assert model.native(warm)==before
    retry,_=model.advance(warm,.51);direct,_=model.advance(model.restore(before),.51)
    assert model.native(retry)==model.native(direct)
    cold=model.restore(before)
    for j in range(16,32):warm,_=model.advance(warm,(j+1)/32);cold,_=model.advance(cold,(j+1)/32)
    assert model.native(warm)==model.native(cold)
    for label,state in [('before',model.restore(before)),('refused',model.restore(before)),('retry',retry),('direct',direct),('warm',warm),('cold',cold)]:
        (RAW/('cohort-'+label+'.bin')).write_bytes(model.native(state))
    report=dict(scope='Variable-alpha/common-theta continuum recruitment with pure sorption and active inflow. Rising unsaturated regime only; independent Abel discrete limit plus temporal refinement, not full original model.',
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                controls=controls,variable_alpha_refinement=rows,real_work_refusal=refusal,refusal_state_unchanged=True,
                direct_smaller_retry_exact=True,own_full_history_native_exact=True,
                same_state_balance_tolerance=2e-14,seconds=time.monotonic()-start)
    assert report['seconds']<20
    (OUT/('SCIENCE03_RISING_COHORT_ALPHA'+str(selected_alpha)+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='variable_alpha_refinement'}))


if __name__=='__main__':run(float(sys.argv[1]))
