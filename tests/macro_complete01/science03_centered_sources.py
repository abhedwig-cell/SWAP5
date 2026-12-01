"""Symmetric completed-source expansion with a uniform geometric tail bound.

Center the same finite source sum at half of the proposed elapsed interval.
For age>=2*maximum_elapsed the expansion ratio is <=1/5 rather than1/2.
Twenty moments retain a bounded remainder; all younger material stays explicit.
"""
from science03_recentered_sources import RecenteredSources
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit
from science03_prepared_history import HistoryPreparation
from science03_piecewise_water import PiecewiseWater


class CenteredSources(RecenteredSources):
    order=20

    def __init__(self,*args):
        self.tail=I(0)
        super().__init__(*args)
        self.error_upper=(2*self.tail).hi
        self.offset=I(0)
        for k in range(self.order,0,-1):self.offset=(self.offset+self.moments[k])*(-self.center)

    def add(self,coefficient,age,raw):
        if age.lo<=0:raise ValueError('Nonpositive centered material age')
        self.center=I(self.maximum_elapsed)/2
        self.points.append(raw);self.derivative_at_origin+=coefficient/(2*(age**D('.5')))
        if age.lo>=2*self.maximum_elapsed:
            self.deep+=1;shifted=age+self.center
            for k in range(1,self.order+2):self.moments[k]+=coefficient*self.binomial[k]*(shifted**(D('.5')-k))
            rho=self.center/shifted
            if rho.hi>=1:raise WorkLimit('Centered moment tail ratio')
            next_coefficient=self.binomial[self.order+1]
            absolute=I(max(abs(next_coefficient.lo),abs(next_coefficient.hi)))
            self.tail+=coefficient*absolute*(shifted**D('.5'))*(rho**(self.order+1))/(1-rho)
        else:self.young.append((coefficient,age))

    def enclosure(self,owner,history,t,tick):
        self.check(owner,history);t=t if isinstance(t,I) else I(t);key=(t.lo,t.hi)
        if t.lo<decimal(self.origin) or t.hi>decimal(self.maximum_time):
            raise WorkLimit('Centered source query outside future preparation')
        if key not in self.queries:
            delta=t-self.origin;delta=I(max(D(0),delta.lo),max(D(0),delta.hi));z=delta-self.center;value=I(0)
            for k in range(self.order,0,-1):
                tick();value=(value+self.moments[k])*z
            value-=self.offset
            for coefficient,age in self.young:
                tick();value+=coefficient*delta/((age+delta)**D('.5')+age**D('.5'))
            self.queries[key]=self.base+value+I(-self.error_upper,self.error_upper)
        return self.queries[key]

    def record(self):
        value=super().record();value['method']='CENTERED20_COMPLETED_SOURCES_AGE_AT_LEAST_2_MAX_ELAPSED'
        value['center_elapsed']=self.center.record()
        value['tail']='For either sign of z, bound the absolute tail by the first omitted term/(1-rho). Include tails at query z and origin z=-center; do not assume alternation for negative z.'
        return value


class CenteredPreparation(HistoryPreparation):
    completed_type=CenteredSources


class CenteredWater(PiecewiseWater):
    tag=b'S3W00005'

    def identity(self):
        value=super().identity();value['old_source_preparation']='Centered20 completed-source moments at half interval; age threshold2*maximum_elapsed; geometric two-tail remainder'
        return value

    def prepare_step(self,old,end,tick):
        self.source_cache=CenteredPreparation(self.reference,old,end,tick)
