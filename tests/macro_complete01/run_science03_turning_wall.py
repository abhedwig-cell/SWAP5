"""One owned rising/receding/rising material wall and common supply/water ledger."""
import json
import time
import hashlib
from pathlib import Path
from science03_contact_memory import Parameters
from science03_rising_cohorts import Model,State
from run_science03_coupled_path import RAW,OUT


def model():
    return Model(Parameters(smax=.15),darcy=.04,receding=True,
                 schedule=((.4,.05),(.7,0.),(1.2,.1)))


def run():
    start=time.monotonic();rows=[]
    for n in (16,32,64,128):
        m=model();state=State();trace=[];phases=[]
        for begin,end in ((0.,.4),(.4,.7),(.7,1.2)):
            old_level=state.level
            for j in range(1,n+1):
                t=end if j==n else begin+(end-begin)*j/n
                before=state;state,info=m.advance(state,t)
                assert m.theta(state)>=m.theta(before)-2e-14
                assert abs(m.p.depth*(m.theta(state)-m.theta(before))+m.area*(state.level-before.level)
                           -(m.supply(t)-m.supply(before.time)))<2e-14
                trace.append(dict(time=t,level=state.level,theta=m.theta(state),residual=info['balance_residual']))
            phases.append(dict(begin=begin,end=end,initial_level=old_level,final_level=state.level,cohorts=len(state.cohorts)))
        assert phases[0]['final_level']>0
        assert phases[1]['final_level']<phases[1]['initial_level']
        assert phases[2]['final_level']>phases[2]['initial_level']
        assert any(b.begin>a.end for a,b in zip(state.cohorts,state.cohorts[1:]))
        (RAW/('turning-wall-n'+str(n)+'.bin')).write_bytes(m.native(state))
        (RAW/('turning-wall-n'+str(n)+'.json')).write_text(json.dumps(trace,indent=2))
        rows.append(dict(steps_per_phase=n,final_level=state.level,final_theta=m.theta(state),phases=phases))
    gaps=[abs(a['final_level']-b['final_level']) for a,b in zip(rows,rows[1:])]
    assert all(a>b for a,b in zip(gaps,gaps[1:])),gaps
    m=model();warm=State()
    for begin,end in ((0.,.4),(.4,.7)):
        for j in range(1,17):warm,_=m.advance(warm,end if j==16 else begin+(end-begin)*j/16)
    checkpoint=m.native(warm);(RAW/'turning-wall-checkpoint.bin').write_bytes(checkpoint)
    cold=m.restore(checkpoint)
    for j in range(1,17):
        end=1.2 if j==16 else .7+.5*j/16
        warm,_=m.advance(warm,end);cold,_=m.advance(cold,end)
        assert m.native(warm)==m.native(cold)
    for label,s in [('warm',warm),('cold',cold)]: (RAW/('turning-wall-'+label+'.bin')).write_bytes(m.native(s))
    report=dict(scope='One material history stack through endogenous rise/recession/renewed rise, piecewise positive/zero supplied inflow, variable-alpha sorption and constant Darcy/linear retention. No peak cap, real-soil K or original production qualification.',
                source_sha256=hashlib.sha256((Path(__file__).parent/'science03_rising_cohorts.py').read_bytes()).hexdigest(),
                refinement=rows,successive_level_gaps=gaps,all_three_front_directions=True,
                wetting_time_gaps_retained=True,dry_upper_strips_removed=True,common_supply_and_stock_balance_tolerance=2e-14,
                own_restart_after_recession_exact=True,independent_O0_O2_composition_qualified=False,seconds=time.monotonic()-start)
    assert report['seconds']<20
    (OUT/'SCIENCE03_TURNING_WALL_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='refinement'}))


if __name__=='__main__':run()
