"""Selected analytical source reconstruction across two native hydraulic seams.

No water or phase admission. Frozen-real interval/dual operations are scoped to
the qualified factored-fit original provider, with native point verification.
"""
import math
from science03_native_interval import I,V,decimal,Equations
from science03_coupled_path import WorkLimit


def hull(values):return I(min(v.lo for v in values),max(v.hi for v in values))


def union(values):return V(hull([v.v for v in values]),hull([v.d for v in values]))


class PiecewiseHydraulics:
    def __init__(self,soil):
        if soil.identity()['provider']!='ORIGINAL_NATIVE_EQUIVALENT_FACTORED_RETENTION_FIT_V1':
            raise ValueError('Qualified factored native provider required')
        self.soil=soil;self.c=soil.coefficients();self.seam=1.05*self.c[8]
        self.theta_seam=soil.evaluate(self.seam)[0]
        self.eq=Equations(self.c,0.,0.,1.,.33)

    def inverse(self,theta,tick):
        c=self.c
        if not c[0]<theta<c[1]:raise WorkLimit('Selected inverse excludes saturation')
        if theta<=self.theta_seam:
            h=-((c[24]/((theta-c[0])*c[27]))**(1/c[6])-1)**(1/c[5])/c[3]
            h=min(self.seam,h)
        else:
            delta=theta-c[1];denominator=c[41]-c[40]*delta
            if denominator<=0:raise WorkLimit('Rational inverse denominator')
            h=max(self.seam,min(0.,delta/denominator))
        tick();check,k,_=self.soil.evaluate(h)
        if abs(check-theta)>2e-14:raise WorkLimit('Piecewise inverse/native agreement')
        return h,k

    def inverse_dual(self,theta,tick=None):
        c=self.c;parts=[];cut=decimal(self.theta_seam)
        if theta.v.lo<=decimal(c[0]) or theta.v.hi>=decimal(c[1]):raise WorkLimit('Piecewise inverse domain')
        if theta.v.lo<cut:
            if tick is not None:tick()
            th=V(I(theta.v.lo,min(theta.v.hi,cut)),theta.d)
            h=-((c[24]/((th-c[0])*c[27]))**decimal(1/c[6])-1)**decimal(1/c[5])/c[3]
            parts.append(h)
        if theta.v.hi>=cut:
            if tick is not None:tick()
            th=V(I(max(theta.v.lo,cut),theta.v.hi),theta.d);delta=th-c[1]
            denominator=c[41]-c[40]*delta
            if denominator.v.lo<=0:raise WorkLimit('Rational dual inverse denominator')
            # Use the simplified positive derivative; generic quotient AD on
            # a wide box loses the repeated-delta cancellation ab-a*d+a*d=ab.
            low=I(delta.v.lo)/(I(c[41])-c[40]*I(delta.v.lo))
            high=I(delta.v.hi)/(I(c[41])-c[40]*I(delta.v.hi))
            parts.append(V(I(low.lo,high.hi),I(c[41])/(denominator.v**2)*theta.d))
        return union(parts)

    def curves(self,h,tick=None):
        if h.v.hi>=0:raise WorkLimit('Piecewise curves exclude saturated phase')
        a,b=h.v.lo,h.v.hi;seams=[a]+[decimal(x) for x in (self.seam,self.c[8]) if a<decimal(x)<b]+[b]
        parts=[]
        for lo,hi in zip(seams,seams[1:]):
            if tick is not None:tick()
            midpoint=(lo+hi)/2
            region='DRY' if midpoint<decimal(self.seam) else ('POLYNOMIAL' if midpoint<decimal(self.c[8]) else 'WET')
            local=V(I(lo,hi),h.d);theta,k=self.eq.curves(local,region)
            if region!='DRY':
                denominator=1+I(self.c[40])*local.v
                if denominator.lo<=0:raise WorkLimit('Rational retention denominator')
                low=I(self.c[1])+I(self.c[41])*I(lo)/(1+I(self.c[40])*I(lo))
                high=I(self.c[1])+I(self.c[41])*I(hi)/(1+I(self.c[40])*I(hi))
                theta=V(I(low.lo,high.hi),I(self.c[41])/(denominator**2)*h.d)
            parts.append((theta,k))
        return tuple(union([p[i] for p in parts]) for i in (0,1))
