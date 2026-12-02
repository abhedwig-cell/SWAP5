"""Independent analytic Darcy integral with positive beta-series tail bounds.

For the selected rational-retention/Ksat fill path, normalized deficit y gives
H=d0*y/(ab+a*d0*y), z=Z-q*y and E=E0*(1-k*y**alpha).
Integer moments use logs; fractional moments use a positive convergent series.
No pressure quadrature or proposed flux value enters this reference.
"""
from science03_native_interval import I,D,decimal


def analytic_bulk(coefficients,d0,z0,tau,normal,factor,alpha,tick):
    a,ab=I(coefficients[40]),I(coefficients[41]);d=I(d0);t=I(tau);power=decimal(alpha)
    assert a.lo>0 and ab.lo>0 and d.lo>0
    assert (d/(ab+a*d)).hi<10  # Qualified layer1 Ksat/rational branch.
    A=a*d;denominator=ab+A;r=A/denominator
    assert 0<r.lo and r.hi<1
    tick();K0=(denominator/ab).log()/A
    tick();K1=(1-ab*K0)/A
    tick();K2=(I('.5')-ab*K1)/A
    series=[]
    def fractional(s):
        term=1/(I(s)+1);total=I(0)
        for k in range(256):
            tick();total+=term;term=term*r*(k+1)/(I(s)+k+2)
        tail=term/(1-r);result=I(total.lo,total.hi+tail.hi)/denominator
        series.append(dict(exponent=str(s),terms=256,integral=result.record(),tail_upper=str((tail/denominator).hi)))
        return result
    K1a=fractional(power+1);K2a=fractional(power+2)
    boundary_mean=I(.001)*(I(.5)+d*K1)
    growth=((I(.05)+boundary_mean)*t-I(.95)*d)/.05
    assert growth.lo>0 and (growth+z0).hi<1
    Z=I(z0)+growth;k=(1-I(factor))*(d/normal)**power
    polynomial=(Z*Z-Z*growth+growth*growth/3)/2
    polynomial-=k*(Z*Z/(power+1)-2*Z*growth/(power+2)+growth*growth/(power+3))/2
    pressure=d*(Z*(K1-k*K1a)-growth*(K2-k*K2a))
    exchange=t*I('0.12')*coefficients[2]*(polynomial+pressure)
    assert exchange.lo>0 and exchange.hi-exchange.lo<D('2e-22')
    return dict(exchange=exchange,boundary=t*boundary_mean,growth=growth,
        proof=dict(fractional_moments=series,exchange_width_cm=str(exchange.hi-exchange.lo),
            method='K_s=integral_0^1 y^s/(ab+a*d0*y)dy. Expand denominator about y=1: positive term r^j*Beta(s+1,j+1)/(ab+a*d0). Successive ratio r*(j+1)/(s+j+2)<r, so omitted sum<=first_omitted/(1-r). Exact integer log moments and polynomial/fractional moments assemble the full Darcy and boundary integrals.',
            source='Original native constitutive coefficients; reference empirical0.12constant evaluated in high precision, not a binary64 implementation-error enclosure.'))
