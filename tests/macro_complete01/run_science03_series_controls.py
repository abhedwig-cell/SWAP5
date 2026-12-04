"""Genuine series work refusal, fresh recovery and binomial coefficient control."""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_series import CurrentGroupSeries
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
from derive_science03_pooled_outer_enclosure import Unsupported
RAW=PREVIOUS.parent/'current-group-series'
def run():
    mp.mp.dps=75;native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);data=input.read_bytes()
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout']
    selected=json.loads((RAW/'selected-003.json').read_text());first=selected['cases'][0]
    root=quad(rows(native['runs']['phi']['stdout'],'PROFILE_DETAIL')[0][4]);delta=root*root;controls=[]
    for cap,label in ((5591,'last-coefficient'),(5774,'last-query-piece')):
        started=time.monotonic();s=CurrentGroupSeries.__new__(CurrentGroupSeries);failure=None
        try:
            CurrentGroupSeries.__init__(s,data,text,cap)
            s.o.pay();s.evaluate_delta(delta)
        except RuntimeError as exc:failure=str(exc)
        assert failure=='work limit' and s.o.work==cap+1 and not s.ready
        try:s.evaluate_delta(delta);raise AssertionError('failed context used')
        except Unsupported as exc:assert str(exc)=='unprepared series'
        assert s.o.work==cap+1
        controls.append(dict(label=label,cap=cap,work=s.o.work,reason=failure,seconds=time.monotonic()-started,no_value_returned=True,failed_context_refused=True))
    for label in ('direct','fresh-recovery'):
        started=time.monotonic();s=CurrentGroupSeries(data,text);s.o.pay();value,error=s.evaluate_delta(delta)
        assert str(value)==first['value'] and str(error)==first['allowance']
        if label=='direct':pair=(value,error)
        else:assert pair==(value,error)
        controls.append(dict(label=label,value=str(value),allowance=str(error),work=s.o.work,seconds=time.monotonic()-started))
    started=time.monotonic();s=CurrentGroupSeries(data,text);checks=[];alpha=s.cfg[3]
    for domain in s.new:
        a,c,g=(domain[k].c for k in ('a','c','g'))
        for n in range(9):
            expected=mp.mpf(0)
            for j in range(n+1):
                s.o.pay();h=mp.binomial(mp.mpf('.5'),j)*g**j;f=mp.mpf(0);nn=n-j
                for k in range(nn+1):
                    for _ in range(3):s.o.pay()
                    f+=mp.binomial(alpha,k)*(-a)**k*(nn-k+1)*c**(nn-k)
                expected+=h*f*mp.beta(nn+1,mp.mpf('.5'))/2
            p=domain['p'][n];difference=abs(expected-p.c);assert difference<=p.r
            checks.append(dict(domain=len(checks)//9+1,n=n,difference=str(difference),allowance=str(p.r)))
    controls.append(dict(label='independent-binomial-beta-coefficients',checks=checks,work=s.o.work,seconds=time.monotonic()-started))
    # Separate physical definition of T'(q), integrating in root age rather
    # than evaluating the new production coefficient recurrence.
    ts,tr,sm,alpha,H,diam,p1,p2,M=s.cfg;frame=s.o.groups[-1][0]
    gamma=mp.sqrt(1-sum(frame['c1'])/H);production=mp.mpf(0);quadrature_error=mp.mpf(0)
    for pref in s.old:s.o.pay();production+=pref*gamma/(2*mp.sqrt(s.q))
    for d,domain in enumerate(s.new):
        A,B,C,D=map(lambda x:mp.mpf(x.numerator)/x.denominator,s.context.raw[-1][2][d])
        def integrand(r):
            s.o.pay();born=s.q-r*r;f=(born-s.t0)/s.span
            theta=frame['th0']+f*(frame['th1']-frame['th0'])
            S0=sm*((ts-theta)/(ts-tr))**alpha
            return S0*(B*C-A*D)/(s.span*(C+f*D)**2)
        v,e=mp.quad(integrand,[0,mp.sqrt(domain['Lq'])],method='tanh-sinh',error=True,maxdegree=6)
        pref=gamma*4*(p1,p2)[d]/diam*H/M;production+=pref*v;quadrature_error+=abs(pref)*e
    delta=mp.mpf('1e-400');v,e=s.evaluate_delta(delta);difference=abs(v/delta-production)
    assert difference<=e/delta+quadrature_error
    controls.append(dict(label='independent-root-age-production-limit',production=str(production),production_quadrature_estimate=str(quadrature_error),
        series_tiny_value=str(v),series_tiny_allowance=str(e),difference=str(difference),work=s.o.work,seconds=time.monotonic()-started))
    assert all(c['seconds']<20 and c['work']<=20001 for c in controls) and input.read_bytes()==data
    result=dict(status='SERIES_REAL_BUDGET_REFUSAL_FRESH_RECOVERY_AND_BINOMIAL_CONTROL_PASS',controls=controls,
        input_sha256=sha(input),record_sha256=sha(record),source_sha256=sha(__file__),component_sha256=sha(Path(__file__).with_name('science03_current_group_series.py')),
        scope='Independent arithmetic helper refusal/recovery only, not a physical accepted/rejected step or native restart.',original_periods_launched=0,full_macro_goal_achieved=False)
    i=1
    while (RAW/f'controls-{i:03d}.json').exists():i+=1
    (RAW/f'controls-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n')
    for name in ('run_science03_series_controls.py','science03_current_group_series.py'):
        p=Path(__file__).with_name(name);(RAW/('source-'+sha(p)+'.py')).write_bytes(p.read_bytes())
    print(result['status']);print([(c['label'],c['work']) for c in controls])
if __name__=='__main__':run()
