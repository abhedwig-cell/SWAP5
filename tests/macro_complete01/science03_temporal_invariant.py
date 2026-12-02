"""Necessary continuous max-law admissibility for selected active time paths.

No flux, source, root or water criterion changes. A versioned codec binds the
additional numerical temporal contract; old native formats stay distinct.
"""
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit
from science03_active_release_native import ActiveReleaseOwner
from science03_continued_active_native import ContinuedOwner


class TemporalInadmissible(WorkLimit):pass


def temporal_proof(closed_owner,parent,end,tick,source_nodes=None):
    o=closed_owner.reference;c=closed_owner.water.coefficients
    tau=I(end-parent.time)
    if tau.lo<=0:raise ValueError('Positive absorption activation age required')
    F=I(.95);C=I(.05);g=I(.001);bh=I(-.5);R=I(.05);Q=-g*bh
    alpha=decimal(o.seed.alpha);a=I(c[40]);ab=I(c[41]);normal=I(o.seed.range)
    E0=I(closed_owner.E);factor=I(o.seed.calibration['factor']);gamma=I(o.gamma);smax=I(o.seed.smax)
    H=I('.1');d_box=ab*H/(1-a*H);z0=I(parent.macro/.05);zmax=z0+R*tau/C
    if not D('.5')<alpha<1 or (1-a*H).lo<=0 or c[8]>=-.1 or zmax.hi>=1:
        raise WorkLimit('Selected continuous temporal invariant domain unavailable')
    tick();theta,K,capacity=closed_owner.water.soil.evaluate(-.1)
    if abs(theta-float((I(.405)-d_box).lo))>2e-14 or K!=c[2] or capacity<=0:
        raise WorkLimit('Native temporal invariant constitutive premises differ')
    measure=I(0)
    for node,w in (o.nodes if source_nodes is None else source_nodes):tick();measure+=I(w)*I((node+1)/2)
    measure=I(max(D(1),measure.hi));speed=R/C
    tick();source=gamma/F*speed*smax*(Q/F/normal)**alpha*measure
    gap_slope=Q/F+source*tau**(alpha+D('.5'));A=gamma*smax/normal**alpha
    inherited_phi=A*zmax*gap_slope**alpha*tau**(alpha-D('.5'))/2
    new_phi=A*speed*gap_slope**alpha*tau**(alpha+D('.5'))
    Emin=E0*(1-(1-factor)*(d_box/normal)**alpha)
    tick();Jmax=E0*(zmax*zmax/2+H*zmax)+inherited_phi+new_phi
    macro_growth=(R-Jmax)/C
    lower_inward=g*(bh+H)+Emin*(z0*z0/2+H*z0)
    upper_inward=Q-(E0*zmax*zmax/2+inherited_phi+new_phi)
    if min(Emin.lo,macro_growth.lo,lower_inward.lo,upper_inward.lo)<=0:
        raise WorkLimit('Complete continuous temporal invariant guards unresolved')
    tick();h_min=(g*bh+Emin*z0*z0/2)/(g+Emin*z0)
    if not -H.hi<h_min.lo<h_min.hi<0:raise WorkLimit('Temporal head barrier range')
    return dict(head_lower_cm=h_min.record(),macro_growth_lower=str(macro_growth.lo),
        inward_lower_flux=str(lower_inward.lo),inward_upper_flux_margin=str(upper_inward.lo),
        maximum_exchange_upper=str(Jmax.hi),activation_time=parent.time,endpoint=end,
        scope='Necessary selected frozen-real continuous-time invariant, not temporal accuracy or IEEE/libm proof')


def check_head(proof,head):
    if I(head).lo<D(proof['head_lower_cm'][1]):
        exc=TemporalInadmissible('Selected time path violates continuous max-law head invariant')
        exc.temporal_proof=proof;exc.trial_head=head
        raise exc


class TemporalReleaseOwner(ActiveReleaseOwner):
    tag=b'S3A00003'

    def identity(self):
        value=super().identity();value['temporal_contract']='SELECTED_CONTINUOUS_MAX_LAW_INVARIANT_V1'
        value['temporal_scope']='Necessary head barrier from actual activation; unchanged original integrated max law and budgets. Not time convergence.'
        return value

    def validate(self,s,tick):
        super().validate(s,tick)
        proof=temporal_proof(self.parent_owner,s.parent,s.time,tick);check_head(proof,s.head)

    def release(self,*args,**kwargs):
        state,info=super().release(*args,**kwargs)
        return state,dict(info,continuous_temporal_invariant_checked=True)

    def restore(self,data):
        try:return super().restore(data)
        except WorkLimit as exc:raise ValueError('Native temporal admissibility refused: '+str(exc)) from exc


class TemporalContinuedOwner(ContinuedOwner):
    tag=b'S3A00004'

    def identity(self):
        value=super().identity();value['temporal_contract']='SELECTED_CONTINUOUS_MAX_LAW_INVARIANT_V1'
        return value

    def validate(self,s,tick):
        super().validate(s,tick)
        proof=temporal_proof(self.first_owner.parent_owner,s.previous.parent,s.time,tick);check_head(proof,s.head)

    def advance(self,*args,**kwargs):
        state,info=super().advance(*args,**kwargs)
        return state,dict(info,continuous_temporal_invariant_checked=True)

    def restore(self,data):
        try:return super().restore(data)
        except WorkLimit as exc:raise ValueError('Native continued temporal admissibility refused: '+str(exc)) from exc
