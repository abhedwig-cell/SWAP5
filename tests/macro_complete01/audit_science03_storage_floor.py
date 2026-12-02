"""Exact rational coupled saturation certificates and original reaction audit.

No assertion of complete original day66 root nonexistence is made. The exact
algebra describes the declared positive-head branches and source parameters.
"""
from fractions import Fraction as Q
import json
from pathlib import Path
import time
from run_science03_storage_floor import RAW,HERE
from run_science03 import sha


def load(p):return json.loads(p.read_text())


def certificate(kind,dt):
    K=Q(1,4);C=Q(1,50);c=Q(1,25)
    if kind=='lower':
        eta0=-Q(5,2);W0=Q(7,100);qt=Q('0.2438415');qb=Q('0.3561625');left=Q(1,200);right=Q(1,100)
    else:
        eta0=-Q(1,2);W0=Q(11,100);first=Q(1,100);last=Q(10)
        middle=(Q(1,8)*(first+last)+c*(eta0+3))/(Q(1,4)+c)
        qt=K*(1+(first-middle)/2)-c*(eta0+2)/2*(eta0+1-first)
        qb=K*(1+(middle-last)/2)+c*(eta0+5-last)
        left=Q(1,200);right=Q(1,10)
    eta=eta0-(qb-qt)*dt/C
    def values(x):
        q12=qt-c*x*(x+1) if kind=='lower' else qt+c*(eta+2)/2*(eta+1-x)
        h2=x+2-8*q12
        q23=q12+(C*(eta+4) if kind=='lower' else c)*(eta+3-h2)
        h3=h2+2-8*q23
        return q23+c*(eta+5-h3)-qb,(x,h2,h3)
    f0=values(Q(0))[0];fm=values(Q(-1))[0];fp=values(Q(1))[0]
    a2=(fp+fm-2*f0)/2;a1=(fp-fm)/2
    derivative_upper=max(2*a2*left+a1,2*a2*right+a1)
    assert derivative_upper<0 and values(left)[0]>0>values(right)[0]
    # h2 andh3 increase withx on this box: q12'<0,q23'<0.
    for x in (left,right):
        _,heads=values(x);assert min(heads)>0
        if kind=='lower':assert eta<-2 and heads[1]<eta+3 and heads[2]<eta+5
        else:assert -2<eta<0 and x<eta+1 and heads[1]>eta+3 and heads[2]>eta+5
    lo,hi=left,right
    for iteration in range(64):
        mid=(lo+hi)/2
        if values(mid)[0]>0:lo=mid
        else:hi=mid
    assert values(lo)[0]>0>values(hi)[0]
    middle=(lo+hi)/2;_,heads=values(middle)
    W=W0-(qb-qt)*dt;assert 0<W<Q(12,100)
    if kind=='lower':
        assert C*(left+5)>W0 and qb>qt
        exclusion='In the declared fully saturated normal-groundwater regime with mainGWL in[-1,0], its volume floor is at least.1>Wold=.07. With no top forcing or IC drainage, original projection prevents macro water decreasing (apart from the1e-7rate deadband). Saturated matrix stocks cannot decrease. Fixed boundary net inflow is-(qb-qt)<0, so summing all matrix and macro residuals contradicts zero. This excludes this saturated normal-GWL regime, not other pressure/saturation regimes or original day66.'
    else:
        assert C*(right+5)<W0 and qb<qt
        exclusion='Throughout the declared positive-head box, only real-groundwater incoming flow is present andWold=.11 exceeds the GWL ceiling. The original inflow projection therefore suppresses incoming flow for these selected small steps while outgoing Darcy remains positive. It cannot provide the positive macro storage change required by the fixed boundary net inflow and zero saturated matrix stock change. This excludes that bounded active-ceiling regime, not all other pressure branches.'
    return dict(kind=kind,dt=str(dt),eta=str(eta),water_old=str(W0),water_end=str(W),
        boundary_top=str(qt),boundary_bottom=str(qb),polynomial_coefficients=list(map(str,(a2,a1,f0))),
        strict_residual_derivative_upper=str(derivative_upper),initial_first_head_box=list(map(str,(left,right))),
        unique_root_bracket=list(map(str,(lo,hi))),root_bracket_values=list(map(str,(values(lo)[0],values(hi)[0]))),
        native_comparison_heads=list(map(float,heads)),root_iterations=64,
        exact_total_water_residual=str(W-W0-(qt-qb)*dt),
        original_reaction_regime_exclusion=exclusion,
        scope='Exact nominal rational parameter problem; native binary64 code is compared separately. This is not a full IEEE certificate.')


def run():
    begin=time.monotonic();a,b=(load(RAW/(opt+'-result.json')) for opt in ('O0','O2'))
    assert a['rows']==b['rows'] and a['coupled']==b['coupled'] and a['upper']==b['upper'] and a['typed']==b['typed']
    assert a['source_sha256']==sha(HERE/'run_science03_storage_floor.py')
    assert a['probe_sha256']==sha(HERE/'science03_storage_floor_probe.f90')
    assert len(a['rows'])==12 and len(a['coupled'])==len(a['upper'])==3
    for row in a['rows']:
        v=row['values'];assert len(v)==19 and 0<v[11]<v[12]
        if row['mode'] in (1,3):assert abs(v[9])<1e-14 and abs(v[8])>.11 and 0<v[6]<.01
        else:assert v[6]==1 and abs(v[8]-v[9])<1e-11
        if row['mode']==3:assert abs(v[14])<1e-14 and abs(v[18])<1e-14 and abs(v[15])>.01
    certificates=[];max_head_error=0.;max_node_amount=0.;max_water_error=0.
    for kind,key in (('lower','coupled'),('upper','upper')):
        for dt,row in zip((Q(1,1000),Q(1,10000),Q(1,100000)),a[key]):
            cert=certificate(kind,dt);certificates.append(cert)
            max_head_error=max(max_head_error,max(abs(x-y) for x,y in zip(row[1:4],cert['native_comparison_heads'])))
            assert abs(float(Q(cert['eta']))-row[4])<2e-14 and abs(float(Q(cert['water_end']))-row[8])<2e-14
            offset=12 if kind=='lower' else 14
            amount=max(map(abs,row[offset:offset+3]))*float(dt)
            max_node_amount=max(max_node_amount,amount);assert amount<2e-15
            watererror=abs(row[18 if kind=='lower' else 20]);assert watererror<2e-14;max_water_error=max(max_water_error,watererror)
            if kind=='lower':assert row[9]==row[7] and abs(row[19])>1e-7
            else:assert row[12]==0 and row[13]==1 and row[9]<row[7]<row[8] and abs(row[21])>1e-6
    assert max_head_error<2e-14
    assert len(a['typed'])==8
    for row in a['typed']:
        assert abs(row[6])<2e-14
        if row[0] in (1,2):assert row[2:4]==[1.,1.]
        if row[0]==3:assert abs(row[3]-.35)<1e-14 and abs(row[4])<2e-14
        if row[0]==4:assert abs(row[2]-.25)<1e-14 and row[4]==.12
    result=dict(status='ORIGINAL_GWL_LOWER_AND_UPPER_REACTIONS_DISTINCT_FROM_FINITE_DARCY_WITH_COUPLED_COUNTEREXAMPLES',
        seconds=time.monotonic()-begin,exact_rational_coupled_certificates=certificates,
        O0_O2_original_component_results_exact=True,maximum_native_head_difference_from_independent_exact_root_cm=max_head_error,
        maximum_coupled_matrix_node_residual_amount_cm=max_node_amount,maximum_coupled_macro_water_residual_cm=max_water_error,
        existing_typed_capacity_limiter_composition_passed=True,
        typed_capacity_limiter_maximum_water_difference_cm=max(abs(row[6]) for row in a['typed']),
        actual_empty_and_full_capacity_bound_controls_passed=True,
        source_sha256=sha(Path(__file__)),scope='Source-derived3cell static saturated finite-volume benchmark and exact selected original projection statements, not complete MACRORATE or the original Andelst trajectory.',
        classification='The extra GWL bounds are finite model reactions, not ordinary0..capacity water availability or a vanishing timestep error. Source intent is not proven to be a coding typo.',
        limits='Exact root/exclusion proofs concern their declared saturated physical branch/box only. Original full day66 root remains UNKNOWN; no global original root nonexistence is claimed.')
    (RAW/'independent-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','seconds','maximum_native_head_difference_from_independent_exact_root_cm','maximum_coupled_matrix_node_residual_amount_cm','maximum_coupled_macro_water_residual_cm')}))


if __name__=='__main__':run()
