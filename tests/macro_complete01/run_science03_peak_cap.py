"""Finite sorption-peak temporal contract, isolated from the root/solver choice."""
import json
import math
import time
from run_science03_coupled_path import RAW, OUT, problem, save
from science03_coupled_path import Model, Hydraulics, Policy


def run():
    start=time.monotonic()
    rows=[]
    a=.12
    for cap in (.3, 1000.):
        event=(a/(2*cap))**2
        exact=a-a*a/(4*cap)
        model=Model(problem(alpha=0.,smax=.3),Hydraulics(conductivity=0.),.2,.15,sorption_cap=cap)
        state,info=model.advance(model.initial(),1.,Policy(atol=1e-14))
        assert abs(state.transfer-exact)<2e-10,(cap,state.transfer,exact)
        save('peak-cap-'+str(cap),model,state)
        assert state.patches[0].theoretical_theta==a
        rows.append(dict(cap=cap,crossover_time=event,analytic=exact,actual=state.transfer,
                         error=abs(state.transfer-exact),theoretical_theta=state.patches[0].theoretical_theta,
                         diagnostics=info))
    # Original step-average cap approaches the pointwise capped law; a one-step
    # cap is a different temporal operation even for constant sorptivity.
    refinements=[]
    for n in (1,4,16,64,256,1024,4096,16384):
        dt=1/n
        amount=sum(min(a*(math.sqrt((j+1)*dt)-math.sqrt(j*dt)),.3*dt) for j in range(n))
        refinements.append(dict(steps=n,amount=amount,error=abs(amount-rows[0]['analytic'])))
    assert refinements[-1]['error']<2e-9
    assert refinements[0]['error']>.01
    report=dict(scope='Full wet wall, alpha0 and zero Darcy analytical finite-peak contract. Original QSorpMax=1000 and a scaled .3 discriminator. Not partial-wall cap equivalence or original production qualification.',
                continuous_law='Integral min(a/(2sqrt(t)),cap) dt = a sqrt(T)-a^2/(4cap) for T>=a^2/(4cap^2).',
                controls=rows,original_step_average_refinement=refinements,
                theoretical_reference_uncapped=True,
                limits=['Pointwise cap per material patch is an explicit local law; original whole-cell cap after contact weighting has a different partial-wall meaning.',
                        'Current experimental soil path without sorption_cap does not inherit finite-peak qualification.',
                        'No production coefficient or budget changed.'],seconds=time.monotonic()-start)
    assert report['seconds']<20
    (OUT/'SCIENCE03_PEAK_CAP_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(controls=rows,finest_average_cap_error=refinements[-1]['error'],seconds=report['seconds'])))


if __name__=='__main__':run()
