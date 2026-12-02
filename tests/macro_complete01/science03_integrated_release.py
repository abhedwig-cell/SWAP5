"""Selected first integrated release after an explicit forcing event.

Original finite-source identity and max(Phi,Darcy) retained. This returns a
numerical candidate only; active native publication requires independent gates.
"""
import math
from audit_science03_active_reference_error import gauss
from science03_coupled_path import WorkLimit
from science03_native_interval import I,D,decimal


def root(function,lo,hi,tolerance):
    fl=function(lo);fh=function(hi)
    if not fl>0>fh:raise WorkLimit('Integrated release root bracket')
    for iteration in range(64):
        mid=(lo+hi)/2;fm=function(mid)
        if abs(fm)<=tolerance:return mid,iteration+1
        square=fm*fm-fl*fh
        if square<=0:raise WorkLimit('Integrated release root square')
        trial=mid+(mid-lo)*fm/math.sqrt(square)
        if not lo<trial<hi:raise WorkLimit('Integrated release root update')
        ft=function(trial)
        if abs(ft)<=tolerance:return trial,iteration+1
        if fm*ft<0:
            if mid<trial:lo,fl,hi,fh=mid,fm,trial,ft
            else:lo,fl,hi,fh=trial,ft,mid,fm
        elif fl*ft<0:hi,fh=trial,ft
        else:lo,fl=trial,ft
        if hi-lo<=8*math.ulp((lo+hi)/2):return (lo+hi)/2,iteration+1
    raise WorkLimit('Integrated release iteration cap')


class IntegratedRelease:
    def __init__(self,owner,old,end,tick,time_order=16,age_order=12):
        self.owner,self.old,self.tick=owner,old,tick
        owner.validate(old,tick)
        if not math.isfinite(end) or not old.time<end<=1.3:raise ValueError('Selected release time')
        self.end=end;self.tau=end-old.time;self.time_order=time_order;self.age_order=age_order
        self.c=owner.water.coefficients;self.a,self.ab=self.c[40:42]
        self.alpha=owner.reference.seed.alpha;self.smax=owner.reference.seed.smax
        self.normal=owner.reference.seed.range;self.gamma=owner.reference.gamma;self.E0=owner.E
        self.factor=owner.reference.seed.calibration['factor'];self.z0=old.macro/.05
        self.A=self.gamma*self.smax/self.normal**self.alpha;self.p=self.alpha+1.5
        self.moment=0.;self.source_moment=I(0)
        for node,w in owner.reference.nodes:
            tick();v=(node+1)/2
            self.moment+=w*v*v*(1-v*v)**self.alpha
            self.source_moment+=I(w)*I(v)**2*(1-I(v)**2)**decimal(self.alpha)
        self.proof=self.contract();self.evaluations=[];self.rate_queries=0;self.age_root_queries=0

    def contract(self):
        tick=self.tick;F=I(.95);C=I(.05);g=I(.001);bh=I(-.5);tau=I(self.tau)
        alpha=decimal(self.alpha);a=I(self.a);ab=I(self.ab);E0=I(self.E0);z0=I(self.z0)
        factor=I(self.factor);A=I(self.gamma)*self.smax/I(self.normal)**alpha
        if not D('.5')<alpha<1 or a.lo<=0 or ab.lo<=0:raise WorkLimit('Release constitutive domain')
        tick();sat_head=(g*bh+E0*z0*z0/2)/(g+E0*z0)
        if sat_head.hi>=0:raise WorkLimit('Saturated branch still admissible')
        upper=-tau*g*bh/F;lower=upper/8
        def H(d):return d/(ab+a*d)
        def q_upper(d):return (F*d+tau*(I(.05)+g*(bh+H(d))))/C
        qmax=q_upper(upper);qlow=(F*lower+tau*(I(.05)+g*bh))/C
        if qlow.lo<=0 or (z0+qmax).hi>=1 or H(upper).hi>=10:raise WorkLimit('Release growing rational/Ksat domain')
        def K(d,q):return A/F*q*tau**D('.5')*d**alpha*self.source_moment
        Kmax=K(upper,qmax);kmax=(1-factor)*(upper/self.normal)**alpha;Emin=E0*(1-kmax)
        if Emin.lo<=0:raise WorkLimit('Release positive Darcy multiplier')
        smallq=q_upper(lower);smallK=K(lower,smallq);smallz=z0+smallq
        tick();early=F*lower+tau*g*(bh+H(lower))+tau*E0*(smallz**2/2+H(lower)*smallz)
        early+=A*z0*tau**D('.5')*(lower+smallK)**alpha/(2*(alpha+D('.5')))
        early+=A*smallq*tau**D('.5')*(lower+smallK)**alpha/(alpha+D('1.5'))
        tick();Gmax=(z0+qmax)**2/2+H(upper)*(z0+qmax)
        slope=F-tau*E0*alpha*(1-factor)/I(self.normal)**alpha*lower**(alpha-1)*Gmax/(alpha+1)
        tick();margin=tau**D('.5')*Emin*lower/(ab+a*upper)-A*alpha*Kmax*I(self.p)*lower**(alpha-1)
        tick();time_slope=I(alpha-D('1.5'))+alpha*(I(self.p)-1)*Kmax/lower+alpha*kmax/(1-kmax)+a*upper/ab
        phi_max=A*(upper+Kmax)**alpha/(2*tau**D('.5'))
        deep=Emin*z0-phi_max;top=Emin*(qlow+H(lower))-phi_max
        if early.hi>=0 or slope.lo<=0 or margin.lo<=0 or time_slope.hi>=0 or deep.lo<=0 or top.lo<=0:
            raise WorkLimit('Complete integrated release/contact contract unresolved')
        self.lower,self.upper=float(lower.lo),float(upper.hi)
        return dict(saturated_head=sat_head.record(),domain=[str(lower.lo),str(upper.hi)],
            early_residual_upper=str(early.hi),residual_derivative_lower=str(slope.lo),
            scaled_young_derivative_margin=margin.record(),outer_log_ratio_derivative_upper=str(time_slope.hi),
            old_deep_margin=deep.record(),old_top_final_margin=top.record(),
            scope='Outward frozen-real continuum contract; IEEE/libm/quadrature error separate')

    def moment_integral(self,d,s):
        # Alternating geometric expansion, r<.1. The next term bounds the
        # absolute remainder for every positive exponent used here.
        r=self.a*d/self.ab
        if not 0<r<.1:raise WorkLimit('Release analytic rational moment domain')
        total=0.;term=1.
        for k in range(8):
            self.tick();total+=term/(s+k+1);term*=-r
        return total/self.ab,abs(term/(s+9)/self.ab)

    def basis(self,d,geometry_width=None):
        K1,e1=self.moment_integral(d,1.);K2,e2=self.moment_integral(d,2.)
        K1a,e1a=self.moment_integral(d,self.alpha+1);K2a,e2a=self.moment_integral(d,self.alpha+2)
        Bbar=.001*(-.5+d*K1);q=(.95*d+self.tau*(.05+Bbar))/.05
        stock_width=q
        if geometry_width is not None:q=geometry_width
        k=(1-self.factor)*(d/self.normal)**self.alpha
        Z=self.z0
        polynomial=Z*Z/2+Z*q/2+q*q/6
        polynomial-=k*(Z*Z/(2*(self.alpha+1))+Z*q/(self.alpha+2)+q*q/(2*(self.alpha+3)))
        pressure=d*(Z*(K1-k*K1a)+q*(K2-k*K2a))
        Jd=self.tau*self.E0*(polynomial+pressure)
        error=self.tau*self.E0*d*(Z*(e1+k*e1a)+abs(q)*(e2+k*e2a))
        K=self.A/.95*q*math.sqrt(self.tau)*d**self.alpha*self.moment
        return dict(d=d,Bbar=Bbar,q=q,stock_width=stock_width,k=k,K=K,Jd=Jd,analytic_moment_error_upper=error,
            boundary_moment_error_upper=self.tau*.001*d*e1)

    def log_top_ratio(self,b,f):
        self.tick();d,q,k,K=(b[x] for x in ('d','q','k','K'))
        return math.log(self.A/(2*math.sqrt(self.tau)))+(self.alpha-1.5)*math.log(f)+self.alpha*math.log(d+K*f**(self.p-1))-math.log(self.E0*(1-k*f**self.alpha))-math.log(q+d/(self.ab+self.a*d*f))

    def rate(self,b,f):
        self.tick();self.rate_queries+=1
        d,q,k,K=(b[x] for x in ('d','q','k','K'));H=d*f/(self.ab+self.a*d*f)
        E=self.E0*(1-k*f**self.alpha)
        Phi=self.A*(d*f+K*f**self.p)**self.alpha/(2*math.sqrt(self.tau*f))
        excess_top=Phi-E*(q*f+H);width=min(self.z0,max(0.,excess_top/E))
        old=excess_top*width-E*width*width/2
        def G(u):
            self.tick();self.age_root_queries+=1
            birth=max(0.,f-u*u)
            gap=d*f+K*(f**self.p-birth**self.p)
            return self.A*gap**self.alpha-2*math.sqrt(self.tau)*u*E*(H+q*u*u)
        upper=math.sqrt(f)
        if G(upper)>0:cut=upper;cut_residual=0.;mode='WHOLE_NEW_PHI'
        else:
            cut,_=root(G,0.,upper,2e-17);cut_residual=abs(G(cut));mode='ONE_YOUNG_CUT'
        new=0.
        for node,w in gauss(self.age_order):
            u=cut*(node+1)/2;new+=cut*w/2*max(0.,G(u))
        new*=q/math.sqrt(self.tau)
        return old+new,dict(f=f,old_excess=old,new_excess=new,age_cut=cut,mode=mode,cut_residual=cut_residual)

    def full(self,d,geometry_width=None):
        b=self.basis(d,geometry_width);cut,iterations=root(lambda f:self.log_top_ratio(b,f),2**-52,1.,2e-15)
        total=0.;rows=[]
        # A fourth-power time transform regularizes the initial activation
        # corner. The proven contact cut is an exact panel boundary.
        for node,w in gauss(self.time_order):
            v=(node+1)/2;f=cut*v**4;weight=self.tau*w/2*4*cut*v**3
            rate,row=self.rate(b,f);total+=weight*rate;rows.append(dict(panel=0,weight=weight,**row))
        # Complete sqrt(time) panels retain the late shrinking young-Phi tail.
        ends=sorted(set([math.sqrt(cut),1.]+[x for x in (.1,.3) if math.sqrt(cut)<x<1.]))
        for panel,(left,right) in enumerate(zip(ends,ends[1:]),1):
            for node,w in gauss(self.time_order):
                u=(left+right)/2+(right-left)*node/2;f=u*u;weight=self.tau*(right-left)*w*u
                rate,row=self.rate(b,f);total+=weight*rate;rows.append(dict(panel=panel,weight=weight,**row))
        residual=.95*d+self.tau*b['Bbar']+b['Jd']+total
        result=dict(**b,excess=total,J=b['Jd']+total,residual=residual,outer_contact_fraction=cut,
            outer_cut_iterations=iterations,rate_rows=rows)
        self.evaluations.append(dict(d=d,residual=residual,excess=total,rate_queries=self.rate_queries,age_queries=self.age_root_queries))
        return residual,result

    def solve(self,used):
        # A cheap whole-Darcy root initializes the original complete law. It
        # never supplies the acceptance residual or replaces the max law.
        def darcy(d):
            b=self.basis(d)
            return -(.95*d+self.tau*b['Bbar']+b['Jd'])
        d,_=root(darcy,self.lower,self.upper,2e-20)
        previous=None
        for iteration in range(8):
            residual,info=self.full(d)
            if abs(residual)<2e-19:break
            slope=.95 if previous is None else (residual-previous[1])/(d-previous[0])
            if slope<=0:raise WorkLimit('Release secant contradicts positive derivative')
            previous=d,residual;d-=residual/slope
            if not self.lower<d<self.upper:raise WorkLimit('Release correction outside proven domain')
        else:raise WorkLimit('Release full correction cap')
        # Publish only a path anchored to the represented binary64 theta.
        theta=.405-d;represented=.405-theta
        represented_basis=self.basis(represented)
        macro=self.old.macro+.95*represented+self.tau*(.05+represented_basis['Bbar'])
        geometry_width=macro/.05-self.z0
        residual,info=self.full(represented,geometry_width)
        if abs(residual)>2e-15:raise WorkLimit('Represented release residual quota')
        d=represented
        self.tick();head=-d/(self.ab+self.a*d);native_theta=self.owner.water.soil.evaluate(head)[0]
        if abs(native_theta-theta)>2e-14:raise WorkLimit('Native release retention differs')
        matrix=.95*theta;B=self.tau*info['Bbar'];J=info['J']
        candidate=dict(time=self.end,head=head,theta=theta,matrix=matrix,macro=macro,
            boundary=self.old.boundary+B,inflow=self.old.inflow+.05*self.tau,exchange=self.old.exchange+J,
            activation_time=self.old.time,active_reference=info['K'],closed_reference=self.old.closed.theory,
            inherited_physical_level=self.z0,new_physical_level=macro/.05,
            active_source=dict(begin=self.old.time,end=self.end,theta0=.405,theta1=theta,
                left=self.z0,right=macro/.05,law='ORIGINAL_FINITE8_COMMON_ACTIVATION_TB_K_B_POWER_P',K=info['K'],p=self.p))
        rm=matrix-self.old.matrix-B-J;rw=macro-self.old.macro-.05*self.tau+J
        if max(abs(rm),abs(rw))>2e-14:raise WorkLimit('Separate release water inventory')
        return candidate,dict(work=used[0],iterations=iteration+1,proof=self.proof,flux=info,evaluations=self.evaluations,
            matrix_residual=rm,macro_residual=rw,native_theta_difference=native_theta-theta,
            native_geometry_width_correction=info['q']-info['stock_width'],
            entire_final_flux_uses_represented_theta_and_actual_native_birth_width=True,
            numerical_candidate_only=True,active_native_admitted=False)
