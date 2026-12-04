"""Independent original pooled-column reference, selectable actual source node.

Actual forward theta, original column stocks and local capacity/void history;
physical-height tanh-sinh integration and analytic age primitives. No reversal
transform, clipped-root chart, power series or native process calls.
"""
import time
import mpmath as mp
from audit_science03_pooled_reference import Oracle

class OriginalNodeOracle(Oracle):
    def __init__(self,text,node,matrix_volume):
        super().__init__(text);self.node=node-1;self.cfg[-1]=mp.mpf(matrix_volume)
        assert self.node in (0,1)

    def point(self,d,z,q):
        ts,tr,sm,alpha,H,diam,p1,p2,M=self.cfg
        total=mp.mpf(0);last=None;birth=mp.mpf(0);events=0
        for group in self.groups:
            self.work+=1
            assert self.work<=20000 and time.monotonic()-self.started<20
            f=group[self.node];span=f['t1']-f['t0']
            if q<=f['t0']:break
            end=min(mp.mpf(1),(q-f['t0'])/span)
            W0=sum(g['w0'][d] for g in group);W1=sum(g['w1'][d] for g in group)
            below0=sum(g['c0'][d] for g in group[self.node+1:]);below1=sum(g['c1'][d] for g in group[self.node+1:])
            g0=W0-below0-z/H*f['c0'][d]
            slope=(W1-W0)-(below1-below0)-z/H*(f['c1'][d]-f['c0'][d]);gend=g0+slope*end
            if max(g0,gend)<=0:continue
            a=mp.mpf(0) if g0>0 else -g0/slope;b=end if gend>0 else -g0/slope
            if b<=a:continue
            start=f['t0']+span*a;stop=f['t0']+span*b
            if last is None or start!=last:
                birth=start;theta=f['th0']+a*(f['th1']-f['th0'])
                S=sm*((ts-theta)/(ts-tr))**alpha;events+=1
            last=stop
            V0=sum(f['c0']);V1=sum(f['c1']);dv=(V1-V0)/span
            A=1-(V0+dv*(birth-f['t0']))/H;B=-dv/H;assert A>0
            def primitive(u):
                if B==0:return mp.sqrt(A)*u
                root=mp.sqrt(max(mp.mpf(0),A+B*u*u))
                if B>0:return (u*root+A/mp.sqrt(B)*mp.asinh(u*mp.sqrt(B/A)))/2
                return (u*root+A/mp.sqrt(-B)*mp.asin(u*mp.sqrt(-B/A)))/2
            total+=S*4*(p1,p2)[d]/diam*H/M*(primitive(mp.sqrt(stop-birth))-primitive(mp.sqrt(start-birth)))
        active=False
        for group in self.groups:
            f=group[self.node]
            if not f['t0']<=q<=f['t1']:continue
            u=(q-f['t0'])/(f['t1']-f['t0']);C=(1-u)*f['c0'][d]+u*f['c1'][d]
            W=sum((1-u)*g['w0'][d]+u*g['w1'][d] for g in group)
            below=sum((1-u)*g['c0'][d]+u*g['c1'][d] for g in group[self.node+1:])
            active=W-below-z/H*C>0;break
        return total,birth,events,active

    def full(self,q):
        H=self.cfg[4];total=mp.mpf(0);estimate=mp.mpf(0)
        for d in range(2):
            knots={mp.mpf(0),H}
            for group in self.groups:
                f=group[self.node]
                if f['t0']>=q:break
                for u in (mp.mpf(0),min(mp.mpf(1),(q-f['t0'])/(f['t1']-f['t0']))):
                    C=(1-u)*f['c0'][d]+u*f['c1'][d]
                    W=sum((1-u)*g['w0'][d]+u*g['w1'][d] for g in group)
                    below=sum((1-u)*g['c0'][d]+u*g['c1'][d] for g in group[self.node+1:])
                    knots.add(H*min(mp.mpf(1),max(mp.mpf(0),(W-below)/C)))
            for a,b in zip(sorted(knots),sorted(knots)[1:]):
                value,error=mp.quad(lambda z:self.point(d,z,q)[0],[a,b],method='tanh-sinh',error=True,maxdegree=6)
                total+=value/H;estimate+=error/H
        return total,estimate
