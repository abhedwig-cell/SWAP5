"""Validated real-equation first-saturation duration on the initial dry ray.

This is the end-rate quadrature of the existing material-wall operator, not
an inherited proof for arbitrary old cohorts, desaturation or a soil profile.
"""
from decimal import Decimal as D
import math
from science03_unified_contact import Path
from science03_common_contact import GAUSS
from science03_native_interval import I,decimal
from science03_coupled_path import WorkLimit


class SaturationRay:
    def __init__(self,model,tick=lambda:None):
        if model.temporal_rule!='end_rate' or model.lateral_basis!='intrinsic':raise ValueError('Selected end-rate intrinsic law')
        self.model=model;self.old=model.initial()
        if not math.isfinite(model.alpha) or model.alpha<=0:raise ValueError('Ray requires positive sorptivity exponent')
        if self.old.macro!=0 or self.old.cohorts or self.old.reference!=0:raise ValueError('Initial dry ray only')
        self.R=model.rate(0.,2.);self.V=model.vertical*.5
        if self.R<=0 or self.V<=0:raise ValueError('Selected positive constant forcing')
        self.D=.95*model.soil.theta_s-self.old.matrix
        self.P=self.R+self.V;self.C=.05
        W=.025;t=(self.D+W)/self.P
        path=Path(self.old,t,model.soil.theta_s,W,model.dynamic)
        if any(s.held or s.z1<s.z0 for s in path.segments):raise ValueError('Ray must recruit monotonically without holding')
        nodes=[];gamma=.4*math.sqrt(1-self.C)
        for profile in path.births(0.):
            cuts=sorted(set([profile.left,profile.right]+[x for x in path.levels if profile.left<x<profile.right]))
            for left,right in zip(cuts,cuts[1:]):
                # Normalize u=sqrt(t)*v before quadrature. All f, x/W,
                # and dx/W nodes are consequently independent of t and W.
                low=math.sqrt(max(0.,1-profile.fraction(right)))
                high=math.sqrt(max(0.,1-profile.fraction(left)));half=(high-low)/2
                for node,weight in GAUSS:
                    tick()
                    v=low+half*(1+node);f=1-v*v
                    f=min(profile.last,max(profile.first,f))
                    x=profile.extent(f)/W
                    dx=half*weight*2*v*profile.speed(f)*t/W
                    theta_b=profile.theta0+(profile.theta1-profile.theta0)*f
                    S0=model.smax*((model.soil.theta_s-theta_b)/model.range)**model.alpha
                    nodes.append(dict(f=f,x=x,weight=dx,v=v,S0=S0))
        self.K=sum(p['weight']*gamma*p['S0']/(2*p['v']) for p in nodes)/.95
        tick();E=(8*1.5/100)*model.soil.evaluate(0.)[1] if model.darcy else 0.
        for p in nodes:
            p['A']=p['weight']*gamma*model.smax*(self.K*(1-p['f'])/model.range)**model.alpha/(2*p['v'])
            p['B']=p['weight']*E*(1/self.C-p['x'])
            if not (all(math.isfinite(x) for x in p.values()) and p['A']>=0 and p['B']>=0 and 0<p['f']<1 and p['weight']>0):raise ValueError('Ray coefficient positivity')
        self.nodes=tuple(nodes)

    def residual(self,t):
        t=t if isinstance(t,I) else I(t)
        w=I(self.P)*t-self.D
        if w.lo<0:raise ValueError('Ray nonnegative water domain')
        alpha=decimal(self.model.alpha);q=I(0)
        first=w**(1+alpha)*t**((1+alpha)/2)
        second=t*w*w
        for p in self.nodes:
            a=I(p['A'])*first;b=I(p['B'])*second
            q+=I(max(a.lo,b.lo),max(a.hi,b.hi))
        return I(self.D)-I(self.V)*t-q

    def point(self,t):
        w=self.P*t-self.D;alpha=self.model.alpha
        amount=sum(max(p['A']*w**(1+alpha)*t**((1+alpha)/2),p['B']*t*w*w) for p in self.nodes)
        return self.D-self.V*t-amount,amount,self.K*w*math.sqrt(t)

    def certify(self,max_queries=256,tick=lambda:None):
        if type(max_queries) is not int or max_queries<1:raise ValueError('Ray work bound')
        used=0;trace=[]
        def evaluate(t):
            nonlocal used
            used+=1
            if used>max_queries:raise WorkLimit('Saturation ray interval work limit')
            tick()
            result=self.residual(t);trace.append(dict(time=str(t),residual=result.record()));return result
        # Strictly interior rational water bounds avoid outward arithmetic
        # straddling zero. This removes no potential root: the omitted end
        # slabs have the same proven monotonic sign as their interior edge.
        lower=(decimal(self.D)+D('0.0000000001'))/decimal(self.P)
        upper=(decimal(self.D)+decimal(self.C)-D('0.0000000001'))/decimal(self.P)
        fl=evaluate(lower);fh=evaluate(upper)
        if not (fl.lo>0 and fh.hi<0):raise WorkLimit('Saturation ray endpoints unresolved')
        for _ in range(128):
            mid=(lower+upper)/2;r=evaluate(mid)
            if r.lo>0:lower=mid
            elif r.hi<0:upper=mid
            else:
                # Interval uncertainty is not assigned a sign or accepted as
                # zero. Its sign brackets remain the certified enclosure.
                if upper-lower>D('1e-12'):raise WorkLimit('Saturation ray sign unresolved')
                break
            if upper-lower<=D('1e-15'):break
        else:raise WorkLimit('Saturation ray localization bound')
        return dict(status='EXACTLY_ONE_ROOT_REAL_FROZEN_QUADRATURE_INITIAL_DRY_RAY',
            time_bracket=[str(lower),str(upper)],water_domain=[0.,self.C],queries=used,query_cap=max_queries,
            endpoint_sign_trace=trace,strict_derivative_upper_bound=str(-decimal(self.V)),
            proof='W=P*t-D increases strictly. Every A*W^(1+alpha)*t^((1+alpha)/2) and B*t*W^2 is nondecreasing for A,B>=0 and alpha>0. Their pointwise max and positive sum are nondecreasing. F=D-V*t-sum(max(...)) therefore has Fprime<=-V<0 wherever differentiable and is globally strictly decreasing. Outward endpoint signs and continuity give exactly one root. The full omitted physical end slabs inherit the strict signs by monotonicity.',
            physical_path='theta(f)=theta0+(theta_s-theta0)*f, C(f) independent of duration, W(f)=f*Wend. Thus normalized material birth fractions and quadrature nodes are independent of duration. theta<theta_s for f<1, so this is the first saturation on that declared within-step path.',
            limitation='Frozen native coefficients and normalized positive quadrature define real equations. Not a formal IEEE/libm proof, continuous-time accuracy certificate, arbitrary-prefix first-event proof or full-profile root count.')
