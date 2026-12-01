"""Selected static-capacity saturation with live material sorption history.

No production solver admission: the inherited full-profile gates remain closed.
"""
from dataclasses import replace
from science03_unified_phase import PhaseModel
from science03_unified_contact import Model
from science03_active_reference_event import ActiveReferenceEvent
from science03_resaturation_cycle import CycleModel
from science03_coupled_path import Policy,WorkLimit


class ActivePhaseModel(PhaseModel):
    def identity(self):
        value=super().identity()
        value['phase_law']='INITIAL_AND_STATIC_ACTIVE_REFERENCE_SATURATION_V1'
        return value

    def advance(self,old,end,policy=Policy()):
        self.validate(old)
        if not (old.head<0 and old.time>0 and old.capacity==.05
                and .385<old.theta<.405 and old.reference>0):
            return super().advance(old,end,policy)
        if not old.time<end<=1.3 or type(policy.max_evaluations) is not int or policy.max_evaluations<1:
            raise ValueError('Selected active-history time/work domain')
        work=0
        def tick():
            nonlocal work
            work+=1
            if work>policy.max_evaluations:raise WorkLimit('Active-history proposal work limit')
        event=ActiveReferenceEvent(self,old,1.3,tick)
        certificate=event.certify()
        if certificate['status']!='EXACTLY_ONE_ROOT':
            raise WorkLimit('Active-history event root count unresolved')
        lo,hi=map(float,certificate['roots'][0]['duration'])
        for _ in range(64):
            duration=(lo+hi)/2;hit=old.time+duration
            r,left,info=self.candidate(old,hit,0.,tick)
            if abs(r)<=2e-15:break
            if r>0:lo=duration
            else:hi=duration
        else:raise WorkLimit('Active-history event numerical iteration cap')
        segments=[];events=[]
        if end<hit:
            remaining=policy.max_evaluations-work
            if remaining<1:raise WorkLimit('Active-history unsaturated budget exhausted')
            state,info=Model.advance(self,old,end,replace(policy,max_evaluations=remaining))
            work+=info['work_evaluations']
            info.update(begin=old.time,end=end,phase='UNSATURATED_ACTIVE_REFERENCE')
            segments.append(info)
        else:
            B=info['integrated_boundary'];J=info['integrated_exchange']
            rm=left.matrix-old.matrix-B-J
            rw=left.macro-old.macro-duration*self.rate(old.time,hit)+J
            if abs(r)>2e-15 or max(abs(rm),abs(rw))>2e-14:
                raise WorkLimit('Active-history event separate inventories unresolved')
            if left.level<=old.level:raise WorkLimit('Active-history growing support premise lost')
            state=replace(left,head=self.pressure(left.level));self.validate(state)
            info.update(begin=old.time,end=hit,phase='ACTIVE_REFERENCE_SATURATION_LEFT',
                        matrix_residual=rm,macro_residual=rw)
            segments.append(info)
            events.append(dict(time=hit,certificate=certificate,left_head=0.,right_head=state.head,
                stock_jump=0.,reference_jump=0.,material_history_jump=False,
                reference_at_closure=left.reference))
            if end>hit:
                state,info=self.saturated(state,end,tick);segments.append(info)
        state=replace(state,revision=old.revision+1);self.validate(state)
        J=sum(x['integrated_exchange'] for x in segments)
        B=sum(x['integrated_boundary'] for x in segments)
        rm=state.matrix-old.matrix-B-J
        rw=state.macro-old.macro-(self.supply(end)-self.supply(old.time))+J
        if max(abs(rm),abs(rw))>2e-14:raise ValueError('Active-history segmented inventories')
        return state,dict(work_evaluations=work,segments=segments,events=events,
            next_saturation_certificate=certificate,integrated_exchange=J,integrated_boundary=B,
            matrix_residual=rm,macro_residual=rw,
            root_scope='Selected complete static-capacity event-duration domain certified; ordinary unsaturated roots provisional; no full-profile admission')


class ActiveCycleModel(CycleModel):
    native_tag=b'S3P00004'

    def __init__(self,soil,calibration,seepage='youngs'):
        super().__init__(soil,calibration,seepage)
        self.seed=ActivePhaseModel(soil,calibration,seepage)

    def identity(self):
        value=super().identity()
        value['law']='EXPLICIT_EPOCH_STATIC_ACTIVE_REFERENCE_SATURATION_V1'
        return value
