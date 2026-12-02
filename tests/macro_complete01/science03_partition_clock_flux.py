"""Complete real-coefficient age partition instead of the general root scan.

Each accepted interval has a strict sign or a strict one-sided derivative and
opposite endpoint signs. The caller's source and global box counters remain
binding. No root-count hypothesis or precomputed query results are used.
"""
import bisect
import math
from audit_science03_active_reference_error import gauss
from science03_fast_clock_flux import FastClockFlux
from science03_native_interval import I,D,decimal
from science03_flux_kink_control import ridders
from science03_coupled_path import WorkLimit


class PartitionClockFlux(FastClockFlux):
    def __init__(self,*args):
        super().__init__(*args);self.interval_boxes=0;self.box_cap=256;self.primitive_bounds={}
        self.decimal_grid=[decimal(f) for f in self.profile.grid]

    def primitive_bound(self,label,z):
        key=(label,z)
        if key not in self.primitive_bounds:
            assert 0<=z<=1
            if z==0:return I(0)
            k=min(len(self.decimal_grid)-2,bisect.bisect_right(self.decimal_grid,z)-1)
            self.probe.tick();self.probe.tick()
            self.primitive_bounds[key]=self.profile.prefix[label][k]+I(self.tau)*(I(z)-self.decimal_grid[k])*self.profile.coefficients[label][k]
        return self.primitive_bounds[key]

    def general_rate(self,s,label,orders):
        p=self.probe;o=self.o;f,h,E,measure=p.at_pressure(s);d=p.d0*(1-f);elapsed=I(self.tau)*f
        maximum=elapsed**D('.5');speed=self.q/self.tau;alpha=decimal(o.seed.alpha)
        C=I(o.gamma)*o.seed.smax/(2*I(o.seed.range)**alpha);cache={};segments=[];local_boxes=0
        def point(v):
            if v not in cache:
                p.tick();birth=I(f)*(1-I(v)*v);birth=I(max(D(0),birth.lo),min(decimal(f),birth.hi))
                if v==0:gap=I(d)
                else:
                    lower=self.primitive_bound(label,birth.lo);upper=self.primitive_bound(label,birth.hi)
                    gap=I(d)+self.primitive_bound(label,decimal(f))-I(lower.lo,upper.hi)
                Phi=C*gap**alpha;Darcy=maximum*v*E*(-h+I(self.q)*f*v*v)
                cache[v]=(gap,Phi,Darcy,Phi-Darcy)
            return cache[v]
        queue=[(0.,1.)]
        while queue:
            left,right=queue.pop();self.interval_boxes+=1;local_boxes+=1
            if self.interval_boxes>self.box_cap:raise WorkLimit('Complete new contact shared interval-box cap')
            gl,pl,dl,fl=point(left);gr,pr,dr,fr=point(right)
            bound=I(pl.lo,pr.hi)-I(dl.lo,dr.hi);kind=None;proof=dict(value=bound.record())
            if bound.lo>0:kind='PHI'
            elif bound.hi<0:kind='DARCY'
            else:
                p.tick();u=I(left,right);birth=I(f)*(1-u*u)
                birth=I(max(D(0),birth.lo),min(decimal(f),birth.hi))
                first=max(0,bisect.bisect_right(self.decimal_grid,birth.lo)-1)
                last=min(len(self.decimal_grid)-2,bisect.bisect_left(self.decimal_grid,birth.hi))
                values=[]
                for j in range(first,last+1):p.tick();values.append(self.profile.coefficients[label][j])
                L=I(min(values),max(values));gap=I(gl.lo,gr.hi)
                derivative=C*alpha*gap**(alpha-1)*2*elapsed*u*L-maximum*E*(-h+3*I(self.q)*f*u*u)
                proof['derivative']=derivative.record()
                proof['left_value']=fl.record();proof['right_value']=fr.record()
                if derivative.hi<0 or derivative.lo>0:
                    if fl.lo>0 and fr.lo>0:kind='PHI'
                    elif fl.hi<0 and fr.hi<0:kind='DARCY'
                    elif derivative.hi<0 and fl.lo>0 and fr.hi<0:kind='CROSSING_DOWN'
                    elif derivative.lo>0 and fl.hi<0 and fr.lo>0:kind='CROSSING_UP'
            if kind is not None:segments.append(dict(left=left,right=right,kind=kind,proof=proof));continue
            mid=(left+right)/2
            if mid==left or mid==right:raise WorkLimit('Complete new contact unresolved endpoint')
            queue.append((mid,right));queue.append((left,mid))
        segments.sort(key=lambda x:x['left']);end=0.;state='PHI';cuts=[0.,1.];roots=[];root_error=I(0)
        def numeric(v):
            value=point(v)[3];return float((value.lo+value.hi)/2)
        for segment in segments:
            assert segment['left']==end;end=segment['right'];kind=segment['kind']
            if kind.startswith('CROSSING_'):
                sign=1 if kind=='CROSSING_DOWN' else -1
                assert state==('PHI' if sign==1 else 'DARCY')
                root,_=ridders(lambda v:sign*numeric(v),segment['left'],segment['right'])
                cuts.append(root);g=point(root)[3]
                error=2*I(speed)*maximum*max(abs(g.lo),abs(g.hi))*(I(segment['right'])-segment['left'])
                root_error+=error
                roots.append(dict(position=root,kind=kind,rate_truncation_error_upper=str(error.hi)))
                state='DARCY' if sign==1 else 'PHI'
            else:assert state==kind
        assert end==1.
        cuts+= [math.sqrt(1-b/f) for b in self.profile.grid if 0<b<f]
        cuts=sorted(set(cuts));integrals={order:0. for order in orders};parts=[]
        for left,right in zip(cuts,cuts[1:]):
            value=point((left+right)/2)[3]
            if value.lo>0:kind='PHI'
            elif value.hi<0:kind='DARCY'
            else:raise WorkLimit('Complete contact quadrature sign unresolved')
            parts.append(dict(left=left,right=right,kind=kind))
            if kind=='PHI':
                for order in orders:
                    for node,w in gauss(order):
                        v=(left+right)/2+(right-left)*node/2
                        integrals[order]+=2*speed*float((maximum.lo+maximum.hi)/2)*(right-left)*w/2*max(numeric(v),0.)
        return integrals,dict(fraction=f,head=h,E=E,measure=measure,parts=parts,mode='COMPLETE_AGE_PARTITION',
            interval_boxes=local_boxes,segments=segments,roots=roots,rate_root_truncation_error_upper=str(root_error.hi),
            scope='Entire normalized physical age interval covered with strict outward sign/derivative bounds. Profile knots retained. Root truncation bounded separately; quadrature and IEEE gates remain distinct.')
