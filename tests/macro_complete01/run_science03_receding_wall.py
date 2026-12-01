"""Hydraulically owned receding wall vs independent exact discrete/continuum laws."""
from dataclasses import asdict
import json
import math
import time

from run_science03_coupled_path import RAW, OUT, problem, save
from science03_coupled_path import Model, Hydraulics, Policy, Store


def exact_discrete(n, end=1.):
    # alpha0, Darcy0: dW/dsqrt(t)=-gamma*Smax*wet_fraction.
    # Thresholds are exact material patch elevations, not computed time events.
    stock, u = .15, 0.
    events = []
    for k in range(n, 0, -1):
        threshold = .2*(k-.5)/n
        if threshold >= stock:
            continue
        rate = .12*k/n
        next_u = u+(stock-threshold)/rate
        if next_u >= math.sqrt(end):
            return stock-rate*(math.sqrt(end)-u), events
        events.append(next_u*next_u)
        stock, u = threshold, next_u
    return stock, events


def run():
    start = time.monotonic()
    rows = []
    continuum = .15*math.exp(-.12/.2)
    for n in (4, 8, 16, 32, 64, 128):
        model = Model(problem(alpha=0., smax=.3, n=n), Hydraulics(conductivity=0.),
                      .2, .15, wall_height=1.)
        final, info = model.advance(model.initial(), 1., Policy(atol=1e-12))
        exact, exact_events = exact_discrete(n)
        times = [e['time'] for e in info['events']]
        assert len(times) == len(exact_events)
        assert abs(final.macro-exact) < 2e-10, (n, final.macro, exact)
        assert max((abs(a-b) for a,b in zip(times,exact_events)), default=0.) < 2e-9
        assert all(e['kind']=='WALL_DRY' for e in info['events'])
        assert abs(final.matrix+final.macro-.35) < 1e-15
        save('receding-'+str(n), model, final)
        (RAW/('receding-events-'+str(n)+'.json')).write_text(json.dumps(info,indent=2))
        rows.append(dict(patches=n, macro=final.macro, exact_discrete=exact,
                         continuum=continuum, continuum_error=abs(final.macro-continuum),
                         events=len(times), evaluations=info['evaluations']))
    assert rows[-1]['continuum_error'] < 2e-6
    assert rows[-1]['continuum_error'] < rows[0]['continuum_error']/100
    # Independent reference is only for alpha0. Nonlinear runs below test ownership/restart.
    model = Model(problem(alpha=.5, smax=.3, n=32), Hydraulics(), .2, .15, wall_height=1.)
    store = Store(model)
    store.commit(store.propose(.4))
    checkpoint = model.native(store.state)
    (RAW/'receding-checkpoint.bin').write_bytes(checkpoint)
    cold = Store(model, model.restore(checkpoint))
    histories = []
    for end in (.6, .8, 1.):
        info = store.commit(store.propose(end))
        cold.commit(cold.propose(end))
        assert model.native(store.state) == model.native(cold.state)
        histories.append(dict(end=end,state=asdict(store.state),events=info['events']))
    assert any(x['events'] for x in histories)
    assert any(not p.wet for p in store.state.patches)
    save('receding-warm', model, store.state)
    save('receding-cold', model, cold.state)
    report=dict(scope='Endogenous receding level in a closed reservoir with fixed vertical material patches. Alpha0/zero-Darcy exact discrete and continuous-contact laws; nonlinear history restart separately. No rising/perched topology or production qualification.',
                refinement=rows, nonlinear_warm_cold_exact=True, nonlinear_history=histories,
                continuous_law='W(t)=W0*exp(-gamma*Smax*sqrt(t)/(macro_area*wall_height)), while 0<W<area*height; alpha0 and zero Darcy.',
                seconds=time.monotonic()-start)
    assert report['seconds'] < 20
    (OUT/'SCIENCE03_RECEDING_WALL_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(refinement=rows,seconds=report['seconds'])))


if __name__=='__main__':run()
