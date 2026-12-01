"""Common geometry/theta max(Philip,Darcy) rising-wall composition controls."""
import json
import math
import time
import hashlib
from pathlib import Path
from science03_contact_memory import Parameters, _sorption_integral
from science03_rising_cohorts import Model, State
from run_science03_coupled_path import RAW,OUT


def run():
    start=time.monotonic()
    pure=Model(Parameters(smax=0.),darcy=.01)
    state=State();exact_level=0.;dt=1/64;max_error=0.
    for j in range(64):
        end=(j+1)*dt
        # Independent whole-wall integral: c*(z^2/2-h*z), yielding a quadratic.
        aa=pure.darcy*(.5+pure.area/pure.retention_slope)
        bb=pure.area/dt+pure.darcy*(pure.p.theta_s-pure.initial_matrix-pure.inflow*end)/pure.retention_slope
        cc=-pure.area*exact_level/dt-pure.inflow
        exact_level=-2*cc/(bb+math.sqrt(bb*bb-4*aa*cc))
        state,info=pure.advance(state,end)
        max_error=max(max_error,abs(state.level-exact_level))
    assert max_error<2e-13
    model=Model(darcy=.01);rows=[];warm=None
    for n in (16,32,64,128,256,512,1024):
        state=State()
        for j in range(n):state,info=model.advance(state,(j+1)/n)
        (RAW/('cohort-darcy-n'+str(n)+'.bin')).write_bytes(model.native(state))
        rows.append(dict(steps=n,level=state.level,theta=model.theta(state),last_diagnostics=info))
    gaps=[abs(a['level']-b['level']) for a,b in zip(rows,rows[1:])]
    assert all(a>b for a,b in zip(gaps,gaps[1:])) and gaps[-1]<2e-5,gaps
    # Check integrated max bounds in the same actual end state (not alternate trajectories).
    theta=model.theta(state);philip=0.;combined=0.;level=0.
    for c in state.cohorts:
        level+=c.speed*(c.end-c.begin)
        philip+=c.speed*_sorption_integral(math.sqrt(state.time-c.end),math.sqrt(state.time-c.begin),model.p,c.initial_sorptivity,theta)
        combined+=c.speed*model.age_integral(c,state.time,theta,state.level,level)
    head=(theta-model.p.theta_s)/model.retention_slope
    darcy=model.darcy*(state.level**2/2-head*state.level)
    assert max(philip,darcy)<=combined+2e-14 and combined<=philip+darcy+2e-14
    assert combined>max(philip,darcy)+1e-8
    warm=State()
    for j in range(16):warm,_=model.advance(warm,(j+1)/32)
    checkpoint=model.native(warm);(RAW/'cohort-darcy-checkpoint.bin').write_bytes(checkpoint)
    cold=model.restore(checkpoint)
    try:model.advance(cold,.6,budget=1)
    except RuntimeError as error:refusal=str(error)
    else:raise AssertionError('Expected work refusal')
    assert model.native(cold)==checkpoint
    retry,_=model.advance(cold,.51);direct,_=model.advance(model.restore(checkpoint),.51)
    assert model.native(retry)==model.native(direct)
    for j in range(16,32):warm,_=model.advance(warm,(j+1)/32);cold,_=model.advance(cold,(j+1)/32)
    assert model.native(warm)==model.native(cold)
    for label,s in [('warm',warm),('cold',cold),('retry',retry),('direct',direct),('refused',model.restore(checkpoint))]:
        (RAW/('cohort-darcy-'+label+'.bin')).write_bytes(model.native(s))
    report=dict(scope='Constant-conductance linear-retention rising material wall, variable-alpha sorption, pointwise max on the same recruited age/height distribution. Not variable-K or original application qualification.',
                source_sha256=hashlib.sha256((Path(__file__).parent/'science03_rising_cohorts.py').read_bytes()).hexdigest(),
                pure_Darcy_quadratic_max_level_error=max_error,refinement=rows,last_level_gap=gaps[-1],
                common_end_fluxes=dict(philip=philip,Darcy=darcy,integrated_pointwise_max=combined),
                real_work_refusal=refusal,direct_smaller_retry_exact=True,own_history_native_exact=True,
                independent_O0_O2_composition_qualified=False,seconds=time.monotonic()-start)
    assert report['seconds']<20
    (OUT/'SCIENCE03_COHORT_DARCY_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='refinement'}))


if __name__=='__main__':run()
