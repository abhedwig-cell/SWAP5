"""Versioned flat common-endpoint history owner; selected static process only."""
from types import SimpleNamespace
from science03_flat_active_history import FlatOwner,FlatState
from science03_closed_fill_phase import FilledState
from science03_endpoint_release import EndpointRelease
from science03_endpoint_continuation import EndpointContinuation
from science03_coupled_path import WorkLimit


class EndpointOwner(FlatOwner):
    tag=b'S3H00004'

    def identity(self):
        v=super().identity();v['law']='SELECTED_FLAT_COMMON_ENDPOINT_MAX_WITH_ORIGINAL_NONLINEAR_SOURCE_V1'
        v['actual_water_temporal_rule']='Backward Euler: one endpoint rate timesdt on both water ledgers'
        return v

    def boundary_amount(self,b,tick):
        tick();c=self.parent_owner.water.coefficients;d=.405-b.theta1
        return (b.end-b.begin)*.001*(-.5+d/(c[41]+c[40]*d))

    def advance(self,old,end,cap=20000):
        used,tick=self.reference.budget(cap);model=None
        try:
            if type(old) is FilledState:
                view=SimpleNamespace(reference=self.reference,water=self.parent_owner.water,E=self.parent_owner.E,validate=self.parent_owner.validate)
                model=EndpointRelease(view,old,end,tick);candidate,info=model.solve(used)
                B=(end-old.time)*info['flux']['B'];J=(end-old.time)*info['flux']['J']
            elif type(old) is FlatState:
                model=EndpointContinuation(self,old,end,tick);candidate,info=model.solve(used)
                B=(end-old.time)*info['flux']['B'];J=(end-old.time)*sum(info['flux']['J'])/2
            else:raise ValueError('Known endpoint filled/active state required')
            state=self.state(old,candidate,B,J,tick);self.validate(state,tick)
        except WorkLimit as exc:
            exc.work=used[0];exc.rate_queries=getattr(model,'rate_queries',0);exc.age_queries=getattr(model,'age_queries',0)
            raise
        return state,dict(root=info,work=used[0],frames=len(state.epoch.births),original_activation_preserved=True,
            source_evaluation='Canonical raw positive source sum; original nonlinear past birth clock retained')
