"""Independent analytic and transactional controls for the common-path owner."""
from dataclasses import asdict, replace
import hashlib
import json
import math
from pathlib import Path
import time

from science03_contact_memory import Parameters, Problem, Wall, encoded
from science03_coupled_path import Model, Hydraulics, Policy, Store, WorkLimit

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'integration/macro-complete01'
RAW = Path('C:/Users/Veldh012/SWAP5-work/01a1d419-6607-7c12-b0dc-f8ae427e8330-3bef53d8/science03-coupled-path')


def problem(alpha=.5, smax=.03, n=1, moving=False):
    p = Parameters(alpha=alpha, smax=smax)
    return Problem(p, tuple(Wall((j+.5)/n, 1/n,
                   (((j+.5)/n if moving else 0., 2.),)) for j in range(n)))


def save(name, model, state):
    (RAW/(name+'.bin')).write_bytes(model.native(state))


def run():
    start = time.monotonic()
    RAW.mkdir(exist_ok=True)
    cases = []
    # Analytic solutions independently derived in sqrt(time).
    for alpha in (0., 1.):
        layout = problem(alpha)
        model = Model(layout, Hydraulics(conductivity=0.), .2, .15)
        p = layout.parameters
        a = p.wall_to_matrix*p.smax/(p.theta_s-p.theta_r)
        b = p.depth*p.wall_to_matrix*p.smax*((p.theta_s-.2)/(p.theta_s-p.theta_r))**alpha
        expected = .2+p.depth*p.wall_to_matrix*p.smax if alpha == 0 else (
            p.depth*p.theta_s+b-b/a+(.2-p.depth*p.theta_s+b/a)*math.exp(-a))
        errors = []
        for tolerance in (1e-8, 1e-10, 1e-12):
            final, info = model.advance(model.initial(), 1., Policy(atol=tolerance))
            error = abs(final.matrix-expected)
            errors.append(error)
            assert error < 20*tolerance, (alpha, tolerance, error)
            save(f'analytic-alpha{alpha}-tol{tolerance}', model, final)
        cases.append(dict(kind='analytic_sorption', alpha=alpha, expected=expected, errors=errors))
    model = Model(problem(smax=0.), Hydraulics(contact_coefficient=0.), .2, .15)
    h, p = model.hydraulic, model.problem.parameters
    c = 1/h.macro_area+1/(p.depth*h.retention_slope)
    equilibrium = (model.total/h.macro_area+p.theta_s/h.retention_slope)/c
    expected = equilibrium-(equilibrium-.2)*math.exp(-h.conductivity*c)
    final, info = model.advance(model.initial(), 1.)
    assert abs(final.matrix-expected) < 2e-10
    cases.append(dict(kind='analytic_Darcy', expected=expected, actual=final.matrix, diagnostics=info))
    # Finite stock and saturation are genuine localized events, not post-step caps.
    events = []
    for name, initial, water in [('EMPTY', .2, .005), ('SATURATION', .39, .03)]:
        model = Model(problem(alpha=0., smax=.1), Hydraulics(conductivity=0.), initial, water)
        state, info = model.advance(model.initial(), 1.)
        amount = min(water, .4-initial)
        exact_time = (amount/.04)**2
        assert len(info['events']) == 1 and info['events'][0]['kind'] == name
        assert abs(info['events'][0]['time']-exact_time) < 2e-11
        assert state.matrix == model.limit and abs(state.transfer-amount) < 1e-15
        assert abs(info['matrix_increment']+info['macro_increment']) < 1e-15
        assert state.patches[0].age == 1.
        save('event-'+name, model, state)
        events.append(dict(kind=name, expected_time=exact_time, actual=info['events'][0]))
    # Nonlinear common-state feedback, with a moving partial wall.
    rows = []
    for n, moving in [(1, False), (8, True), (32, True)]:
        model = Model(problem(n=n, moving=moving), Hydraulics(), .2, .15)
        states = []
        for tolerance in (1e-7, 1e-9, 1e-11, 1e-13):
            final, info = model.advance(model.initial(), 1., Policy(atol=tolerance))
            save(f'nonlinear-n{n}-tol{tolerance}', model, final)
            states.append(dict(tolerance=tolerance, state=asdict(final), diagnostics=info))
        assert abs(states[-1]['state']['matrix']-states[-2]['state']['matrix']) < 2e-8
        rows.append(dict(patches=n, moving=moving, refinements=states))
    # Actual deterministic refusal caused by declared numerical work, no fake host rejection.
    model = Model(problem(n=8, moving=True), Hydraulics(), .2, .15)
    store = Store(model)
    before = model.native(store.state)
    try:
        store.propose(1., Policy(max_evaluations=1))
    except WorkLimit as error:
        refusal = str(error)
    else:
        raise AssertionError('Expected real work refusal')
    assert model.native(store.state) == before
    (RAW/'refusal-before.bin').write_bytes(before)
    (RAW/'refusal-after.bin').write_bytes(model.native(store.state))
    store.commit(store.propose(.2))
    direct = Store(model, model.restore(before))
    direct.commit(direct.propose(.2))
    assert model.native(store.state) == model.native(direct.state)
    save('retry', model, store.state)
    save('direct-small', model, direct.state)
    proposal = store.propose(.3)
    store.reject(proposal)
    try:
        store.commit(proposal)
    except ValueError:
        pass
    else:
        raise AssertionError('Rejected proposal reuse')
    # Common stocks + mixed-age history survive one own native round trip.
    store.commit(store.propose(.5))
    checkpoint = model.native(store.state)
    (RAW/'checkpoint.bin').write_bytes(checkpoint)
    cold = Store(model, model.restore(checkpoint))
    for end in (.6, .75, .9, 1.):
        store.commit(store.propose(end))
        cold.commit(cold.propose(end))
        assert model.native(store.state) == model.native(cold.state)
    save('warm', model, store.state)
    save('cold', model, cold.state)
    refusals = {}
    guard = Store(model)
    proposal = guard.propose(.2)
    original_hydraulics = model.hydraulic
    model.hydraulic = replace(original_hydraulics, conductivity=.02)
    try:
        guard.commit(proposal)
    except ValueError as error:
        refusals['changed_live_physics'] = str(error)
    else:
        raise AssertionError('Changed live physics accepted')
    model.hydraulic = original_hydraulics
    altered_proposal = replace(proposal, state=replace(proposal.state, time=.3), end=.3)
    # Even knowledge of the public serialization/digest is not a valid new owner seal.
    altered_proposal = replace(altered_proposal, seal=hashlib.sha256(encoded(asdict(replace(altered_proposal,seal='')))).hexdigest())
    try:
        guard.commit(altered_proposal)
    except ValueError as error:
        refusals['resealed_forgery'] = str(error)
    else:
        raise AssertionError('Forged path accepted')
    assert model.native(guard.state) == model.native(model.initial())
    corrupt = bytearray(checkpoint); corrupt[-1] ^= 1
    altered = json.loads(checkpoint[40:]); altered['state']['macro'] += .001
    body = encoded(altered)
    bad_ledger = b'S3P00001'+hashlib.sha256(body).digest()+body
    for name, payload, target in [('checksum', bytes(corrupt), model),
                                  ('ledger', bad_ledger, model),
                                  ('foreign_physics', checkpoint, Model(problem(n=8, moving=True), Hydraulics(conductivity=.02), .2, .15))]:
        try:
            target.restore(payload)
        except ValueError as error:
            refusals[name] = str(error)
        else:
            raise AssertionError(name)
    report = dict(scope='Closed experimental common hydraulic/history owner. Prescribed wet/dry events, linear retention, constant conductivity, fixed geometry; no production admission.',
                  analytic_cases=cases, constrained_events=events, nonlinear_refinement=rows,
                  actual_work_refusal=refusal, refusal_native_unchanged=True, direct_smaller_retry_exact=True,
                  warm_cold_payload_exact=True, distinct_final_ages=len(set(x.age for x in store.state.patches)),
                  native_refusals=refusals, source_sha256=hashlib.sha256((Path(__file__).parent/'science03_coupled_path.py').read_bytes()).hexdigest(),
                  production_changes=False, seconds=time.monotonic()-start)
    assert report['seconds'] < 20
    (OUT/'SCIENCE03_COUPLED_PATH_QUALIFICATION.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('analytic_cases', 'nonlinear_refinement')}))


if __name__ == '__main__':
    run()
