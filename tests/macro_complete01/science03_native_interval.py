"""Outward Decimal enclosures of declared real-valued native-coefficient equations.

This does not certify IEEE/libm implementation error or the original full operator.
"""
from decimal import Decimal as D,getcontext

getcontext().prec=60


def decimal(x):
    return D.from_float(x) if isinstance(x,float) else D(x)


class I:
    def __init__(self,lo,hi=None):
        self.lo=decimal(lo);self.hi=self.lo if hi is None else decimal(hi)
        if self.lo>self.hi:raise ValueError('Interval order')

    @staticmethod
    def out(lo,hi):return I(lo.next_minus(),hi.next_plus())
    def __add__(self,other):
        b=interval(other);return I.out(self.lo+b.lo,self.hi+b.hi)
    __radd__=__add__
    def __neg__(self):return I(self.hi.copy_negate(),self.lo.copy_negate())
    def __sub__(self,other):return self+-interval(other)
    def __rsub__(self,other):return interval(other)+-self
    def __mul__(self,other):
        b=interval(other);v=[a*c for a in (self.lo,self.hi) for c in (b.lo,b.hi)]
        return I.out(min(v),max(v))
    __rmul__=__mul__
    def __truediv__(self,other):
        b=interval(other)
        if b.lo<=0<=b.hi:raise ValueError('Interval zero denominator')
        return self*I.out(1/b.hi,1/b.lo)
    def __rtruediv__(self,other):return interval(other)/self
    def __pow__(self,power):
        p=decimal(power)
        if p==0:return I(1)
        if self.lo<0 or (self.lo==0 and p<0):raise ValueError('Interval power domain')
        if self.hi==0:return I(0)
        if self.lo==0:
            upper=(I(self.hi).log()*p).exp().hi
            return I(0,upper)
        return (self.log()*p).exp()
    def log(self):
        if self.lo<=0:raise ValueError('Interval log domain')
        return I.out(self.lo.ln(),self.hi.ln())
    def exp(self):return I(max(D(0),self.lo.exp().next_minus()),self.hi.exp().next_plus())
    def hull(self,other):
        b=interval(other);return I(min(self.lo,b.lo),max(self.hi,b.hi))
    def record(self):return [str(self.lo),str(self.hi)]


def interval(x):return x if isinstance(x,I) else I(x)


def nonnegative(x):
    value=interval(x)
    return I(max(D(0),value.lo),max(D(0),value.hi))


class V:
    def __init__(self,value,derivative=0):self.v=interval(value);self.d=interval(derivative)
    def __add__(self,other):
        b=variable(other);return V(self.v+b.v,self.d+b.d)
    __radd__=__add__
    def __neg__(self):return V(-self.v,-self.d)
    def __sub__(self,other):return self+-variable(other)
    def __rsub__(self,other):return variable(other)+-self
    def __mul__(self,other):
        b=variable(other);return V(self.v*b.v,self.d*b.v+self.v*b.d)
    __rmul__=__mul__
    def __truediv__(self,other):
        b=variable(other);return V(self.v/b.v,(self.d*b.v-self.v*b.d)/(b.v*b.v))
    def __rtruediv__(self,other):return variable(other)/self
    def __pow__(self,power):
        p=decimal(power);value=self.v**p
        derivative=I(0) if self.d.lo==self.d.hi==0 else p*(self.v**(p-1))*self.d
        return V(value,derivative)
    def cap(self,upper):
        cap=decimal(upper)
        if self.v.hi<=cap:return self
        if self.v.lo>=cap:return V(cap)
        return V(I(self.v.lo,cap),self.d.hull(0))


def variable(x):return x if isinstance(x,V) else V(x)


class Equations:
    def __init__(self,coefficients,old_matrix,old_level,dt,parallel,
                 area=.2,inflow=.05,vertical=.001,boundary_head=.5,geometry=.0001,depth=1.,sorption=None):
        self.c=tuple(decimal(x) for x in coefficients)
        if not (len(self.c)==42 and self.c[24]>0 and self.c[41]>0 and self.c[3]>0
                and self.c[5]>1 and self.c[6]>0 and 0<self.c[27]<=1):
            raise ValueError('Unsupported native coefficient monotonic retention')
        self.old_matrix=decimal(old_matrix);self.old_level=decimal(old_level);self.dt=decimal(dt)
        self.parallel=decimal(parallel);self.area=decimal(area);self.inflow=decimal(inflow)
        self.vertical=decimal(vertical);self.boundary_head=decimal(boundary_head)
        self.geometry=decimal(geometry);self.depth=decimal(depth)
        self.sorption=sorption

    def sorption_bounds(self,theta,level):
        data=self.sorption;p=data['parameters'];alpha=decimal(p['alpha'])
        gamma=decimal(p['wall_to_matrix']);smax=decimal(p['smax']);L=decimal(p['depth'])
        if smax==0:return I(0)
        deficit=(I(decimal(p['theta_s']))-theta.v)/self.c[24]
        deficit=I(max(D(0),deficit.lo),max(D(0),deficit.hi))
        end=decimal(data['end']);initial_age=decimal(data['initial_age'])
        age=(I(initial_age)+end)**D('.5')
        prefactor=I(L)*gamma*smax
        reference=I(gamma)*decimal(data['initial_s0'])*age/self.c[24]
        rate=prefactor*(nonnegative(deficit+reference)**alpha)/(2*age)
        z0=decimal(data['initial_level'])
        old_width=I(min(max(D(0),level.lo),z0),min(max(D(0),level.hi),z0))
        amount=rate*old_width
        # A previous cohort's full contribution safely bounds any clipped prefix.
        for item in data['cohorts']:
            begin,finish,speed,s0=map(decimal,item)
            u0=(I(end)-finish)**D('.5');u1=(I(end)-begin)**D('.5')
            span=u1-u0
            g1=prefactor*((deficit+I(gamma)*s0*u1/self.c[24])**alpha)
            upper=(speed*span*g1).hi
            amount=amount+I(0,upper)
        difference=level-self.old_level
        new_width=I(max(D(0),difference.lo),max(D(0),difference.hi))
        s0=nonnegative(smax*(deficit**alpha));span=I(self.dt)**D('.5')
        g0=prefactor*(deficit**alpha)
        g1=prefactor*(nonnegative(deficit+gamma*s0*span/self.c[24])**alpha)
        contribution=new_width/self.dt*I((span*g0).lo,(span*g1).hi)
        return amount+contribution

    def curves(self,h,region):
        c=self.c;r,s,ks,alpha,lam,n,m=c[:7];senpr=c[27]
        if region=='DRY':theta=r+c[24]/((1+(-alpha*h)**n)**m*senpr)
        else:theta=s+c[41]*h/(1+c[40]*h)
        if region=='WET':conductivity=V(ks)
        else:
            se=((1+(-alpha*h)**n)**(-m))/senpr
            term1=(1-(se*senpr)**c[31])**m
            term2=(1-V(senpr)**c[31])**m
            conductivity=(ks*(se**lam)*((1-term1)/(1-term2))**2).cap(ks)
        return theta,conductivity

    def evaluate(self,box,region,derivative=False):
        h=V(box,1 if derivative else 0)
        theta,k=self.curves(h,region)
        deficit=(self.c[1]-theta)/self.c[24]
        if deficit.v.lo<0:
            if derivative:raise ValueError('Derivative unresolved at saturation')
            deficit=V(I(0,max(D(0),deficit.v.hi)))
        factor=1-(V(1)-self.parallel)*(deficit**D('.5'))
        level=self.old_level+(self.old_matrix-self.depth*theta+self.dt*(self.inflow+self.vertical*(self.boundary_head-h)))/self.area
        if level.v.hi<0:return None,level.v
        physical=level
        if level.v.lo<0:
            if derivative:raise ValueError('Derivative box crosses stock constraint')
            physical=V(I(0,level.v.hi))
        effective=self.geometry*k*factor
        gradient=physical*physical/2-h*physical
        flux=effective*gradient
        if self.sorption is not None:
            phi=self.sorption_bounds(theta,physical.v)
            flux_value=I(max(phi.lo,flux.v.lo),phi.hi+flux.v.hi)
            residual_value=(self.old_matrix-self.depth*theta.v)/self.dt+self.vertical*(self.boundary_head-h.v)+flux_value
            if derivative:
                # All Phi, shrinking-domain, and gradient contributions are nonpositive
                # as h grows. Only the effective Darcy coefficient can increase J.
                bound=-self.depth*theta.d/self.dt-self.vertical+I(0,max(D(0),effective.d.hi))*I(0,gradient.v.hi)
                return V(residual_value,I('-Infinity',bound.hi)),level.v
            return V(residual_value),level.v
        residual=(self.old_matrix-self.depth*theta)/self.dt+self.vertical*(self.boundary_head-h)+flux
        return residual,level.v

    def certify(self,old_head,budget=256):
        # Original selected input has entry=-10; do not silently generalize seams.
        entry=self.c[8];wet_start=decimal(1.05)*entry
        # Source multiplication here is binary64 h105=1.05d0*h_enpr.
        wet_start=decimal(float(1.05)*float(entry))
        old=decimal(old_head)
        if not(old<0 and wet_start<entry<0):raise ValueError('Certificate head box/seams')
        seams=[old]+[x for x in (wet_start,entry) if old<x<0]+[D(0)]
        pending=[(a,b,'DRY' if a<wet_start else ('POLYNOMIAL' if a<entry else 'WET'))
                 for a,b in zip(seams,seams[1:])]
        audit=[];roots=[];used=0
        reserve=1 if budget>=3 else 0
        def union_proof(stage):
            nonlocal used,pending
            if not pending or used>=budget or roots or len({c for _,_,c in pending})!=1:return False
            region=pending[0][2];lo=min(a for a,_,_ in pending);hi=max(b for _,b,_ in pending)
            leaves=[x for x in audit if x['region']==region and x['decision']=='RESIDUAL_EXCLUDED']
            left=[x for x in leaves if decimal(x['head'][1])<=lo]
            right=[x for x in leaves if decimal(x['head'][0])>=hi]
            if left:lo=decimal(max(left,key=lambda x:decimal(x['head'][1]))['head'][0])
            if right:hi=decimal(min(right,key=lambda x:decimal(x['head'][0]))['head'][1])
            used+=1
            item=dict(head=[str(lo),str(hi)],region=region,decision='UNION_UNRESOLVED',search_stage=stage)
            try:
                result,level=self.evaluate(I(lo,hi),region,derivative=True)
                left_value,_=self.evaluate(I(lo),region);right_value,_=self.evaluate(I(hi),region)
                if level.lo>0 and result.d.hi<0 and left_value.v.lo>0 and right_value.v.hi<0:
                    item.update(decision='ONE_ROOT_IVT_MONOTONE_UNION',residual=result.v.record(),level=level.record(),
                                derivative=result.d.record(),left_residual=left_value.v.record(),right_residual=right_value.v.record(),
                                covered_unresolved_boxes=len(pending))
                    roots.append(item);pending=[]
            except ValueError:
                pass
            audit.append(item)
            return not pending
        while pending and used<budget-reserve:
            if used in (16,64) and union_proof('EARLY'):break
            if used>=budget-reserve:break
            lo,hi,region=pending.pop();used+=1
            box=I(lo,hi);result,level=self.evaluate(box,region)
            item=dict(head=[str(lo),str(hi)],region=region,level=level.record())
            if result is None:
                item['decision']='NO_PHYSICAL_STOCK';audit.append(item);continue
            item['residual']=result.v.record()
            if result.v.lo>0 or result.v.hi<0:
                item['decision']='RESIDUAL_EXCLUDED';audit.append(item);continue
            try:
                derivative,_=self.evaluate(box,region,derivative=True)
                left,_=self.evaluate(I(lo),region);right,_=self.evaluate(I(hi),region)
                descending=derivative.d.hi<0 and left.v.lo>0 and right.v.hi<0
                ascending=derivative.d.lo>0 and left.v.hi<0 and right.v.lo>0
            except ValueError:
                descending=ascending=False
            if descending or ascending:
                item.update(decision='ONE_ROOT_IVT_MONOTONE',derivative=derivative.d.record(),
                            left_residual=left.v.record(),right_residual=right.v.record())
                roots.append(item);audit.append(item);continue
            mid=(lo+hi)/2
            if mid==lo or mid==hi:
                pending.append((lo,hi,region));break
            item['decision']='SUBDIVIDED';audit.append(item)
            pending.extend([(lo,mid,region),(mid,hi,region)])
        # Value bounds on max(Phi,Darcy) may have irreducible width at a point.
        # A binary split can cut that uncertainty band in two, while its union
        # still has strict endpoint signs and a negative derivative bound.
        # Spend one RESERVED box evaluation on that union; never increase budget.
        union_proof('RESERVED_FINAL')
        status='UNKNOWN' if pending else ('EXACTLY_ONE_ROOT' if len(roots)==1 else 'ROOT_COUNT_'+str(len(roots)))
        return dict(status=status,boxes_used=used,budget=budget,roots=roots,audit=audit,
                    unresolved=[dict(head=[str(a),str(b)],region=c) for a,b,c in pending],
                    floating_native_global_proof=False)
