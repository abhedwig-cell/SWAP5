"""Continuous old material coordinates with original nonlinear birth clocks."""
from science03_native_interval import I,decimal


class OldMaterial:
    def __init__(self,probe):
        self.probe=probe;old=probe.old
        self.cohorts=[('prefix',i,b) for i,b in enumerate(old.history.anchor.cohorts)]+[('future',i,b) for i,b in enumerate(old.history.future)]
        self.cache={}

    def endpoint(self,k,r):
        if (k,r) not in self.cache:
            p=self.probe;p.tick();kind,index,b=self.cohorts[k];u=I(r)
            if kind=='prefix':
                fraction=I(b.first)+(I(b.last)-b.first)*u
                born=I(b.begin)+(I(b.end)-b.begin)*fraction
                x=(I(b.w0)+b.dw*fraction)/(I(b.c0)+b.dc*fraction)
                reference=I(b.reference0)+(I(b.reference1)-b.reference0)*fraction
            else:
                born=I(b.begin)+(I(b.end)-b.begin)*u
                born=I(max(decimal(b.begin),born.lo),min(decimal(b.end),born.hi))
                x=I(b.left)+(I(b.right)-b.left)*u
                reference=p.oracle.curves[index].monotone_enclosure(born,p.tick)
            self.cache[k,r]=(born,x,reference)
        return self.cache[k,r]

    def enclosure(self,k,left,right):
        a,x,T0=self.endpoint(k,left);b,y,T1=self.endpoint(k,right)
        return I(a.lo,b.hi),I(x.lo,y.hi),I(T0.lo,T1.hi)
