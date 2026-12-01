"""Complete new-wall age partition with bounded unresolved-root flux error.

Every age is covered. Root count is not assumed; a tiny unresolved contact box
may be dropped only with an explicit positive-part integral error bound.
"""
import math
from science03_fill_young_cut import YoungCutProbe
from science03_birth_curve_oracle import BirthOracle
from science03_split_time_water import Centered12Sources
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit


class CompactFutureOracle(BirthOracle):
    completed_type=Centered12Sources


class PartitionProbe(YoungCutProbe):
    oracle_type=CompactFutureOracle

    def theory_bound(self,tau,f):
        f=f if isinstance(f,I) else I(f);key=(tau,f.lo,f.hi)
        if not hasattr(self,'theory_bounds'):self.theory_bounds={}
        if key not in self.theory_bounds:
            if f.lo<0 or f.hi>1:raise WorkLimit('Fill reference fraction outside original path')
            time=I(self.old.time)+I(tau)*f
            time=I(max(decimal(self.old.time),time.lo),min(decimal(self.oracle.future_end),time.hi))
            value=self.oracle.completed.enclosure(self.o,self.old.history,time,self.tick)
            q=self.geometry(tau)
            if f.hi>0:
                for node,w in self.o.nodes:
                    self.tick();v=I((node+1)/2)
                    deficit=I(self.d0)*(1-f*(1-v*v))
                    S0=I(self.o.seed.smax)*(deficit/self.o.seed.range)**decimal(self.o.seed.alpha)
                    value+=I(w)*v*v*self.o.gamma/.95*q*(I(tau)**D('.5'))*(f**D('1.5'))*S0
            self.theory_bounds[key]=value
        return self.theory_bounds[key]

    def completed_derivative_lower(self,tau):
        if not hasattr(self,'derivative_lower'):self.derivative_lower={}
        if tau not in self.derivative_lower:
            result=I(0)
            for point in self.oracle.completed.points:
                self.tick();age=I(point['age'])
                age+=I(self.old.time)-(self.old.history.anchor.time if point['kind']=='prefix' else point['end'])
                coefficient=I(point['dx'])*self.o.gamma*point['S0']/.95
                result+=coefficient/(2*((age+tau)**D('.5')))
            self.derivative_lower[tau]=result
        return self.derivative_lower[tau]

    def partition_new(self,tau,f,h,E,T,q,L,rate_tolerance=1e-14):
        o=self.o;d=self.d0*(1-f);speed=q/tau
        physical_maximum=(I(tau)*I(f))**D('.5')
        maximum=math.nextafter(float(physical_maximum.lo),-math.inf)
        upper_maximum=math.nextafter(float(physical_maximum.hi),math.inf)
        C=I(o.gamma)*o.seed.smax/(2*(I(o.seed.range)**decimal(o.seed.alpha)))
        Lmin=self.completed_derivative_lower(tau);Tbound=self.theory_bound(tau,I(f))
        known_L=I(Lmin.lo,L.hi);bounds_cache={};point_cache={}
        def gap_bounds(left,right,actual):
            u=I(left,right);age=I(0) if right==0 else u*u
            age=I(max(D(0),age.lo),max(D(0),age.hi))
            basic=I(d)+known_L*age
            if not actual:return basic
            if right==0:return I(d)
            birth=I(f)-age/tau;birth=I(max(D(0),birth.lo),min(decimal(f),birth.hi))
            lo=self.theory_bound(tau,I(birth.lo));hi=self.theory_bound(tau,I(birth.hi))
            exact=I(d)+Tbound-I(lo.lo,hi.hi)
            return I(max(basic.lo,exact.lo),min(basic.hi,exact.hi))
        def gbound(left,right,actual=False):
            key=(left,right,actual)
            if key not in bounds_cache:
                self.tick();u=I(left,right);gap=gap_bounds(left,right,actual)
                bounds_cache[key]=C*(gap**decimal(o.seed.alpha))-u*E*(-h+speed*u*u)
            return bounds_cache[key]
        def point(u):
            if u not in point_cache:point_cache[u]=gbound(u,u,True)
            return point_cache[u]
        queue=[(0.,maximum)];segments=[];visited=0
        tail_g=gbound(maximum,upper_maximum)
        tail_error=2*I(speed)*I(upper_maximum-maximum)*max(abs(tail_g.lo),abs(tail_g.hi))
        root_error=tail_error.hi
        def append(left,right,kind,proof):
            if left<right:segments.append(dict(left=left,right=right,kind=kind,proof=proof))
        while queue:
            left,right=queue.pop();visited+=1
            if visited>256:raise WorkLimit('New contact partition box cap')
            bound=gbound(left,right)
            if bound.lo>0:append(left,right,'PHI',dict(g=bound.record()));continue
            if bound.hi<0:append(left,right,'DARCY',dict(g=bound.record()));continue
            bound=gbound(left,right,True)
            if bound.lo>0:append(left,right,'PHI',dict(g=bound.record()));continue
            if bound.hi<0:append(left,right,'DARCY',dict(g=bound.record()));continue
            error=2*I(speed)*I(right-left)*max(abs(bound.lo),abs(bound.hi))
            if error.hi<=decimal(rate_tolerance)/16:
                root_error+=error.hi;append(left,right,'BOUNDED_CONTACT',dict(g=bound.record(),rate_error_upper=str(error.hi)));continue
            gap=gap_bounds(left,right,False)
            derivative=2*I(left,right)*C*o.seed.alpha*(gap**decimal(o.seed.alpha-1))*known_L-E*(-h+3*speed*I(left,right)**2)
            fl=point(left);fr=point(right)
            if derivative.hi<0 or derivative.lo>0:
                if fl.lo>0 and fr.lo>0:append(left,right,'PHI',dict(monotone_derivative=derivative.record()));continue
                if fl.hi<0 and fr.hi<0:append(left,right,'DARCY',dict(monotone_derivative=derivative.record()));continue
                opposite=(fl.lo>0 and fr.hi<0) or (fl.hi<0 and fr.lo>0)
                if opposite:
                    mid=(left+right)/2;newton=I(mid)-point(mid)/derivative
                    lo=max(left,math.nextafter(float(newton.lo),-math.inf))
                    hi=min(right,math.nextafter(float(newton.hi),math.inf))
                    if lo<hi and hi-lo<.75*(right-left):
                        decreasing=derivative.hi<0
                        append(left,lo,'PHI' if decreasing else 'DARCY',dict(monotone_root_bracket=True))
                        append(hi,right,'DARCY' if decreasing else 'PHI',dict(monotone_root_bracket=True))
                        queue.append((lo,hi));continue
            mid=(left+right)/2
            if mid in (left,right):raise WorkLimit('New contact partition floating resolution')
            queue.extend(((mid,right),(left,mid)))
        segments.sort(key=lambda s:s['left'])
        assert segments[0]['left']==0 and segments[-1]['right']==maximum
        assert all(a['right']==b['left'] for a,b in zip(segments,segments[1:]))
        if root_error>decimal(rate_tolerance):raise WorkLimit('New contact partition error quota')
        # Merge equal proven branches, retaining every bounded contact box.
        merged=[]
        for item in segments:
            if merged and item['kind'] in ('PHI','DARCY') and merged[-1]['kind']==item['kind'] and merged[-1]['right']==item['left']:
                merged[-1]['right']=item['right']
            else:merged.append(dict(item))
        amount=0.
        for segment in merged:
            if segment['kind']!='PHI':continue
            left,right=segment['left'],segment['right']
            for node,w in self.new_nodes:
                self.tick();u=(left+right)/2+(right-left)*node/2
                gap=d+T-self.theory(tau,f-u*u/tau)
                g=o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/2-u*E*(-h+speed*u*u)
                amount+=(right-left)*w*speed*max(g,0.)
        return amount,dict(mode='COMPLETE_NEW_AGE_PARTITION',boxes=visited,segments=merged,
            rate_contact_error_upper=str(root_error),maximum_duration_inventory_contact_error_upper=str((I(root_error)*self.maximum).hi),
            physical_sqrt_age_endpoint=physical_maximum.record(),directed_tail_rate_error_upper=str(tail_error.hi),
            completed_clock_derivative_lower=Lmin.record(),clock_derivative_upper=L.record(),
            scope='Entire age support covered with frozen-real value/derivative bounds. Bounded root boxes omitted within declared rate quota. Phi quadrature and IEEE error remain separate gates.')

    def new_excess(self,tau,f,h,E,T,q,L):
        d=self.d0*(1-f);elapsed=tau*f;o=self.o
        A=I(o.gamma)*o.seed.smax*(I(d)/o.seed.range)**decimal(o.seed.alpha)/2
        B=I(o.gamma)*o.seed.smax*(L/o.seed.range)**decimal(o.seed.alpha)/2
        floor=I(E)*(-h)-B*I(elapsed)**decimal(o.seed.alpha-.5)
        if floor.lo>0:
            upper=min(math.sqrt(elapsed),math.nextafter(float((A/floor).hi),math.inf))
            derivative=I(upper)*o.gamma*o.seed.smax*o.seed.alpha/o.seed.range*(I(d)/o.seed.range)**decimal(o.seed.alpha-1)*L-I(E)*(-h)
            if derivative.hi<0:return super().new_excess(tau,f,h,E,T,q,L)
        return self.partition_new(tau,f,h,E,T,q,L)
