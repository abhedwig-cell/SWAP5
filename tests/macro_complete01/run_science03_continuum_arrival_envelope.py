"""Independent analytic arrival-time enclosure for the declared two-cell continuum.
No nonlinear/native solver or borrowed residual. Positive contact excess is bounded.
"""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'saturated-remainder'
B=lambda x:D.from_float(float(x))
def run():
    start=time.monotonic()
    with localcontext() as c:
        c.prec=80;F=B(.95);C=B(.05);W0=B(.04);z0=W0/C;h0=B(-.5)
        a=B(.09068569631381028);ab=B(1.5114065671225414e-6);ts=B(.405);tr=B(.055)
        alpha=B(.7873493975544719);smax=B(2.129973435840454);Dcoef=8*B(1.5)/B(10)**2
        gamma=4*(1-C).sqrt()/B(10);vmax=1/C;normal=ts-tr
        replay=json.loads((PREVIOUS.parent/'lower-sign/O0-result.json').read_text())
        rows=[l.split() for l in replay['native']['stdout'].splitlines()]
        f0=next(l for l in rows if l[0]=='LOWER_FRAME' and l[1]=='1')
        deficit=max(-ab*h0/(1+a*h0),ts-B(f0[4]));S0=smax*(deficit/normal)**alpha
        moisture_min=B(.33)+(1-B(.33))*(1-(deficit/normal)**alpha)
        assert 0<moisture_min<1
        def coeff(z,moisture=1):return Dcoef*moisture*z*z/2+F*Dcoef/(F+Dcoef)*(z-D('.5')),Dcoef*moisture*z+F*Dcoef/(F+Dcoef)
        def darcy(z,h,moisture=1):
            A,b=coeff(z,moisture);return A-b*h
        def integral(z,excess=0,moisture=1):
            A,b=coeff(z,moisture);A+=excess;K=a*A+b;u=1+a*h0
            assert min(A,K,u)>0
            return F*ab*(b/(K*K)*((A-b*h0)/(u*A)).ln()+(1/u-1)/K)
        def envelope(T):
            # Positive frozen source rule <= maximum S0 times total new width*sqrt(T).
            Tmax=gamma*S0/F*(z0*(1+T).sqrt()+vmax*T**D('1.5'))
            Sact=smax*((deficit+Tmax)/normal)**alpha
            phi=gamma*Sact/2
            assert phi<Dcoef*moisture_min*z0
            R=phi*phi/(2*Dcoef*moisture_min)+gamma*Sact*vmax*T.sqrt()
            return R,Tmax,phi
        T0=D(2)**-15;R0,clock0,phi0=envelope(T0);zmax0=z0+T0/C
        maximum_mass_rate=darcy(zmax0,h0)+R0;minimum_mass_rate=darcy(z0,D(0),moisture_min)
        assert zmax0<1 and 0<minimum_mass_rate<maximum_mass_rate<1
        upper=integral(z0,moisture=moisture_min);assert upper<T0
        R,Tmax,phi=envelope(upper);zmax=z0+upper/C;lower=integral(zmax,R)
        assert 0<lower<upper
        # This explicit padding documents seed binary64 storage roundoff. It is
        # not a proof for arbitrary floating trajectories or a changed native tolerance.
        pad=64*B(2**-52)*F*ts/minimum_mass_rate
        interval=[lower-pad-D('1e-65'),upper+pad+D('1e-65')]
        observed=[]
        for label,folder in [('one','arrival-cold'),('two','grown-cold'),('four','time-refine'),('mixed','saturated-remainder')]:
            path=PREVIOUS.parent/folder/'O0-result.json'
            if not path.exists():
                # Older accepted single/two cases live in their immutable evidence owner.
                from run_science03_arrival_cold import sealed
                key='raw/grown-interval/legacy-FMR/O0-result.json' if label=='one' else 'raw/grown-cold/O0-result.json'
                data=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',key))
            else:data=json.loads(path.read_text())
            from audit_science03_time_refine import endpoint
            ep=endpoint(data);arrival=B(ep['closed_day'])-1
            observed.append(dict(label=label,arrival=str(arrival),excess_above_continuum_upper=str(arrival-interval[1]),
                distance_interval=[str(arrival-interval[1]),str(arrival-interval[0])]))
        assert all(D(x['excess_above_continuum_upper'])>0 for x in observed)
        result=dict(status='ANALYTIC_CONTINUUM_CONTACT_ARRIVAL_ENVELOPE_FINITE_DECIMAL_EVALUATION_NATIVE_TIME_ERROR_NONZERO',
            law='M*theta_dot=-face+Jupper; lower SAT storage derivative0 fixes h2=(F*(h+1)+D*(0.5+z))/(F+D). Global inventory gives z=(W0+t-F*(theta(h)-theta(h0)))/C. With zero matrix/external boundary flux, theta(h)=theta_s+ab*h/(1+a*h), Ksat1 and fixed full-wall geometry. Upper contact Jupper=Darcy+nonnegative Phi excess. Upper Darcy uses moisture mu=parallel+(1-parallel)*(1-(deficit/normal)^alpha), lower SAT Darcy uses1. Thus fDarcy=A(z,mu)-B(z,mu)*h, A=D*mu*z^2/2+F*D/(F+D)*(z-0.5), B=D*mu*z+F*D/(F+D).',
            source_envelope='During h in[-0.5,0], z in[z0,z0+T/C], initial cohort age>=1 and all new contact birth speeds<=1/C. S0<=Smax*(deficit0/normal)^alpha. The positive chronological source rule gives Tref<=gamma*S0/F*(z0*sqrt(1+T)+(1/C)*T^1.5). Tbirth>=0 then bounds all Sact. Use mu_min=parallel+(1-parallel)*(1-(deficit0/normal)^alpha)>0. Initial uniform excess is at most(phi_max)^2/(2D*mu_min), phi_max=gamma*Sact_max/2. Every continuously born wall contributes at most gamma*Sact_max/(2sqrt(age)), so the total new excess<=gamma*Sact_max*(1/C)*sqrt(T). No quadrature atoms are reinterpreted as physical walls.',
            bootstrap='At T0=2^-15, fDarcy(z0,0,mu_min)>0 and fDarcy(z0+T0/C,h0,1)+R(T0)<1. Thus theta increases and Wdot=1-F*theta_dot remains positive, while <=1; these bounds make the rectangle invariant until arrival. Comparison with fixed z0, mu_min and zero excess gives arrival<=the exact rational integral U<T0. Re-evaluate the envelope at U. fDarcy increases with z, so fixed zmax=z0+U/C, mu1 and excessR(U) give the lower time bound. No assumed native trajectory, sampled birth rate or unknown root is used.',
            analytic_integral='For A>0,B>0 and u0=1+a*h0, K=a*A+B, integral_h0^0 F*ab/((1+a*h)^2*(A-B*h)) dh = F*ab*[B/K^2*log((A-B*h0)/(u0*A))+(1/u0-1)/K]. Use A+=R for the lower comparison.',
            exact_decimal_interval=list(map(str,[lower,upper])),explicit_seed_roundoff_padding_days=str(pad),
            padded_interval_days=list(map(str,interval)),interval_width_days=str(interval[1]-interval[0]),
            upper_contact_moisture_lower=str(moisture_min),bootstrap_maximum_mass_rate=str(maximum_mass_rate),bootstrap_minimum_mass_rate=str(minimum_mass_rate),
            contact_excess_rate_upper=str(R),reference_upper=str(Tmax),wet_upper=str(zmax),observed=observed,
            source_identity={label:sha(REPO/label) for label in ('src/process/macropore/mod_macropore_growing_history_exchange.f90',
                'src/process/macropore/mod_macropore_arrival_source.f90','src/runtime/mod_macropore_arrival_location.f90')},
            scientific_scope='A symbolic comparison enclosure for the declared fixed two-cell source-free/Ksat/rational-retention continuum, evaluated with Decimal80 and explicit seed padding. Native O0/O2 and the same original accepted fixture bind the physical constants. This is not a formal IEEE/libm certificate for every native time mesh, general topology/field application, or proof about the original day66 discrete root. Contact history and source law remain experimental. The mixed-mesh closure still lies above this narrow continuum arrival interval although its final saturated pressure/stock nearly matches older coarser routes. Time convergence is not achieved.',
            full_macro_goal_achieved=False)
        result['seconds']=time.monotonic()-start
        (RAW/'continuum-envelope.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps({k:result[k] for k in ('status','padded_interval_days','interval_width_days','observed','seconds')}))
if __name__=='__main__':run()
