"""Selected conservative time-integrated candidate, without commit admission.

Actual native inversion, common nonlinear material reference, one water ledger.
Only a first growing/static proposal from the supplied anchor is supported.
"""
from dataclasses import dataclass
import math
from science03_reference_history import ReferenceHistory,FutureMaterial
from science03_coupled_path import WorkLimit


@dataclass(frozen=True)
class Candidate:
    time:float
    head:float
    theta:float
    matrix:float
    macro:float
    boundary:float
    reference:float
    history:ReferenceHistory


class IntegratedReferenceCandidate:
    def __init__(self,reference):
        self.reference=reference;self.soil=reference.seed.soil
        self.coefficients=self.soil.coefficients()
        self.dry_head=1.05*self.coefficients[8]
        self.dry_theta=self.soil.evaluate(self.dry_head)[0]
        self.source_cache=None

    def reference_value(self,history,t,tick):
        if self.source_cache is None:return self.reference.value(history,t,tick)
        return self.reference.value(history,t,tick,cache=self.source_cache)

    def inverse(self,theta,tick):
        if theta<=self.dry_theta:
            # Exact inverse of the native DRY retention expression used in
            # science03_native_interval. Check every constructed h against
            # the pristine native curve and obtain K from that same query.
            c=self.coefficients
            h=-((c[24]/((theta-c[0])*c[27]))**(1/c[6])-1)**(1/c[5])/c[3]
            tick();check,k,_=self.soil.evaluate(h)
            if abs(check-theta)>2e-14 or h>self.dry_head:
                raise WorkLimit('Integrated analytic inverse/native agreement')
            return h,k
        # Literal bounded original-provider inverse policy, with every query
        # charged to the same candidate/root counter.
        lo,hi=-1.,0.;used=0
        while True:
            tick();used+=1;value=self.soil.evaluate(lo)[0]
            if abs(value-theta)<2e-14:
                tick();return lo,self.soil.evaluate(lo)[1]
            if value<theta:break
            if lo<=-1e12 or used>=64:raise WorkLimit('Integrated native inverse domain')
            hi,lo=lo,10*lo
        for _ in range(64-used):
            head=(lo+hi)/2;tick();value,k,_=self.soil.evaluate(head)
            if abs(value-theta)<2e-14:return head,k
            if value>theta:hi=head
            else:lo=head
        raise WorkLimit('Integrated native inverse iteration cap')

    def evaluate(self,old,end,head,tick):
        self.reference.validate(old,tick)
        if old.future:raise ValueError('Selected first integrated candidate only')
        a=old.anchor;dt=end-a.time
        if not (math.isfinite(end) and a.time<end<=1.3 and math.isfinite(head) and a.head<=head<=0.):
            raise ValueError('Selected integrated time/head domain')
        tick();theta,k,_=self.soil.evaluate(head)
        # Native h(0) is exact thetaS. Within-step theta is the same linear
        # physical interpolation used to describe material births.
        samples=[];B=0.
        for node,weight in self.reference.nodes:
            f=(node+1)/2;th=a.theta+(theta-a.theta)*f
            h,k=self.inverse(th,tick)
            boundary=.001*(.5-h);B+=dt*weight*boundary/2
            samples.append((f,weight,h,k,th))
        matrix=.95*theta;macro=a.macro+a.matrix-matrix+.05*dt+B
        if not (a.macro<macro<.05 and a.theta<=theta<=.405):
            raise WorkLimit('Integrated candidate outside strictly growing static support')
        level=macro/.05
        frame=FutureMaterial(a.time,end,a.theta,theta,a.level,level)
        history=ReferenceHistory(a,(frame,),1)
        self.reference.validate(history,tick)
        speed=(level-a.level)/dt;J=0.;counter_at_end=self.reference_value(history,end,tick)
        for f,weight,h,k,th in samples:
            t=a.time+dt*f;T=self.reference_value(history,t,tick)
            z=a.level+(level-a.level)*f
            factor=1-(1-self.reference.seed.calibration['factor'])*((.405-th)/self.reference.seed.range)**self.reference.seed.alpha
            E=.12*k*factor;flux=0.
            # Old material remains entirely wet on this selected path. Fixed
            # material nodes preserve the existing prefix reference maps.
            for b in a.cohorts:
                for node,w in self.reference.nodes:
                    tick();x=(b.left+b.right)/2+(b.right-b.left)*node/2
                    frac=b.fraction(x);born=b.born(x)
                    Tb=b.reference0+(b.reference1-b.reference0)*frac
                    Sact=self.reference.seed.smax*(max(0.,.405+T-Tb-th)/self.reference.seed.range)**self.reference.seed.alpha
                    flux+=w*(b.right-b.left)/2*max(self.reference.gamma*Sact/(2*math.sqrt(t-born)),E*(z-h-x))
            # Newborn sqrt-age transform: all sample birth references come
            # from the common history functional, never endpoint interpolation.
            age=t-a.time
            for node,w in self.reference.nodes:
                tick();v=(node+1)/2;u=math.sqrt(age)*v;born=t-u*u
                x=a.level+speed*(born-a.time);dx=w*speed*age*v
                Tb=self.reference_value(history,born,tick)
                Sact=self.reference.seed.smax*(max(0.,.405+T-Tb-th)/self.reference.seed.range)**self.reference.seed.alpha
                flux+=dx*max(self.reference.gamma*Sact/(2*u),E*(z-h-x))
            J+=dt*weight*flux/2
        candidate=Candidate(end,head,theta,matrix,macro,a.boundary+B,counter_at_end,history)
        residual=matrix-a.matrix-B-J
        # Defining W by this actual integrated external ledger guarantees only
        # the summed stock relation; the separate residual must still close.
        macro_residual=macro-a.macro-.05*dt+J
        external=matrix+macro-a.matrix-a.macro-.05*dt-B
        if abs(external)>2e-14:raise ValueError('Integrated external stock ledger')
        return residual,candidate,dict(integrated_exchange=J,integrated_boundary=B,
            matrix_residual=residual,macro_residual=macro_residual,external_residual=external,
            root_status='UNQUALIFIED_CANDIDATE_EVALUATION',accepted_water_step=False)

    def local_root(self,old,end,lo,hi,cap=20000):
        used,tick=self.reference.budget(cap);trace=[]
        def ev(h):
            try:r,s,info=self.evaluate(old,end,h,tick)
            except WorkLimit as exc:
                exc.root_trace=trace;exc.work_evaluations=used[0];raise
            trace.append(dict(head=h,residual=r,work=used[0]))
            return r,s,info
        fl,_,_=ev(lo);fh,_,_=ev(hi)
        if not fl<0<fh:raise WorkLimit('Selected local candidate bracket unavailable')
        for _ in range(64):
            mid=(lo+hi)/2;fm,s,info=ev(mid)
            if abs(fm)<=2e-15:break
            square=fm*fm-fl*fh
            if square<=0:raise WorkLimit('Selected Ridders update unavailable')
            trial=mid+(mid-lo)*(-1 if fl<fh else 1)*fm/math.sqrt(square)
            if not lo<trial<hi:raise WorkLimit('Selected Ridders update outside local bracket')
            ft,s,info=ev(trial)
            if abs(ft)<=2e-15:break
            if fm*ft<0:
                if mid<trial:lo,fl,hi,fh=mid,fm,trial,ft
                else:lo,fl,hi,fh=trial,ft,mid,fm
            elif fl*ft<0:hi,fh=trial,ft
            else:lo,fl=trial,ft
        else:raise WorkLimit('Selected integrated numerical iteration cap')
        if max(abs(info['matrix_residual']),abs(info['macro_residual']))>2e-14:
            raise WorkLimit('Selected integrated separate stock residual')
        info.update(work_evaluations=used[0],root_trace=trace,
            root_status='LOCAL_NUMERIC_ROOT_GLOBAL_COUNT_UNKNOWN_NOT_ACCEPTED')
        return s,info
