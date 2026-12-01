"""Whole-duration bounds for the actual end-rate active-history event rule.

Static current capacity, original layer1, old theory/birth frames retained.
Certificates cover frozen real quadrature equations, not IEEE/libm error.
"""
from decimal import Decimal as D
import math
from science03_native_interval import I,V,decimal
from science03_common_contact import GAUSS
from science03_coupled_path import WorkLimit


def clipped(value,lo,hi):
    a=max(value.v.lo,decimal(lo));b=min(value.v.hi,decimal(hi))
    if a>b:raise ValueError('Known material range inconsistent')
    return V(I(a,b),value.d)


def maximum(a,b):
    if a.v.lo>b.v.hi:return a
    if b.v.lo>a.v.hi:return b
    return V(I(max(a.v.lo,b.v.lo),max(a.v.hi,b.v.hi)),a.d.hull(b.d))


class ActiveReferenceEvent:
    def __init__(self,model,old,max_end,tick=lambda:None):
        model.validate(old)
        if not(model.temporal_rule=='end_rate' and model.lateral_basis=='intrinsic' and old.capacity==.05
               and .385<old.theta<.405 and old.reference>0 and old.cohorts
               and all(b.theta1<=old.theta for b in old.cohorts)):
            raise ValueError('Selected static active-reference event domain')
        self.model,self.old,self.tick=model,old,tick
        self.R=model.rate(old.time,max_end);self.V=model.vertical*.5
        if self.R<=0 or self.V<=0 or model.alpha<=0:raise ValueError('Positive event coefficients required')
        self.D=.95*.405-old.matrix;self.P=self.R+self.V;self.C=.05
        tick();self.E=.12*model.soil.evaluate(0.)[1];self.gamma=.4*math.sqrt(.95)
        self.neutral=(I(self.D)/I(self.P)).hi
        self.upper=min(decimal(max_end-old.time),((I(self.D)+self.C-old.macro)/self.P).lo)
        if not 0<self.neutral<self.upper:raise ValueError('Selected event growth interval unavailable')
        self.frames=[]
        for b in old.cohorts:
            age0=old.time-b.born(b.right);age1=old.time-b.born(b.left)
            if not 0<=age0<age1:raise ValueError('Old birth age domain')
            self.frames.append((b,age0,age1))

    def early_bound(self):
        t=I(self.neutral);sumw=sum((I(w) for _,w in GAUSS),I(0));theory=I(0);entries=[]
        for b,a0,a1 in self.frames:
            self.tick();fr=I(b.first,b.last);c=I(b.c0)+I(b.dc)*fr
            A=b.dw*b.c0-b.w0*b.dc
            speed=I(A)/(I(b.end-b.begin)*c*c)
            speed=I(0,speed.hi)
            span=I(a1-a0)/((t+a1)**D('.5')+(t+a0)**D('.5'))
            time_weight=t*span*sumw*I(self.gamma)/2*speed
            theta=I(b.theta0)+I(b.theta1-b.theta0)*fr
            S0=I(self.model.smax)*((I(.405)-theta)/self.model.range)**decimal(self.model.alpha)
            theory+=time_weight*I(0,S0.hi)
            area=sumw*speed*I(a1-a0)
            entries.append((time_weight,area,min(b.reference0,b.reference1)))
        # Cover the tiny exact-neutral division enclosure as well; no gap is
        # left between the shrinking and growing support regions.
        epsilon=max(D(0),(I(self.P)*t-self.D).hi)
        amp=sumw*I(self.gamma)*I(epsilon)*(t**D('.5'))/(2*I(self.C))
        S0new=I(self.model.smax)*((I(.405)-self.old.theta)/self.model.range)**decimal(self.model.alpha)
        delta=(theory+amp*S0new)/.95
        J=I(0)
        for weight,area,Tb in entries:
            Sact=I(self.model.smax)*((I(self.old.reference)+I(0,delta.hi)-Tb)/self.model.range)**decimal(self.model.alpha)
            J+=weight*I(0,Sact.hi)+t*I(self.E)*I(self.old.level+float(epsilon)/self.C)*area
        normalized_delta=I(0,(I(delta.hi)/self.model.range).hi)
        J+=amp*I(self.model.smax)*normalized_delta**decimal(self.model.alpha)
        J+=sumw*t*I(self.E)*I(epsilon)*I(epsilon)/(I(self.C)*I(self.C))
        residual=I(self.D)-I(self.V)*t-I(0,J.hi)
        return dict(domain=['0',str(self.neutral)],residual_lower_bound=str(residual.lo),
            theoretical_gain_upper=str(delta.hi),exchange_upper=str(J.hi),
            decision='EARLIER_ADMISSIBLE_ROOTS_EXCLUDED' if residual.lo>0 else 'UNKNOWN')

    def evaluate(self,box,derivative=False):
        t=V(box,1 if derivative else 0);m=self.model;old=self.old
        dw=clipped(self.P*t-self.D,0,D('Infinity'));z=(old.macro+dw)/self.C
        theory=V(0);old_nodes=[];new_nodes=[]
        for b,a0,a1 in self.frames:
            lo=(t+a0)**D('.5');hi=(t+a1)**D('.5');span=(a1-a0)/(hi+lo)
            for node,weight in GAUSS:
                self.tick();v=(decimal(node)+1)/2
                # Stable old age; mathematically identical to u^2-tau.
                age=(1-v)**2*decimal(a0)+v*v*decimal(a1)+2*v*(1-v)*(t*(decimal(a0)+decimal(a1))+decimal(a0)*decimal(a1))/(((t+a0)*(t+a1))**D('.5')+t)
                f=clipped((old.time-b.begin-age)/(b.end-b.begin),b.first,b.last)
                x=(b.w0+b.dw*f)/(b.c0+b.dc*f)
                speed=(b.dw*b.c0-b.w0*b.dc)/((b.end-b.begin)*(b.c0+b.dc*f)*(b.c0+b.dc*f))
                theta=b.theta0+(b.theta1-b.theta0)*f
                S0=m.smax*((.405-theta)/m.range)**decimal(m.alpha)
                amp=t*self.gamma*span*decimal(weight)*speed/2
                theory+=amp*S0
                Tb=b.reference0+(b.reference1-b.reference0)*f
                u=(1-v)*lo+v*hi;dx=span*decimal(weight)*u*speed
                old_nodes.append((amp,Tb,t*self.E*dx*clipped(z-x,0,D('Infinity'))))
        for node,weight in GAUSS:
            self.tick();v=(decimal(node)+1)/2;f=1-v*v
            S0=I(m.smax)*((I(.405)-old.theta)*v*v/m.range)**decimal(m.alpha)
            amp=decimal(weight)*decimal(self.gamma)*dw*(t**D('.5'))/(2*self.C)
            theory+=amp*V(S0)
            darcy=decimal(weight)*v*v*v*decimal(self.E)*t*dw*dw/(self.C*self.C)
            new_nodes.append((amp,v,darcy))
        delta=theory/.95;J=V(0)
        for amp,Tb,darcy in old_nodes:
            gap=old.reference+delta-Tb
            gap=V(I(max(gap.v.lo,delta.v.lo),gap.v.hi),gap.d)
            phi=amp*m.smax*(gap/m.range)**decimal(m.alpha)
            J+=maximum(phi,darcy)
        for amp,v,darcy in new_nodes:
            phi=amp*m.smax*((delta*v*v)/m.range)**decimal(m.alpha)
            J+=maximum(phi,darcy)
        return self.D-self.V*t-J,delta,J

    def certify(self,budget=256):
        early=self.early_bound()
        if early['decision']=='UNKNOWN':raise WorkLimit('Active event earlier-domain bound unresolved')
        pending=[(self.neutral,self.upper)];audit=[];roots=[];used=0
        while pending:
            used+=1
            if used>budget:raise WorkLimit('Active event interval box cap')
            a,b=pending.pop();value,_,_=self.evaluate(I(a,b))
            row=dict(duration=[str(a),str(b)],residual=value.v.record())
            if value.v.lo>0 or value.v.hi<0:
                row['decision']='RESIDUAL_EXCLUDED';audit.append(row);continue
            try:
                result,_,_=self.evaluate(I(a,b),True)
                left,_,_=self.evaluate(I(a));right,_,_=self.evaluate(I(b))
                unique=result.d.hi<0 and left.v.lo>0 and right.v.hi<0
            except ValueError:unique=False
            if unique:
                row.update(decision='ONE_ROOT_IVT_MONOTONE',derivative=result.d.record(),
                    left_residual=left.v.record(),right_residual=right.v.record())
                roots.append(row);audit.append(row);continue
            mid=(a+b)/2
            if mid in (a,b):raise WorkLimit('Active event interval subdivision unresolved')
            row['decision']='SUBDIVIDED';audit.append(row);pending.extend(((a,mid),(mid,b)))
        status='EXACTLY_ONE_ROOT' if len(roots)==1 else 'ROOT_COUNT_'+str(len(roots))
        return dict(status=status,earlier_domain=early,growth_domain=[str(self.neutral),str(self.upper)],
            roots=roots,audit=audit,boxes_used=used,budget=budget,
            scope='Complete selected stock-admissible duration interval up to the next forcing event. Actual old/new Gaussian end-rate equation, frozen real coefficients; not IEEE/libm or full-profile proof.')
