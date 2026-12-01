"""Variable-theta rising continuum wall, bounded unique scalar process solve."""
from dataclasses import dataclass,asdict
import hashlib
import json
import math
import sys
import time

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
    def __init__(self,p=Parameters(smax=.03),area=.2,inflow=.05,initial_matrix=.2):
        self.p,self.area,self.inflow,self.initial_matrix=p,area,inflow,initial_matrix
        if not (p.theta_r*p.depth<initial_matrix<p.theta_s*p.depth and area>0 and inflow>0 and 0<=p.alpha<=1):
            raise ValueError('Cohort physical bounds')

    def identity(self):return dict(parameters=asdict(self.p),area=self.area,inflow=self.inflow,initial_matrix=self.initial_matrix)

    def theta(self,state):return (self.initial_matrix+self.inflow*state.time-self.area*state.level)/self.p.depth

    def validate(self,state):
        if not all(math.isfinite(x) and x>=0 for x in (state.time,state.level)):
            raise ValueError('Cohort state bounds')
        last=level=0.
        for c in state.cohorts:
            if not all(math.isfinite(x) for x in asdict(c).values()):raise ValueError('Cohort nonfinite')
            if c.begin!=last or c.end<=c.begin or c.speed<0 or not 0<=c.initial_sorptivity<=self.p.smax:
                raise ValueError('Cohort history')
            level+=c.speed*(c.end-c.begin);last=c.end
        if last!=state.time or abs(level-state.level)>2e-14:raise ValueError('Cohort stock/history')
        if not self.initial_matrix/self.p.depth<=self.theta(state)<self.p.theta_s:
            raise ValueError('Cohort matrix bounds')
        if self.inflow*state.time-self.area*state.level < -2e-14:raise ValueError('Cohort water ledger')

    def advance(self,old,end,budget=20000):
        self.validate(old)
        dt=end-old.time;p=self.p
        if not math.isfinite(dt) or dt<=0:raise ValueError('Cohort time order')
        # This experiment deliberately refuses saturation rather than hiding a gate jump.
        if self.theta(old)+self.inflow*dt/p.depth>=p.theta_s:
            raise ValueError('Cohort saturation event needs separate contract')
        calls=0
        def residual(level):
            nonlocal calls
            theta=(self.initial_matrix+self.inflow*end-self.area*level)/p.depth
            s0=p.smax*((p.theta_s-theta)/(p.theta_s-p.theta_r))**p.alpha
            speed=(level-old.level)/dt
            amount=0.
            for c in (*old.cohorts,Cohort(old.time,end,speed,s0)):
                calls+=1
                if calls>budget:raise RuntimeError('Declared cohort age-integral work limit')
                amount+=c.speed*_sorption_integral(math.sqrt(end-c.end),math.sqrt(end-c.begin),p,c.initial_sorptivity,theta)
            return self.area*speed+amount-self.inflow,s0,speed,theta
        lo=old.level;hi=lo+self.inflow*dt/self.area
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
        candidate=State(end,level,old.cohorts+(Cohort(old.time,end,speed,s0),))
        self.validate(candidate)
        return candidate,dict(balance_residual=r,iterations=iterations,age_integrals=calls,theta=theta,
                              macro=self.area*level,matrix_gain=self.inflow*end-self.area*level)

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
                controls=controls,variable_alpha_refinement=rows,real_work_refusal=refusal,refusal_state_unchanged=True,
                direct_smaller_retry_exact=True,own_full_history_native_exact=True,
                same_state_balance_tolerance=2e-14,seconds=time.monotonic()-start)
    assert report['seconds']<20
    (OUT/('SCIENCE03_RISING_COHORT_ALPHA'+str(selected_alpha)+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='variable_alpha_refinement'}))


if __name__=='__main__':run(float(sys.argv[1]))
