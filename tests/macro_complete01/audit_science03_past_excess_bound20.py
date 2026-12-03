"""Read-only full-support positive-rule enclosure from captured Darcy ratios.

This consumes previously completed/partial source requests, not new model runs.
It does not select zero excess or change the source/locator contract.
"""
import json
from decimal import Decimal as D, localcontext
from run_science03_arrival_cold import sealed
from run_science03_cold_material import PREVIOUS

RAW = PREVIOUS.parent / 'past-excess-bound20'


def run():
    RAW.mkdir(exist_ok=True)
    capture = json.loads(sealed('SCIENCE03_ARRIVAL_EIGHT_VALUES_EVIDENCE.zip', 'cost/O0/record.json'))
    base = json.loads(sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip', 'raw/integrated32/O0-result.json'))
    lines = sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip', 'raw/integrated32/O0-input.txt').decode().splitlines()
    table = {}
    for line in base['runs'][0]['stdout'].splitlines():
        t = line.split()
        if t and t[0] == 'ARRIVAL_FMR_FRAME' and t[2] == '1':
            table[int(t[1])] = t[4:]
    cases = []
    with localcontext() as ctx:
        ctx.prec = 100
        B = lambda v: D.from_float(float(v))
        nq = int(lines[10]); assert nq == 24
        rule = [tuple(map(B, l.split())) for l in lines[11:11+nq]]
        assert all(w > 0 and -1 < x < 1 for x, w in rule)
        eps = B(2**-52)
        # Full write and direct half retry. Own-reader repeats are independent
        # preservation controls, not additional physical source requests.
        selected = (capture['runs'][0], capture['retry_runs'][1])
        for route, record in zip(('full', 'half'), selected):
            inputs = {}; outputs = {}; groups = {}
            for line in record['stderr'].splitlines():
                t = line.split()
                if not t: continue
                if t[0] == 'ARRIVAL8_INPUT': inputs[t[3]] = t
                if t[0] == 'ARRIVAL8_GROWN_SOURCE' and t[5] == 'T': outputs[t[2]] = t
                if t[0] == 'ARRIVAL8_DOMINANCE': groups.setdefault(t[1], []).append(t)
            for day, rows in groups.items():
                p = inputs[day]; now = B(day); origin = B(p[2])
                new_wet, kh, shape = map(B, p[4:7]); dc = 8*shape*kh/B(10)**2
                supports = []; total = D(0)
                for t in rows:
                    idx = int(t[2]); ratio = B(t[5]); begin, end, _, _, _, _, w0, w1 = map(B, table[idx])
                    speed = (w1-w0)/(end-begin); tau = now-end; gap = new_wet-w1
                    assert speed > 0 and tau > 0 and gap >= 0 and ratio >= 0
                    a = tau.sqrt(); b = (now-begin).sqrt(); width = b-a
                    # H=2uD*delta is nonnegative increasing. For every cut
                    # c<=b, each positive-rule node and the width grow with c.
                    # Hence Q_c(G+) <= (R-1)+ * Q_b(H), without an exactness
                    # assumption on the actual frozen floating quadrature.
                    darcy_rule = speed*width*sum(w/2 * 2*(a+width*(x+1)/2)*dc *
                        (gap+speed*((a+width*(x+1)/2)**2-tau)) for x, w in rule)
                    upper = max(ratio-1, D(0))*darcy_rule
                    # Conditional finite-arithmetic allowance: actual existing
                    # ratio certificate already includes its own padding. This
                    # additional factor covers the displayed elementary sum/map;
                    # it is not a formal IEEE/libm proof.
                    upper *= 1 + 256*nq*eps
                    total += upper
                    supports.append(dict(frame=idx,ratio_upper=t[5],certified_zero=t[4]=='T',
                        full_support_darcy_rule=str(darcy_rule),excess_upper=str(upper)))
                source = outputs.get(day)
                observed = B(source[11]) if source else None
                if observed is not None: assert observed <= total
                cases.append(dict(route=route,day=day,completed_source=source is not None,
                    supports=supports,captured_supports=len(rows),excess_upper=str(total),
                    observed_excess=str(observed) if observed is not None else None,
                    integrated_upper_cm=str((now-origin)*total),
                    integrated_observed_cm=str((now-origin)*observed) if observed is not None else None))
    assert len(cases)==4 and sum(c['completed_source'] for c in cases)==2
    result=dict(status='CONDITIONAL_POSITIVE_EXCESS_ENCLOSURE_FROM_EXISTING_RATIO_CERTIFICATES',cases=cases,
        derivation='If Phi<=R*D*delta on the whole physical support, Gplus<=(R-1)plus*H, H=2uDdelta. H and the positive quadrature width/node maps increase with cut c. Thus Q_c(Gplus)<=(R-1)plus*Q_b(H). Uses actual positive24weights, not Gaussian exactness or a fixed-cut perturbation assumption.',
        limitations='Existing captured ratios and finite Decimal100 arithmetic; not a new native outward-error certificate, source evaluation, accepted endpoint or quadrature accuracy proof. Partial requests cover only supports actually reached. Small positive contributions cannot be silently replaced by zero: any bounded-source route needs full source error, outer sign and same-state/mass propagation within unchanged limits.',
        original_periods_launched=0,automatic_integration_allowed=False,full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])
    for c in cases: print(c['route'],c['day'],c['captured_supports'],c['completed_source'],c['integrated_upper_cm'],c['integrated_observed_cm'])


if __name__ == '__main__': run()
