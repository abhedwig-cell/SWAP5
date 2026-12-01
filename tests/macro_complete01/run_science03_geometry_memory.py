"""Analytic/quadrature controls of dynamic geometry memory, not a field run."""
import json
import math
from pathlib import Path
from science03_geometry_memory import Geometry
from run_science03_geometry import RAW
from run_science03 import RECORD,sha


def run():
    rows=[]
    for g0,g1 in ((.8,.2),(.2,.8),(.4,.4),(0.,.9)):
        geom=Geometry(((0.,g0),(2.,g1)))
        for birth in (0.,.37,1.9):
            s0=.12;end=2.;age=end-birth;slope=(g1-g0)/end
            value,work=geom.reference(birth,s0,end)
            exact=s0*((g0+slope*birth)*math.sqrt(age)+slope*age**1.5/3)
            # Independent quadrature in sqrt(age), avoids singular dB/dt.
            n=1024;du=math.sqrt(age)/n
            quad=s0*du*sum(g0+slope*(birth+((k+.5)*du)**2) for k in range(n))
            midpoint_bound=s0*abs(slope)*age**1.5/(12*n*n)
            assert abs(value-exact)<6e-17 and abs(value-quad)<=midpoint_bound+1e-16
            assert Geometry.restore(geom.native())==geom
            naive=s0*g1*math.sqrt(age)
            rows.append(dict(gamma0=g0,gamma1=g1,birth=birth,exact=exact,value=value,
                             quadrature_error=abs(value-quad),midpoint_error_bound=midpoint_bound,
                             naive_current_gamma_error=naive-exact,work=work))
    # Nonlinear closing-crack wall factor, fixed polygon/reference coordinates.
    # This is a declared analytic geometry control, not the original shrink law.
    # V(t)=.4-.2*t => Gamma(t)=sqrt(.6+.2*t), t in [0,1].
    # B/S0 = integral_0^1 sqrt(.6+.2*u^2) du, independently analytic.
    a=.6;b=.2;s0=.12
    exact=s0*(math.sqrt(a+b)/2+a/(2*math.sqrt(b))*math.asinh(math.sqrt(b/a)))
    convergence=[]
    for n in (8,16,32,64,128):
        geom=Geometry(tuple((k/n,math.sqrt(a+b*k/n)) for k in range(n+1)))
        value,work=geom.reference(0.,s0,1.)
        convergence.append(dict(epochs=n,value=value,error=abs(value-exact),work=work))
    assert all(x['error']>y['error'] for x,y in zip(convergence,convergence[1:]))
    assert 3.8<convergence[-2]['error']/convergence[-1]['error']<4.2
    # Actual bounded-work refusal leaves the immutable owner byte-identical;
    # smaller accepted query equals an independent fresh/direct smaller query.
    before=geom.native()
    try:geom.reference(0.,s0,1.,max_epochs=64)
    except ValueError as exc:assert 'budget' in str(exc)
    else:raise AssertionError('Expected genuine work refusal')
    assert geom.native()==before
    retry=geom.reference(0.,s0,.25,max_epochs=64)
    direct=Geometry.restore(before).reference(0.,s0,.25,max_epochs=64)
    assert retry==direct
    cold=Geometry.restore(before)
    assert cold.reference(.37,s0,1.)==geom.reference(.37,s0,1.)
    bad=bytearray(before);bad[-1]^=1
    try:Geometry.restore(bytes(bad))
    except ValueError:pass
    else:raise AssertionError('Corrupt history accepted')
    report=dict(status='DYNAMIC_GEOMETRY_REFERENCE_INTEGRAL_QUALIFIED_COMPONENT',
                scope='Continuously wet material patch, prescribed nonnegative piecewise affine wall/reference-volume coefficient. No coupled water/geometry solve, no turning contact, no production native format.',
                source_sha256=sha(Path(__file__).with_name('science03_geometry_memory.py')),
                affine_controls=rows,nonlinear_geometry_exact=exact,convergence=convergence,
                native_exact=True,corrupt_native_rejected=True,actual_work_refusal_immutable=True,
                direct_smaller_retry_exact=True,history_cost='Validation O(total epochs), integration O(overlapping epochs), storage O(total epochs). max_epochs counts integral terms only; the fixed 20000-epoch format bound limits validation separately. No production work-budget, bounded-memory or whole-run cost claim.',
                fixed_geometry_root_proof_inherited=False)
    (RAW/'memory.json').write_text(json.dumps(report,indent=2)+'\n')
    (RAW/'geometry-memory.bin').write_bytes(before)
    (RECORD/'SCIENCE03_GEOMETRY_MEMORY_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('affine_controls',)}))


if __name__=='__main__':run()
