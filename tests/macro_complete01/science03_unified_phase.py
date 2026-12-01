"""One-way phase composition of the existing intrinsic material-wall owner.

Initial dry saturation is certified on its declared path. Noninitial saturation
and desaturation remain explicit refusals, not unqualified alternative roots.
"""
from dataclasses import asdict,replace
import hashlib
import json
import math
from science03_unified_contact import Model,State,Birth,Path,EventRequired
from science03_saturation_ray import SaturationRay
from science03_native_interval import I,V
from science03_contact_memory import encoded
from science03_coupled_path import Policy,WorkLimit


class PhaseModel(Model):
    def __init__(self,soil,calibration,seepage='youngs'):
        super().__init__(soil,calibration,True,True,.001,((2.,.05),),'end_rate','intrinsic')
        if seepage not in ('youngs','ernst'):raise ValueError('Phase seepage option')
        self.seepage=seepage;self.Ksat=soil.evaluate(0.)[1]
        self.E=8*1.5*self.Ksat/100
        self.H=16*1.5*self.Ksat/100

    def identity(self):
        value=super().identity();value['phase_law']='ONE_WAY_INITIAL_DRY_AND_SATURATED_DAE_V1'
        value['seepage']=self.seepage;return value

    def dry_conductance(self,z):
        d=1-z
        if self.seepage=='youngs':return self.H*d
        return self.Ksat*d/(100/8+d*d+10*math.log(10)/math.pi*d)

    def pressure(self,z):
        return (self.vertical*.5+self.E*z*z/2)/(self.vertical+self.E*z+self.dry_conductance(z))

    def validate(self,s):
        if s.head<0:return super().validate(s)
        if not all(math.isfinite(x) for x in (s.time,s.head,s.theta,s.matrix,s.macro,s.boundary,s.reference,s.capacity,s.level)):
            raise ValueError('Nonfinite saturated state')
        if not(s.time>0 and s.head>=0 and s.theta==.405 and s.matrix==.95*.405 and s.capacity==.05
               and 0<s.macro<=.05 and 0<s.level<=1 and s.reference>=0):raise ValueError('Saturated inventory domain')
        if type(s.revision) is not int or s.revision<0 or len(s.cohorts)>4096:raise ValueError('Saturated history bounds')
        if max(abs(s.level-s.macro/.05),abs(s.head-self.pressure(s.level)))>2e-14:
            raise ValueError('Saturated pressure/storage constraint')
        if abs(s.matrix+s.macro-self.initial_matrix-self.supply(s.time)-s.boundary)>2e-14:
            raise ValueError('Saturated independent external inventory')
        height=0.
        for b in s.cohorts:
            if not all(math.isfinite(x) for x in asdict(b).values()):raise ValueError('Saturated nonfinite birth')
            if not(b.begin<b.end<=s.time and b.left<b.right and 0<=b.first<b.last<=1
                   and self.theta0<=b.theta0<=b.theta1<=.405
                   and 0<=b.reference0<=b.reference1<=s.reference+2e-14):raise ValueError('Saturated material history')
            if abs(b.left-height)>2e-14 or b.speed((b.first+b.last)/2)<=0:raise ValueError('Saturated wet coverage')
            if b.left<b.extent(b.first)-2e-14 or b.right>b.extent(b.last)+2e-14:raise ValueError('Saturated birth support')
            height=b.right
        if abs(height-s.level)>2e-14:raise ValueError('Saturated active material extent')

    def native(self,s):
        self.validate(s);body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return b'S3P00001'+hashlib.sha256(body).digest()+body

    def restore(self,data):
        if not(40<=len(data)<=8000000) or data[:8]!=b'S3P00001':raise ValueError('Phase native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Phase native checksum')
        d=json.loads(data[40:])
        if set(d)!={'identity','state'} or encoded(d['identity'])!=encoded(self.identity()):raise ValueError('Phase native identity')
        item=d['state'];s=State(**dict(item,cohorts=tuple(Birth(**x) for x in item['cohorts'])))
        self.validate(s);return s

    def saturated_certificate(self,old,dt,tick):
        pending=[(old.level,1.)];accepted=[];queries=0
        def pressure(z):
            dry=V(I(max(0,(1-z).v.lo),max(0,(1-z).v.hi)),-1)
            H=self.H*dry if self.seepage=='youngs' else self.Ksat*dry/(100/8+dry*dry+(10*math.log(10)/math.pi)*dry)
            return (self.vertical*.5+self.E*z*z/2)/(self.vertical+self.E*z+H)
        while pending:
            tick();queries+=1
            if queries>256:raise WorkLimit('Saturated phase interval box limit')
            a,b=pending.pop();z=V(I(a,b),1)
            # d=1-z is a known physical nonnegative dry height. Intersect
            # outward roundoff with that domain, preserving derivative -1.
            head=pressure(z)
            derivative=I(.05)+I(dt)*I(self.vertical)*head.d
            if derivative.lo>0:
                accepted.append(dict(level=[a,b],derivative=derivative.record()));continue
            if a==b or (a+b)/2 in (a,b):raise WorkLimit('Saturated phase derivative unresolved')
            mid=(a+b)/2;pending.extend(((a,mid),(mid,b)))
        endpoints=[]
        R=self.rate(old.time,old.time+dt)
        for endpoint in (old.level,1.):
            tick();z=V(I(endpoint),1);head=pressure(z)
            residual=I(.05)*z.v-old.macro-I(dt)*(I(R)+I(self.vertical)*(I(.5)-head.v))
            endpoints.append(dict(level=endpoint,residual=residual.record()))
        return dict(status='STRICTLY_INCREASING_SATURATED_STOCK_RESIDUAL_REAL_EQUATION',
                    boxes=accepted,queries=queries,box_cap=256,
                    endpoint_signs=endpoints,
                    scope='Frozen native saturated conductance and declared unit-cell seepage law; no full-profile equivalence or IEEE/libm proof')

    def saturated(self,old,end,tick):
        dt=end-old.time;R=self.rate(old.time,end)
        certificate=self.saturated_certificate(old,dt,tick)
        def residual(z):
            tick();return .05*z-old.macro-dt*(R+self.vertical*(.5-self.pressure(z)))
        lo=old.level;hi=1.;fl=residual(lo);fh=residual(hi)
        if fl>2e-15 or fh<0:raise EventRequired('Saturated storage endpoint requires overflow/event controller')
        if not (float(certificate['endpoint_signs'][0]['residual'][1])<0
                and float(certificate['endpoint_signs'][1]['residual'][0])>0):
            raise WorkLimit('Saturated real-equation endpoint signs unresolved')
        if abs(fl)<=2e-15:z=lo
        elif abs(fh)<=2e-15:z=hi
        else:
            for _ in range(64):
                z=(lo+hi)/2;r=residual(z)
                if abs(r)<=2e-15:break
                if r>0:hi=z
                else:lo=z
            else:raise WorkLimit('Saturated stock scalar iteration bound')
        h=self.pressure(z);w=.05*z;v=self.vertical*(.5-h)
        wet=self.E*(z*z/2-h*z);dry=-self.dry_conductance(z)*h;J=dt*(wet+dry)
        path=Path(old,end,.405,w,True)
        state=State(end,h,.405,.95*.405,w,old.boundary+dt*v,old.reference,.05,z,
                    path.committed(old.cohorts,old.reference),old.revision+1)
        rm=state.matrix-old.matrix-dt*v-J
        rw=state.macro-old.macro-dt*R+J
        if max(abs(rm),abs(rw))>2e-14:raise ValueError('Saturated independent separate inventories')
        self.validate(state)
        return state,dict(begin=old.time,end=end,phase='SATURATED',integrated_exchange=J,
            integrated_boundary=dt*v,matrix_residual=rm,macro_residual=rw,
            theoretical_increment=0.,wet_exchange_rate=wet,dry_exchange_rate=dry,certificate=certificate)

    def advance(self,old,end,policy=Policy()):
        self.validate(old)
        if not math.isfinite(end) or end<=old.time or type(policy.max_evaluations) is not int or policy.max_evaluations<1:
            raise ValueError('Phase time/work bounds')
        self.rate(old.time,end);work=0;segments=[];events=[]
        def tick():
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Unified phase proposal work limit')
        if old.head>=0:
            state,info=self.saturated(old,end,tick);segments.append(info)
        elif old.time==0. and old.macro==0. and not old.cohorts and old.reference==0.:
            ray=SaturationRay(self,tick);proof=ray.certify(tick=tick)
            a,b=map(float,proof['time_bracket']);hit=(a+b)/2
            if end<hit:
                remaining=policy.max_evaluations-work
                if remaining<1:raise WorkLimit('No remaining unsaturated proposal budget')
                state,info=super().advance(old,end,replace(policy,max_evaluations=remaining))
                work+=info['work_evaluations'];info.update(begin=old.time,end=end,phase='UNSATURATED')
                segments.append(info)
            else:
                r,left,info=self.candidate(old,hit,0.,tick)
                rm=left.matrix-old.matrix-info['integrated_boundary']-info['integrated_exchange']
                rw=left.macro-old.macro-hit*self.rate(0.,hit)+info['integrated_exchange']
                if abs(r)>2e-15 or max(abs(rm),abs(rw))>2e-14:raise WorkLimit('Saturation left-state inventory unresolved')
                state=replace(left,head=self.pressure(left.level));self.validate(state)
                info.update(begin=0.,end=hit,phase='UNSATURATED_LEFT_EVENT',matrix_residual=rm,macro_residual=rw)
                segments.append(info)
                events.append(dict(time=hit,certificate=proof,left_head=0.,right_head=state.head,
                                   stock_jump=0.,reference_jump=0.,material_history_jump=False))
                if end>hit:
                    state,info=self.saturated(state,end,tick);segments.append(info)
        else:
            # The existing unsaturated solver remains usable on its admitted
            # domain. Crossing saturation from this prefix has no certificate
            # yet and its ordinary EventRequired refusal propagates unchanged.
            state,info=super().advance(old,end,policy);work=info['work_evaluations']
            info.update(begin=old.time,end=end,phase='UNSATURATED');segments.append(info)
        state=replace(state,revision=old.revision+1);self.validate(state)
        J=sum(x['integrated_exchange'] for x in segments);B=sum(x['integrated_boundary'] for x in segments)
        rm=state.matrix-old.matrix-B-J
        rw=state.macro-old.macro-(self.supply(end)-self.supply(old.time))+J
        if max(abs(rm),abs(rw))>2e-14:raise ValueError('Unified segmented separate water inventories')
        return state,dict(work_evaluations=work,segments=segments,events=events,
            integrated_exchange=J,integrated_boundary=B,matrix_residual=rm,macro_residual=rw,
            root_scope='Initial dry first-saturation ray and saturated stock residual certified; other unsaturated roots remain provisional numerical roots',
            unsupported='Noninitial saturation, desaturation, overflow and full-profile topology remain explicit non-admitted scope')
