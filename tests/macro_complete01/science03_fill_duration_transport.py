"""Frozen-real Lipschitz bound for the full old/new positive exchange excess.

At fixed normalized stock path, positive source terms give explicit bounds on
the duration derivative. No extra full flux evaluation or budget borrowing.
"""
import math
from science03_native_interval import I,D,decimal
from science03_old_material import OldMaterial


def transport_bound(probe,first,second):
    tick=probe.tick;o=probe.o;alpha=decimal(o.seed.alpha)
    lo=I(math.nextafter(min(first,second),-math.inf));hi=I(math.nextafter(max(first,second),math.inf))
    qprime=I(probe.P)/.05;qlo=(I(probe.P)*lo-probe.need)/.05;qhi=(I(probe.P)*hi-probe.need)/.05
    assert qlo.lo>0 and (qhi+probe.z0).hi<1
    moment=I(0)
    for node,w in o.nodes:tick();moment+=I(w)*I((node+1)/2)**2
    S0=I(o.seed.smax)*(I(probe.d0)/o.seed.range)**alpha
    tick();completed=probe.oracle.completed.derivative_at_origin
    partial=I(o.gamma)/.95*S0*moment
    Ttau=completed+partial*(qprime*hi**D('.5')+qhi/(2*lo**D('.5')))
    Ttime=completed+I('1.5')*partial*qhi/lo**D('.5')
    assert (hi*Ttime).hi<decimal(probe.d0)
    end=probe.theory_bound(float(lo.lo),I(1));material=OldMaterial(probe)
    C=I(o.gamma)*o.seed.smax/(2*I(o.seed.range)**alpha);Emax=I(.12*probe.model.coefficients[2])
    old_bound=I(0);width=I(0);rows=[]
    for k in range(len(material.cohorts)):
        tick();born,x,Tb=material.enclosure(k,0.,1.);left=material.endpoint(k,0.)[1];right=material.endpoint(k,1.)[1]
        dx=right-left;assert dx.lo>0
        age=I(max(D(0),(I(probe.old.time)-born).lo))
        gapmin=end-I(Tb.hi);gapmax=I(probe.d0)+I(probe.oracle.completed.base.hi)-I(Tb.lo)
        assert gapmin.lo>0 and gapmax.lo>0
        potential=2*C*I(gapmax.hi)**alpha*dx*hi/((age+hi)**D('.5')+age**D('.5'))
        derivative=potential*(I('1.5')/lo+alpha*Ttau/I(gapmin.lo))
        old_bound+=derivative;width+=dx
        rows.append(dict(cohort=k,minimum_gap=str(gapmin.lo),potential_inventory_upper=str(potential.hi),duration_derivative_upper=str(derivative.hi)))
    old_bound+=hi*Emax*qprime*width/2
    potential_new=I(4)/3*qhi*hi**D('.5')*C*(I(probe.d0)+hi*Ttime)**alpha
    ratio=I(max((1/lo).hi,(qprime/qlo+1/(2*lo)).hi))
    new_bound=potential_new*(I('1.5')/lo+qprime/qlo+alpha*ratio)+hi*qhi*Emax*qprime/6
    total=old_bound+new_bound;difference=I(second)-first;distance=max(abs(difference.lo),abs(difference.hi))
    error=total*I(distance)
    return dict(duration_interval=[str(lo.lo),str(hi.hi)],old_derivative_upper=str(old_bound.hi),new_derivative_upper=str(new_bound.hi),
        total_derivative_upper=str(total.hi),inventory_transport_error_upper=str(error.hi),rows=rows,
        derivation='For old wall, gap decreases along f because tau*T_time<d0; its minimum is T_tau(1)-Tb and its maximum is d0+T0-Tb. Integrate Phi upper in f exactly using2*tau/(sqrt(age+tau)+sqrt(age)). Bound absolute derivative of tau*max(Phi-Darcy,0) by the full Phi potential and Darcy duration derivative. For new wall, every completed clock increment has logarithmic duration derivative<=1/tau; the current positive increment q*sqrt(tau)*(G(f)-G(b)) has ratio qprime/q+1/(2*tau). Nonnegative deficit/source terms bound gap_tau/gap by their maximum ratio. Integrate the whole new potential and Darcy derivative over0<=birth<=f<=1. max is1-Lipschitz; no derivative of moving contact roots is needed.',
        scope='Outward frozen-real bound for the continuous finite-source old/new exchange laws. Numerical quadrature and IEEE errors of the reference integral remain separate.')
