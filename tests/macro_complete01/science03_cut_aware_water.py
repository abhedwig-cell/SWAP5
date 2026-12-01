"""One selected conservative cut-aware water/reference owner.

First static/growing step from the supplied anchor only. Production and later
history/phase regimes are not admitted by this prototype.
"""
from dataclasses import dataclass,asdict
import hashlib
import json
import math
from science03_unified_contact import State,Birth
from science03_reference_history import ReferenceHistory,FutureMaterial
from science03_source_age_history import SourceAgeOwner
from science03_integrated_reference_candidate import IntegratedReferenceCandidate
from science03_flux_kink_control import KinkControl
from science03_common_contact import GAUSS
from science03_native_interval import I,V,decimal,Equations
from science03_contact_memory import encoded
from science03_coupled_path import Policy,WorkLimit


PHI2=((-1/math.sqrt(3),1.),(1/math.sqrt(3),1.))


@dataclass(frozen=True)
class WaterState:
    time:float
    head:float
    theta:float
    matrix:float
    macro:float
    boundary:float
    reference:float
    history:ReferenceHistory
    revision:int=0


class CutAwareWater(IntegratedReferenceCandidate):
    tag=b'S3W00001'
    reference_type=SourceAgeOwner

    def __init__(self,soil,calibration,anchor_hash,anchor=None):
        super().__init__(self.reference_type(soil,calibration,anchor_hash))
        self.anchor=anchor

    def identity(self):
        return dict(law='STATIC_GROWING_CUT_AWARE_WATER_V1',reference=self.reference.identity(),
            native=self.tag.decode(),matrix_fraction=.95,macro_capacity=.05,rate=.05,boundary_head=.5,
            boundary_quadrature=GAUSS,flux_time_quadrature=GAUSS,Phi_quadrature=PHI2,
            active_epoch_origin=0.,closed_reference=0.,
            admission='Selected first unsaturated step only; no phase/continuation/full-profile admission')

    def initial(self):
        if self.anchor is None:raise ValueError('Initial physical anchor missing')
        a=self.anchor;history=self.reference.initial(a)
        state=WaterState(a.time,a.head,a.theta,a.matrix,a.macro,a.boundary,a.reference,history)
        self.validate(state);return state

    def validate(self,s,tick=None):
        if tick is None:_,tick=self.reference.budget(20000)
        if type(s) is not WaterState:raise ValueError('Complete water/reference state required')
        self.reference.validate(s.history,tick)
        if not all(math.isfinite(x) for x in (s.time,s.head,s.theta,s.matrix,s.macro,s.boundary,s.reference)):
            raise ValueError('Nonfinite coupled state')
        a=s.history.anchor
        if not(a.head<=s.head<0 and .385<s.theta<.405 and 0<s.macro<.05
               and s.time==s.history.time and s.theta==s.history.theta
               and type(s.revision) is int and s.revision==s.history.revision):
            raise ValueError('Selected coupled state domain')
        tick();theta=self.soil.evaluate(s.head)[0]
        theory=self.reference.value(s.history,s.time,tick)
        if max(abs(theta-s.theta),abs(s.matrix-.95*s.theta),abs(s.macro-.05*s.history.level),abs(theory-s.reference))>2e-14:
            raise ValueError('Coupled constitutive/history state differs')
        inventory=s.matrix+s.macro-a.matrix-a.macro-.05*(s.time-a.time)-(s.boundary-a.boundary)
        if abs(inventory)>2e-14:raise ValueError('Independent coupled external inventory')

    def native(self,s):
        self.validate(s);body=encoded(dict(identity=self.identity(),state=asdict(s)))
        return self.tag+hashlib.sha256(body).digest()+body

    def restore(self,data):
        if not 40<=len(data)<=8000000 or data[:8]!=self.tag:raise ValueError('Water native format')
        if hashlib.sha256(data[40:]).digest()!=data[8:40]:raise ValueError('Water native checksum')
        value=json.loads(data[40:])
        if set(value)!={'identity','state'} or encoded(value['identity'])!=encoded(self.identity()):raise ValueError('Water native identity')
        d=value['state'];history=d['history']
        if set(d)!={'time','head','theta','matrix','macro','boundary','reference','history','revision'}:
            raise ValueError('Water native state fields')
        if set(history)!={'anchor','future','revision'}:raise ValueError('Water reference history fields')
        a=history['anchor'];anchor=State(**dict(a,cohorts=tuple(Birth(**b) for b in a['cohorts'])))
        history=ReferenceHistory(anchor,tuple(FutureMaterial(**f) for f in history['future']),history['revision'])
        s=WaterState(**dict(d,history=history));self.validate(s);return s

    def basis(self,old,end,head,tick):
        a=old.history.anchor;dt=end-old.time;tick();theta=self.soil.evaluate(head)[0]
        B=0.;samples=[]
        for node,w in GAUSS:
            f=(node+1)/2;th=old.theta+(theta-old.theta)*f;h,k=self.inverse(th,tick)
            B+=dt*w/2*.001*(.5-h);samples.append((f,w,h,k,th))
        m=.95*theta;w=old.macro+old.matrix-m+.05*dt+B
        if not(0<w<.05 and old.theta<=theta<.405):raise WorkLimit('Darcy predictor outside physical stocks')
        z=w/.05;J=0.
        for f,weight,h,k,th in samples:
            tick();zz=old.macro/.05+(z-old.macro/.05)*f
            E=.12*k*(1-(1-self.reference.seed.calibration['factor'])*((.405-th)/self.reference.seed.range)**self.reference.seed.alpha)
            J+=dt*weight/2*E*(zz*zz/2-h*zz)
        return m-old.matrix-B-J,dict(theta=theta,matrix=m,macro=w,boundary=B,darcy=J)

    def basis_derivative(self,old,end,head,tick):
        c=self.coefficients;dt=end-old.time;eq=Equations(c,old.matrix,old.macro/.05,dt,.33)
        tick();theta,_=eq.curves(V(I(head),1),'DRY');B=V(0);samples=[]
        for node,w in GAUSS:
            tick();f=(node+1)/2;th=old.theta+(theta-old.theta)*f
            h=-((c[24]/((th-c[0])*c[27]))**decimal(1/c[6])-1)**decimal(1/c[5])/c[3]
            _,k=eq.curves(h,'DRY');B+=dt*w/2*.001*(.5-h);samples.append((f,w,h,k,th))
        z=(old.macro+old.matrix-.95*theta+.05*dt+B)/.05;J=V(0)
        for f,w,h,k,th in samples:
            tick();zz=old.macro/.05+(z-old.macro/.05)*f
            E=.12*k*(1-(1-self.reference.seed.calibration['factor'])*((.405-th)/self.reference.seed.range)**decimal(self.reference.seed.alpha))
            J+=dt*w/2*E*(zz*zz/2-h*zz)
        return (.95*theta-old.matrix-B-J).d

    def structure(self,old,end,tick):
        a=old.history.anchor;dt=end-old.time;c=self.coefficients;alpha=self.reference.seed.alpha
        if not .5<=alpha<=1:raise WorkLimit('Structural Phi monotonicity alpha premise')
        max_theta=I(old.theta)+I(dt)*(I(.05)+I(.001)*(I(.5)-old.head))/.95
        if max_theta.hi>=decimal(self.dry_theta):raise WorkLimit('Structural proof reaches native retention seam')
        th=V(I(max_theta.hi));upper=-((c[24]/((th-c[0])*c[27]))**decimal(1/c[6])-1)**decimal(1/c[5])/c[3]
        eq=Equations(c,old.matrix,old.macro/.05,dt,.33);tick()
        theta,_=eq.curves(V(I(old.head,upper.v.hi),1),'DRY')
        positivity=I(1.5)-alpha*(max_theta-old.theta)/(I(.405)-max_theta)
        path_theta=V(I(old.theta,max_theta.hi),I(0,theta.d.hi))
        h=-((c[24]/((path_theta-c[0])*c[27]))**decimal(1/c[6])-1)**decimal(1/c[5])/c[3]
        tick();_,k=eq.curves(h,'DRY')
        E=.12*k*(1-(1-self.reference.seed.calibration['factor'])*((.405-path_theta)/self.reference.seed.range)**decimal(alpha))
        zmax=(I(old.macro)+dt*(I(.05)+I(.001)*(I(.5)-old.head)))/.05
        G=zmax*zmax/2-old.head*zmax
        lower=.95*theta.d-I(dt)*I(max(0,E.d.hi))*G
        if positivity.lo<=0 or lower.lo<=0:raise WorkLimit('Continuous full-flux monotonicity unresolved')
        return dict(status='POSITIVE_CONTINUOUS_FULL_FLUX_PRESSURE_DERIVATIVE_BOUND',head=[str(old.head),str(upper.v.hi)],
            derivative=lower.record(),new_reference_time_positive_margin=positivity.record(),
            scope='Selected alpha/static growth: Phi and geometric contributions nonincreasing; only positive E derivative retained. Continuous integrals, not a formal quadrature/IEEE root proof.'),float(upper.v.hi)

    def full(self,old,end,head,tick):
        _,base=self.basis(old,end,head,tick)
        if base['macro']<=old.macro:raise WorkLimit('Full candidate needs strictly growing support')
        frame=FutureMaterial(old.time,end,old.theta,base['theta'],old.macro/.05,base['macro']/.05)
        history=ReferenceHistory(old.history.anchor,old.history.future+(frame,),old.history.revision+1)
        self.reference.validate(history,tick)
        T=self.reference.value(history,end,tick)
        point=WaterState(end,head,base['theta'],base['matrix'],base['macro'],old.boundary+base['boundary'],T,history,old.revision+1)
        control=self.make_control(old,history,point,tick)
        event=control.time_event();cuts=(0.,math.sqrt(event['elapsed']),math.sqrt(end-old.time))
        J=0.;Bcheck=0.;pieces=[]
        for lo,hi in zip(cuts,cuts[1:]):
            exchange=0.;boundary=0.;cut_error=0.
            for node,w in GAUSS:
                u=(lo+hi)/2+(hi-lo)*node/2
                row=control.rate(old.time+u*u);weight=(hi-lo)*w*u
                exchange+=weight*row['flux'];boundary+=weight*row['boundary']
                witness=row['new']['cut_certificate']
                if witness:cut_error+=weight*float(witness['flux_error_upper'])
            J+=exchange;Bcheck+=boundary;pieces.append(dict(exchange=exchange,boundary=boundary,cut_error=cut_error))
        r=point.matrix-old.matrix-base['boundary']-J
        rm=point.macro-old.macro-.05*(end-old.time)+J
        return r,point,dict(integrated_exchange=J,integrated_boundary=base['boundary'],matrix_residual=r,macro_residual=rm,
            independent_boundary_quadrature_difference=Bcheck-base['boundary'],panels=pieces,time_event=event)

    def make_control(self,old,history,point,tick):
        return KinkControl(self,history,point,tick,PHI2,bounded_cut=True)

    def prepare_step(self,old,end,tick):
        if old.history.future:raise WorkLimit('Committed-source continuation not yet qualified')

    def advance(self,old,end,policy=Policy()):
        used,tick=self.reference.budget(policy.max_evaluations)
        self.validate(old,tick)
        if not math.isfinite(end) or not old.time<end<=1.3:raise ValueError('Coupled step time domain')
        self.prepare_step(old,end,tick)
        proof,upper=self.structure(old,end,tick)
        lo=old.head;hi=upper;fl,_=self.basis(old,end,lo,tick);fh,_=self.basis(old,end,hi,tick)
        if not fl<0<fh:raise WorkLimit('Darcy predictor bracket')
        for _ in range(64):
            mid=(lo+hi)/2;fm,_=self.basis(old,end,mid,tick)
            if abs(fm)<=2e-15:head=mid;break
            trial=mid+(mid-lo)*(-1 if fl<fh else 1)*fm/math.sqrt(fm*fm-fl*fh)
            if not lo<trial<hi:raise WorkLimit('Darcy predictor update')
            ft,_=self.basis(old,end,trial,tick)
            if abs(ft)<=2e-15:head=trial;break
            if fm*ft<0:
                if mid<trial:lo,fl,hi,fh=mid,fm,trial,ft
                else:lo,fl,hi,fh=trial,ft,mid,fm
            elif fl*ft<0:hi,fh=trial,ft
            else:lo,fl=trial,ft
        else:raise WorkLimit('Darcy predictor iteration cap')
        derivative=self.basis_derivative(old,end,head,tick)
        if derivative.lo<=0:raise WorkLimit('Darcy predictor derivative')
        slope=float((derivative.lo+derivative.hi)/2);trace=[];last=None
        for iteration in range(64):
            try:r,state,info=self.full(old,end,head,tick)
            except WorkLimit as exc:
                exc.root_trace=trace;exc.work_evaluations=used[0];exc.trial_head=head;raise
            trace.append(dict(head=head,residual=r,work=used[0]))
            if abs(r)<=2e-15:break
            if last is not None:
                slope=(r-last[1])/(head-last[0])
                if not slope>0:raise WorkLimit('Full-flux secant slope')
            last=(head,r);head=head-r/slope
            if not old.head<head<upper:raise WorkLimit('Full-flux correction outside structural domain')
        else:raise WorkLimit('Full-flux nonlinear iteration cap')
        self.validate(state,tick)
        if max(abs(info['matrix_residual']),abs(info['macro_residual']))>2e-14:
            raise WorkLimit('Full-flux independent separate stocks')
        info.update(work_evaluations=used[0],root_trace=trace,structure=proof,
            accepted_water_step=True,root_scope='Numerical cut-aware root and continuous monotonicity premises; quadrature/IEEE/global field proofs not inherited')
        return state,info
