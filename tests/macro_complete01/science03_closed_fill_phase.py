"""Selected integrated fill closure and saturated owner; no production admission.

Keep the completed nonlinear absorption history separate from physical wet
births during saturation. All proposal work uses one caller-owned counter.
"""
from dataclasses import dataclass,asdict
import hashlib
import hmac
import json
import math
import secrets
from science03_contact_memory import encoded
from science03_reference_history import ReferenceHistory,FutureMaterial
from science03_unified_contact import State,Birth
from science03_coupled_path import WorkLimit
from science03_fill_duration_transport import transport_bound
from run_science03_partition_root import CompleteContactFill
from science03_partition_clock_flux import PartitionClockFlux


class ObservedContactFlux(PartitionClockFlux):
    def rate(self,s,label,orders=(4,8)):
        progress=self.probe.contact_progress
        progress['started_queries']+=1;progress['last_head']=-s*s
        row=super().rate(s,label,orders)
        progress['completed_queries']+=1;progress['last_mode']=row[1]['mode']
        return row


class PhaseFillProbe(CompleteContactFill):
    accepted_flux_type=ObservedContactFlux

    def evaluate_complete(self,tau):
        self.contact_progress=dict(started_queries=0,completed_queries=0)
        self.phase_stage='COMPLETE_CONTINUOUS_FLUX'
        result=super().evaluate_complete(tau)
        self.phase_stage='DURATION_TRANSPORT'
        return result


@dataclass(frozen=True)
class WetSaturated:
    begin:float
    end:float
    left:float
    right:float


@dataclass(frozen=True)
class ClosedEpoch:
    begin:float
    end:float
    theory:float
    history:ReferenceHistory


@dataclass(frozen=True)
class FilledState:
    time:float
    head:float
    theta:float
    matrix:float
    macro:float
    boundary:float
    inflow:float
    exchange:float
    closed:ClosedEpoch
    wet_saturated:tuple[WetSaturated,...]=()
    phase:str='SATURATED'
    active_reference:float=0.
    active_epoch:None=None
    revision:int=0


class ClosedFillOwner:
    tag=b'S3F00001'

    def __init__(self,water):
        self.water=water;self.reference=water.reference;self.E=.12*water.coefficients[2]
        if not self.E>0:raise ValueError('Selected positive saturated conductivity required')

    def identity(self):
        return dict(native=self.tag.decode(),water=self.water.identity(),
            phase_law='INTEGRATED_FILL_CLOSED_ABSORPTION_THEN_SATURATED_DARCY_V1',
            geometry='Selected static1cm,C=.05,F=.95,fully surviving growing support',
            forcing=dict(inflow=.05,conductance=.001,boundary_head=.5),
            saturated_time_law='Conservative AVF along linear macro stock; algebraic pressure at every path point',
            closed_history='Original common nonlinear source recipes and published closed counter; no continuation in saturated phase',
            saturated_births='Physical wet births only; no active sorption source',
            scope='Selected process prototype; no desaturation, geometry/options/field/native Fortran app admission')

    def hydraulic(self,z,tick):
        tick();h=(.001*.5+self.E*z*z/2)/(.001+self.E*z)
        return h,.001*(.5-h),self.E*(z*z/2-h*z)

    def validate(self,s,tick):
        if type(s) is not FilledState or type(s.closed) is not ClosedEpoch:
            raise ValueError('Typed filled state and closed absorption epoch required')
        c=s.closed;hist=c.history;self.reference.validate(hist,tick)
        a=hist.anchor
        if not all(math.isfinite(x) for x in (s.time,s.head,s.theta,s.matrix,s.macro,s.boundary,
                s.inflow,s.exchange,c.begin,c.end,c.theory,s.active_reference)):
            raise ValueError('Nonfinite phase state')
        if not(s.phase=='SATURATED' and s.active_reference==0. and s.active_epoch is None
                and c.begin==0. and c.end==hist.time<=s.time<=1.3 and hist.theta==.405
                and s.theta==.405 and s.matrix==.95*.405 and 0<s.macro<.05
                and type(s.revision) is int and s.revision==hist.revision+len(s.wet_saturated)):
            raise ValueError('Closed active epoch or saturated stock domain')
        if c.theory!=self.reference.value(hist,c.end,tick):raise ValueError('Closed nonlinear theoretical counter differs')
        t,z=c.end,hist.level
        for frame in s.wet_saturated:
            tick()
            if type(frame) is not WetSaturated or not all(math.isfinite(x) for x in asdict(frame).values()):
                raise ValueError('Typed finite saturated physical birth frame required')
            if not(frame.begin==t<frame.end<=s.time and frame.left==z<frame.right<1.):
                raise ValueError('Saturated wet-birth continuity')
            t,z=frame.end,frame.right
        if t!=s.time or z!=s.macro/.05:raise ValueError('Final physical wet support differs')
        h,B,J=self.hydraulic(z,tick)
        if h<0 or abs(h-s.head)>8*math.ulp(h) or abs(B+J)>2e-14:
            raise ValueError('Saturated algebraic pressure branch')
        tick();theta=self.water.soil.evaluate(s.head)[0]
        if theta!=s.theta:raise ValueError('Native saturated retention differs')
        if max(abs(s.matrix-a.matrix-(s.boundary-a.boundary)-s.exchange),
               abs(s.macro-a.macro-s.inflow+s.exchange),
               abs(s.inflow-.05*(s.time-a.time)))>2e-14:
            raise ValueError('Separate phase water inventory differs')

    def fill(self,old,cap=20000):
        used,tick=self.reference.budget(cap)
        probe=PhaseFillProbe(self.water,old,tick);probe.tail_time_order=16;probe.body_time_order=12
        try:event=probe.localize_complete(used)
        except WorkLimit as exc:
            exc.work=used[0];exc.phase_stage=getattr(probe,'phase_stage','PILOT')
            exc.contact_progress=getattr(probe,'contact_progress',{})
            raise
        if not event['full_residual_within_quota']:raise WorkLimit('Integrated fill residual quota')
        end=old.time+event['duration'];dt=end-old.time
        # Native time is binary64. Transport the actually integrated excess to
        # this accepted duration before publishing stocks or physical births.
        proof=transport_bound(probe,event['reference_evaluation']['duration'],dt)
        error=float(proof['inventory_transport_error_upper']);base=event['reference_evaluation']['excess_cm']
        bulk=probe.darcy(dt);Jlo=bulk+base[0]-error;Jhi=bulk+base[1]+error
        residual=(probe.need-probe.B*dt-Jhi,probe.need-probe.B*dt-Jlo)
        if max(map(abs,residual))>2e-15:raise WorkLimit('Rounded native fill residual quota')
        macro=old.macro-probe.need+probe.P*dt;matrix=.95*.405
        history=ReferenceHistory(old.history.anchor,old.history.future+(
            FutureMaterial(old.time,end,old.theta,.405,old.macro/.05,macro/.05),),old.history.revision+1)
        theory=self.reference.value(history,end,tick)
        a=history.anchor;J=(Jlo+Jhi)/2
        h,_,_=self.hydraulic(macro/.05,tick)
        candidate=FilledState(end,h,.405,matrix,macro,old.boundary+probe.B*dt,
            .05*(end-a.time),old.matrix-a.matrix-(old.boundary-a.boundary)+J,
            ClosedEpoch(0.,end,theory,history),revision=history.revision)
        self.validate(candidate,tick)
        return candidate,dict(root=event,native_duration=dt,native_duration_transport=proof,
            residual_cm=residual,exchange_interval_cm=(Jlo,Jhi),work=used[0],
            arrival_head=0.,saturated_right_head=h,closed_reference=theory,
            physical_births_retained=len(history.anchor.cohorts)+len(history.future),
            scope='Selected integrated fill committed to explicit saturated owner; no desaturation/field admission')

    def mean_boundary(self,z0,z1,tick):
        tick();k=.001/self.E
        if z0==z1:return .001*z0*(.5-z0/2)/(z0+k)
        dz=z1-z0
        return .001*(-(z0+z1)/4+(.5+k/2)-k*(.5+k/2)*math.log1p(dz/(z0+k))/dz)

    def saturated(self,old,end,cap=20000):
        used,original_tick=self.reference.budget(cap);stage=['OLD_VALIDATION'];progress={'root_evaluations':0}
        def tick():
            try:original_tick()
            except WorkLimit as exc:
                exc.work=used[0];exc.phase_stage=stage[0];exc.contact_progress=dict(progress)
                raise
        self.validate(old,tick)
        if not math.isfinite(end) or not old.time<end<=1.3:raise ValueError('Saturated continuation time')
        dt=end-old.time;z0=old.macro/.05
        hi=z0+dt*(.05+.0005)/.05
        if hi>=1:raise WorkLimit('Saturated proposal reaches physical overflow; event not implemented')
        k=.001/self.E
        derivative=.001*(.5*k+hi*k+hi*hi/2)/(z0+k)**2
        if not 1-dt*derivative/.05>0:raise WorkLimit('Saturated AVF monotonicity unresolved')
        stage[0]='SATURATED_ROOT'
        def residual(z):
            progress['root_evaluations']+=1;progress['last_trial_level']=z
            return .05*(z-z0)-dt*(.05+self.mean_boundary(z0,z,tick))
        lo=z0;fl=residual(lo);fh=residual(hi)
        if not fl<0<fh:raise WorkLimit('Saturated growth bracket')
        # Bisection has a proved monotone residual on the complete bracket.
        for iteration in range(64):
            z=(lo+hi)/2;r=residual(z)
            if abs(r)<2e-17:break
            if r>0:hi=z
            else:lo=z
        else:raise WorkLimit('Saturated root iteration cap')
        macro=.05*z;z=macro/.05
        B=dt*self.mean_boundary(z0,z,tick);J=-B;h,_,_=self.hydraulic(z,tick)
        candidate=FilledState(end,h,.405,old.matrix,macro,old.boundary+B,
            old.inflow+.05*dt,old.exchange+J,old.closed,
            old.wet_saturated+(WetSaturated(old.time,end,z0,z),),revision=old.revision+1)
        stage[0]='CANDIDATE_VALIDATION';self.validate(candidate,tick)
        return candidate,dict(work=used[0],iterations=iteration+1,boundary=B,exchange=J,
            root_residual=.05*(z-z0)-dt*(.05+B/dt),
            residual_derivative_lower=1-dt*derivative/.05,
            matrix_residual=candidate.matrix-old.matrix-B-J,
            macro_residual=candidate.macro-old.macro-.05*dt+J,
            closed_epoch_unchanged=candidate.closed==old.closed)

    def native(self,s):
        _,tick=self.reference.budget(20000);self.validate(s,tick)
        body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return self.tag+hashlib.sha256(body).digest()+body

    def restore(self,data):
        if not 40<=len(data)<=8000000 or data[:8]!=self.tag:raise ValueError('Filled native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Filled native checksum')
        def unique(items):
            result={}
            for k,v in items:
                if k in result:raise ValueError('Duplicate native key')
                result[k]=v
            return result
        v=json.loads(data[40:],object_pairs_hook=unique)
        if set(v)!={'identity','state'} or encoded(v['identity'])!=encoded(self.identity()):raise ValueError('Filled native identity')
        s=v['state'];c=s['closed'];hist=c['history'];a=hist['anchor']
        def fields(value,kind):
            if set(value)!=set(kind.__dataclass_fields__):raise ValueError('Missing or foreign typed native fields')
        fields(s,FilledState);fields(c,ClosedEpoch);fields(hist,ReferenceHistory);fields(a,State)
        for b in a['cohorts']:fields(b,Birth)
        for f in hist['future']:fields(f,FutureMaterial)
        for f in s['wet_saturated']:fields(f,WetSaturated)
        a=State(**dict(a,cohorts=tuple(Birth(**b) for b in a['cohorts'])))
        hist=ReferenceHistory(a,tuple(FutureMaterial(**f) for f in hist['future']),hist['revision'])
        closed=ClosedEpoch(**dict(c,history=hist))
        state=FilledState(**dict(s,closed=closed,wet_saturated=tuple(WetSaturated(**f) for f in s['wet_saturated'])))
        _,tick=self.reference.budget(20000);self.validate(state,tick)
        return state


class PhaseSession:
    """Single-use local proposal capability; native data never contains a token."""
    def __init__(self,owner,state):
        self.owner=owner;self.state=state;self.key=secrets.token_bytes(32);self.sequence=0

    def bytes(self):
        return self.owner.native(self.state) if type(self.state) is FilledState else self.owner.water.native(self.state)

    def propose(self,end=None,cap=20000):
        base=hashlib.sha256(encoded(asdict(self.state))).hexdigest()
        state,info=self.owner.fill(self.state,cap) if end is None else self.owner.saturated(self.state,end,cap)
        # No accepted state changes until all physics and validation pass.
        body=encoded(dict(base=base,sequence=self.sequence,state=asdict(state),info=info))
        return state,info,base,self.sequence,hmac.digest(self.key,body,'sha256')

    def commit(self,p):
        state,info,base,sequence,seal=p
        body=encoded(dict(base=base,sequence=sequence,state=asdict(state),info=info))
        if not hmac.compare_digest(seal,hmac.digest(self.key,body,'sha256')) or sequence!=self.sequence or base!=hashlib.sha256(encoded(asdict(self.state))).hexdigest():
            raise ValueError('Foreign, altered, stale or consumed phase proposal')
        self.state=state;self.sequence+=1
        return state
