"""Whole selected growing-head domain for the first integrated candidate.

Frozen-real Gaussian/native dry equations; not a formal IEEE/libm proof.
"""
from decimal import Decimal as D
import math
from science03_native_interval import I,V,decimal,Equations
from science03_active_reference_event import maximum,clipped
from science03_coupled_path import WorkLimit


class IntegratedCertificate:
    def __init__(self,model,old,end,tick):
        self.model,self.old,self.end,self.tick=model,old,end,tick
        model.reference.validate(old,tick)
        if old.future:raise ValueError('Selected first integrated proof only')
        self.a=old.anchor;self.dt=end-self.a.time;self.c=model.coefficients
        self.nodes=model.reference.nodes;self.source=model.reference
        self.eq=Equations(self.c,self.a.matrix,self.a.level,self.dt,.33)
        self.cache={};self.points=[]
        for b in self.a.cohorts:
            for node,w in self.nodes:
                tick();x=(b.left+b.right)/2+(b.right-b.left)*node/2
                f=b.fraction(x);born=b.born(x)
                theta=b.theta0+(b.theta1-b.theta0)*f
                S0=self.source.seed.smax*((.405-theta)/self.source.seed.range)**self.source.seed.alpha
                self.points.append((x,w*(b.right-b.left)/2,born,S0,b.reference0+(b.reference1-b.reference0)*f))

    def inverse(self,theta):
        c=self.c
        return -((c[24]/((theta-c[0])*c[27]))**decimal(1/c[6])-1)**decimal(1/c[5])/c[3]

    def old_gain(self,s):
        if s not in self.cache:
            result=I(0);dt=I(self.dt)*s
            for x,dx,born,S0,Tb in self.points:
                self.tick();age=I(self.a.time)-born
                result+=I(dx)*self.source.gamma*S0*dt/((age+dt)**D('.5')+age**D('.5'))/.95
            self.cache[s]=result
        return self.cache[s]

    def evaluate(self,box,derivative=False):
        a=self.a;src=self.source;dt=self.dt
        self.tick();h=V(box,1 if derivative else 0);theta,_=self.eq.curves(h,'DRY')
        delta=theta-a.theta;B=V(0);samples=[]
        for node,w in self.nodes:
            self.tick();s=(node+1)/2;th=a.theta+delta*s
            hh=self.inverse(th);_,K=self.eq.curves(hh,'DRY')
            B+=decimal(dt)*decimal(w)/2*decimal(.001)*(.5-hh)
            samples.append((s,w,th,hh,K))
        dw=(a.macro+a.matrix-.95*theta+.05*dt+B-a.macro)/.05
        if dw.v.hi<=0:return None,dw.v
        # Restrict to the required growing-support domain, never extrapolate a
        # negative newly born width into a fractional reference formula.
        dw=clipped(dw,0,D('Infinity'))
        Ts={}
        def theory(s):
            if s==0:return V(a.reference)
            if s not in Ts:
                total=V(self.old_gain(s))+a.reference
                for node,w in self.nodes:
                    self.tick();v=(node+1)/2;birth=s*(1-v*v)
                    S0=src.seed.smax*((.405-(a.theta+delta*birth))/src.seed.range)**decimal(src.seed.alpha)
                    coefficient=decimal(w)*decimal(src.gamma)/decimal(.95)*decimal(s)**D('1.5')*decimal(dt)**D('.5')*decimal(v)*decimal(v)
                    total+=dw*S0*coefficient
                Ts[s]=total
            return Ts[s]
        J=V(0)
        for s,w,th,hh,K in samples:
            T=theory(s);z=a.level+dw*s
            factor=1-(1-src.seed.calibration['factor'])*((.405-th)/src.seed.range)**decimal(src.seed.alpha)
            E=.12*K*factor;flux=V(0)
            for x,dx,born,S0,Tb in self.points:
                self.tick();gap=.405+T-Tb-th
                phi=src.gamma*src.seed.smax*(gap/src.seed.range)**decimal(src.seed.alpha)/(2*(decimal(a.time-born)+decimal(dt)*decimal(s))**D('.5'))
                flux+=decimal(dx)*maximum(phi,E*(z-hh-x))
            for node,ww in self.nodes:
                self.tick();v=(node+1)/2;birth=s*(1-v*v)
                Tb=theory(birth);gap=.405+T-Tb-th
                phi=decimal(ww)*dw*src.gamma*(decimal(s)/decimal(dt))**D('.5')/2*src.seed.smax*(gap/src.seed.range)**decimal(src.seed.alpha)
                dx=decimal(ww)*dw*s*v
                darcy=dx*E*(dw*(s-birth)-hh)
                flux+=maximum(phi,darcy)
            J+=decimal(dt)*decimal(w)/2*flux
        return .95*theta-a.matrix-B-J,dw.v

    def certify(self,budget=256):
        a=self.a;dt=self.dt
        # Since theta rises, h(t)>=h_old. Thus B<=dt*g*(.5-h_old).
        # Any larger theta requires W_end<=W_old and is outside this component.
        max_theta=I(a.theta)+I(dt)*(I(.05)+I(.001)*(I(.5)-a.head))/.95
        self.tick();dry_theta,_=self.eq.curves(V(I(self.model.dry_head)),'DRY')
        if max_theta.hi>=dry_theta.v.lo:raise WorkLimit('Integrated proof reaches native retention seam')
        upper=self.inverse(V(I(max_theta.hi))).v.hi
        pending=[(decimal(a.head),upper)];roots=[];audit=[];used=0
        while pending:
            used+=1
            if used>budget:raise WorkLimit('Integrated head certificate box cap')
            lo,hi=pending.pop();value,width=self.evaluate(I(lo,hi),True)
            row=dict(head=[str(lo),str(hi)],new_width=width.record())
            if value is None:row['decision']='NO_GROWING_SUPPORT'
            elif value.v.lo>0 or value.v.hi<0:row.update(decision='RESIDUAL_EXCLUDED',residual=value.v.record())
            else:
                if width.lo>0 and value.d.lo>0:
                    left,_=self.evaluate(I(lo));right,_=self.evaluate(I(hi))
                    if left is not None and right is not None and left.v.hi<0<right.v.lo:
                        row.update(decision='ONE_ROOT_IVT_MONOTONE',derivative=value.d.record(),
                            left_residual=left.v.record(),right_residual=right.v.record())
                        roots.append(row);audit.append(row);continue
                mid=(lo+hi)/2
                if mid in (lo,hi):raise WorkLimit('Integrated head subdivision unresolved')
                row['decision']='SUBDIVIDED';pending.extend(((lo,mid),(mid,hi)))
            audit.append(row)
        return dict(status='EXACTLY_ONE_ROOT' if len(roots)==1 else 'ROOT_COUNT_'+str(len(roots)),
            roots=roots,audit=audit,boxes_used=used,budget=budget,head_domain=[str(a.head),str(upper)],
            mass_upper_theta=max_theta.record(),excluded_higher_heads='Integrated boundary upper bound makes growing support impossible',
            scope='Complete selected monotone-wetting/static-growing first-candidate head domain; frozen real Gaussian/native dry retention law, not IEEE/libm or shrinking/other-phase/full-profile proof')
