"""One stock ledger with constitutive time cuts and Darcy/excess separation.

Selected process prototype only. The physical max(Phi,Darcy) law is unchanged.
"""
import math
from science03_centered_sources import CenteredSources,CenteredPreparation,CenteredWater
from science03_cut_aware_water import WaterState
from science03_reference_history import FutureMaterial,ReferenceHistory
from science03_common_contact import GAUSS
from science03_native_interval import I,V
from science03_coupled_path import WorkLimit
from audit_science03_active_reference_error import gauss

EXCESS4=((-0.8611363115940526,0.34785484513745385),
         (-0.3399810435848563,0.6521451548625461),
         (0.3399810435848563,0.6521451548625461),
         (0.8611363115940526,0.34785484513745385))
BOUNDARY12=gauss(12)


class Centered12Sources(CenteredSources):
    order=12

    def __init__(self,*args):
        super().__init__(*args)
        if self.error_upper>I('1e-18').hi:raise WorkLimit('Centered12 completed-source remainder')

    def record(self):
        value=super().record();value['method']='CENTERED12_COMPLETED_SOURCES_AGE_AT_LEAST_2_MAX_ELAPSED'
        return value


class Centered12Preparation(CenteredPreparation):
    completed_type=Centered12Sources


class SplitTimeWater(CenteredWater):
    tag=b'S3W00006'

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.seam_thetas=tuple(self.soil.evaluate(h)[0] for h in (self.dry_head,self.coefficients[8]))

    def identity(self):
        value=super().identity();value['old_source_preparation']='Centered12 completed-source moments; geometric two-tail remainder <=1e-18'
        value['constitutive_time_cuts']='Native theta at1.05*h_entry and h_entry on the same linear-theta path'
        value['flux_time_quadrature']=dict(whole_wall_Darcy=GAUSS,absorption_excess=EXCESS4)
        value['boundary_check_quadrature']=BOUNDARY12
        return value

    def prepare_step(self,old,end,tick):
        self.source_cache=Centered12Preparation(self.reference,old,end,tick)

    def fractions(self,old,theta):
        if theta==old.theta:return (0.,1.)
        return (0.,*[(cut-old.theta)/(theta-old.theta) for cut in self.seam_thetas if old.theta<cut<theta],1.)

    def basis(self,old,end,head,tick):
        dt=end-old.time;tick();theta=self.soil.evaluate(head)[0]
        if not old.theta<=theta<.405:raise WorkLimit('Split-time endpoint theta domain')
        cuts=self.fractions(old,theta);B=0.;samples=[]
        for left,right in zip(cuts,cuts[1:]):
            half=(right-left)/2
            for node,w in GAUSS:
                f=(left+right)/2+half*node;th=old.theta+(theta-old.theta)*f
                h,k=self.inverse(th,tick);weight=dt*half*w
                B+=weight*.001*(.5-h);samples.append((f,weight,h,k,th))
        m=.95*theta;stock=old.macro+old.matrix-m+.05*dt+B
        if not 0<stock<.05:raise WorkLimit('Split-time predictor physical stocks')
        z=stock/.05;J=0.
        for f,weight,h,k,th in samples:
            tick();zz=old.macro/.05+(z-old.macro/.05)*f
            E=.12*k*(1-(1-self.reference.seed.calibration['factor'])*((.405-th)/self.reference.seed.range)**self.reference.seed.alpha)
            J+=weight*E*(zz*zz/2-h*zz)
        return m-old.matrix-B-J,dict(theta=theta,matrix=m,macro=stock,boundary=B,darcy=J,time_fractions=cuts)

    def basis_derivative(self,old,end,head,tick):
        dt=end-old.time;tick();actual,_,capacity=self.soil.evaluate(head);theta=V(I(actual),I(capacity))
        cuts=[V(0)]
        if actual>old.theta:
            cuts.extend((cut-old.theta)/(theta-old.theta) for cut in self.seam_thetas if old.theta<cut<actual)
        cuts.append(V(1));B=V(0);samples=[]
        for left,right in zip(cuts,cuts[1:]):
            half=(right-left)/2
            for node,w in GAUSS:
                f=(left+right)/2+half*node;th=old.theta+(theta-old.theta)*f
                h=self.hydraulics.inverse_dual(th,tick);_,k=self.hydraulics.curves(h,tick)
                weight=dt*half*w;B+=weight*.001*(.5-h);samples.append((f,weight,h,k,th))
        z=(old.macro+old.matrix-.95*theta+.05*dt+B)/.05;J=V(0)
        from science03_native_interval import decimal
        for f,weight,h,k,th in samples:
            tick();zz=old.macro/.05+(z-old.macro/.05)*f
            E=.12*k*(1-(1-self.reference.seed.calibration['factor'])*((.405-th)/self.reference.seed.range)**decimal(self.reference.seed.alpha))
            J+=weight*E*(zz*zz/2-h*zz)
        return (.95*theta-old.matrix-B-J).d

    def full(self,old,end,head,tick):
        _,base=self.basis(old,end,head,tick);dt=end-old.time
        if base['macro']<=old.macro:raise WorkLimit('Split-time full candidate needs growing support')
        frame=FutureMaterial(old.time,end,old.theta,base['theta'],old.macro/.05,base['macro']/.05)
        history=ReferenceHistory(old.history.anchor,old.history.future+(frame,),old.history.revision+1)
        self.reference.validate(history,tick);T=self.reference.value(history,end,tick)
        point=WaterState(end,head,base['theta'],base['matrix'],base['macro'],old.boundary+base['boundary'],T,history,old.revision+1)
        control=self.make_control(old,history,point,tick);event=control.time_event()
        cuts=sorted(set([math.sqrt(dt*f) for f in base['time_fractions']]+[math.sqrt(event['elapsed'])]))
        excess=0.;pieces=[]
        for left,right in zip(cuts,cuts[1:]):
            amount=0.;error=0.
            for node,w in EXCESS4:
                u=(left+right)/2+(right-left)*node/2
                row=control.rate(old.time+u*u);weight=(right-left)*w*u
                correction=row['flux']-row['whole_wall_darcy']
                if correction< -64*math.ulp(row['whole_wall_darcy']):raise WorkLimit('Darcy/excess decomposition sign')
                amount+=weight*correction
                for witness in [row['new']['cut_certificate']]+[r.get('cut_certificate') for r in row['old']]:
                    if witness:error+=weight*float(witness['flux_error_upper'])
            excess+=amount;pieces.append(dict(excess=amount,cut_error=error))
        Bcheck=0.
        for left,right in zip(base['time_fractions'],base['time_fractions'][1:]):
            for node,w in BOUNDARY12:
                f=(left+right)/2+(right-left)*node/2
                th=old.theta+(point.theta-old.theta)*f;h,_=self.inverse(th,tick)
                Bcheck+=dt*(right-left)*w/2*.001*(.5-h)
        J=base['darcy']+excess;r=point.matrix-old.matrix-base['boundary']-J
        rm=point.macro-old.macro-.05*dt+J
        return r,point,dict(integrated_exchange=J,integrated_boundary=base['boundary'],
            integrated_whole_wall_darcy=base['darcy'],integrated_absorption_excess=excess,
            matrix_residual=r,macro_residual=rm,independent_boundary_quadrature_difference=Bcheck-base['boundary'],
            time_fractions=base['time_fractions'],sqrt_time_cuts=cuts,panels=pieces,time_event=event)
