"""Same epoch state through the proved next saturation and positive-boundary tail."""
from dataclasses import fields,replace
import math
from science03_absorption_epoch import EpochModel,EpochState,core
from science03_unified_contact import State,Path,EventRequired
from science03_unified_phase import PhaseModel
from science03_coupled_path import Policy,WorkLimit
from audit_science03_resaturation_prefix import prove


class SaturatedTail(PhaseModel):
    """Existing pressure law with zero macro supply and its actual global ledger."""
    def rate(self,a,b):return 0.
    def supply(self,t):return .05*1.3


class CycleModel(EpochModel):
    return_time=1.32
    native_tag=b'S3P00003'

    def __init__(self,soil,calibration,seepage='youngs'):
        super().__init__(soil,calibration,seepage)
        self.tail=SaturatedTail(soil,calibration,seepage)

    def identity(self):
        value=super().identity();value['law']='EXPLICIT_ABSORPTION_EPOCH_AND_RESATURATION_V1'
        value['return_time']=self.return_time;value['return_boundary_head']=.5
        return value

    def boundary(self,t):return -100. if t<=self.return_time else .5

    def validate(self,s):
        if s.time<=self.return_time or s.head<0:return super().validate(s)
        if type(s) is not EpochState or s.activation_time is not None or s.reference!=0.:
            raise ValueError('Resaturated absorption must be inactive')
        if not(self.return_time<s.time<=self.stop and math.isfinite(s.closed_reference) and s.closed_reference>0):
            raise ValueError('Resaturated time/counter domain')
        if abs(s.closed_reference-max((b.reference1 for b in s.cohorts),default=0.))>2e-14:
            raise ValueError('Resaturated closed-reference witness')
        self.tail.validate(core(s,s.closed_reference))

    def tail_step(self,old,end,tick):
        # Explicit coordinate view only: no old payload is restored by the
        # private component. It consumes exactly the same physical stocks.
        value,info=self.tail.saturated(core(old,old.closed_reference),end,tick)
        births=tuple(replace(b,reference0=0.,reference1=0.) if b.theta0==b.theta1==.405 else b for b in value.cohorts)
        values={f.name:getattr(value,f.name) for f in fields(State)}
        values.update(cohorts=births,reference=0.)
        state=EpochState(**values,activation_time=None,closed_reference=old.closed_reference)
        self.validate(state);return state,info

    def advance(self,old,end,policy=Policy()):
        self.validate(old)
        if not math.isfinite(end) or not old.time<end<=self.stop or type(policy.max_evaluations) is not int or policy.max_evaluations<1:
            raise ValueError('Cycle time/work bound')
        if old.time<self.return_time<end:raise EventRequired('Split at explicit return-boundary event')
        if end<=self.return_time:return super().advance(old,end,policy)
        work=0;segments=[];events=[];prospective=None
        def tick():
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Resaturation cycle proposal work limit')
        if old.head>=0:
            state,info=self.tail_step(old,end,tick);segments.append(info)
        else:
            certificate=prove(self,old,budget=256,tick=tick);prospective=certificate
            a,b=map(float,certificate['duration_bracket']);hit=old.time+(a+b)/2
            if end<hit:
                remaining=policy.max_evaluations-work
                if remaining<1:raise WorkLimit('No remaining rewet proposal budget')
                state,info=super().advance(old,end,replace(policy,max_evaluations=remaining))
                work+=info['work_evaluations'];info.update(begin=old.time,end=end,phase='UNSATURATED_REWET')
                segments.append(info)
            else:
                dt=hit-old.time;deficit=.95*.405-old.matrix
                w=old.macro-deficit+dt*.001*.5;z=w/.05
                J=dt*self.seed.E*z*z/2;B=dt*.001*.5
                path=Path(old,hit,.405,w,True)
                if path.births(0.):raise EventRequired('Resaturation event has unqualified new contact')
                state=EpochState(hit,self.tail.pressure(z),.405,.95*.405,w,old.boundary+B,0.,.05,z,
                    path.committed(old.cohorts,0.),old.revision+1,None,old.closed_reference)
                rm=state.matrix-old.matrix-B-J;rw=state.macro-old.macro+J
                if abs(rm)>2e-15 or max(abs(rm),abs(rw))>2e-14:raise WorkLimit('Resaturation left-event stock unresolved')
                self.validate(state)
                segments.append(dict(begin=old.time,end=hit,phase='RESATURATION_LEFT_EVENT',integrated_exchange=J,
                    integrated_boundary=B,matrix_residual=rm,macro_residual=rw,theoretical_increment=0.))
                events.append(dict(time=hit,certificate=certificate,left_head=0.,right_head=state.head,
                    stock_jump=0.,theoretical_total_jump=0.,active_reference_closed=0.,material_births_preserved=True))
                if end>hit:
                    state,info=self.tail_step(state,end,tick);segments.append(info)
        state=replace(state,revision=old.revision+1);self.validate(state)
        J=sum(x['integrated_exchange'] for x in segments);B=sum(x['integrated_boundary'] for x in segments)
        rm=state.matrix-old.matrix-B-J;rw=state.macro-old.macro+J
        if max(abs(rm),abs(rw))>2e-14:raise ValueError('Cycle separate water inventories')
        return state,dict(work_evaluations=work,segments=segments,events=events,integrated_exchange=J,
            integrated_boundary=B,matrix_residual=rm,macro_residual=rw,
            next_saturation_certificate=prospective,
            root_scope='Certified zero-active-theory receding resaturation ray and saturated stock bracket; source/frozen real equations, not full-profile admission')
