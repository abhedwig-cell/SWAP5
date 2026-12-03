"""Independent complete fixed-source enclosure; no accepted host step inferred."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from audit_science03_young14_coarse_darcy import one as derivative_proof
ROOT=PREVIOUS.parent;INPUT=ROOT/'young14-enclosure';RAW=ROOT/'young14-young-range';RAW.mkdir(exist_ok=True)
B=lambda s:D.from_float(float(s))

def one(opt):
    start=time.monotonic();proof=derivative_proof(opt);work=proof['work']
    def pay(n=1):
        nonlocal work
        work+=n
        if work>20000:raise RuntimeError('independent source budget')
    unit=json.loads((ROOT/'young14-enclosure-unit'/(opt+'-result.json')).read_text())
    point=json.loads((INPUT/(opt+'-result.json')).read_text())
    assert unit['trial']['returncode']==point['trial']['returncode']==0 and max(unit['trial']['seconds'],point['trial']['seconds'])<20
    native=next(l.split()[1:] for l in unit['trial']['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_UNIT'))
    assert native==['T','1','11874','25','0','young-cut']
    raw_values=next(l.split()[1:] for l in unit['trial']['stdout'].splitlines() if l.startswith('STATIC_SEED_SOURCE_VALUES'))
    values=list(map(B,raw_values[:6]))
    # No old cut was solved: its existing huge minimum-margin sentinel is
    # unused, and this compiler prints its exponent without the letter E.
    old=json.loads((ROOT/'young14-old-guard'/(opt+'-result.json')).read_text());ls=[x.split() for x in old['trial']['stderr'].splitlines()]
    vals=list(map(B,next(x[6:] for x in ls if x and x[0]=='GROWING_YOUNG_INPUT')))
    h,hp,begin,now,oldwet,wet,d0,d,alpha,normal,gamma,A,Dcoef,base,T,Lold,Lnew,M2,M2b,margin,H,diam,C,Mref,K,shape,parallel,smax=vals
    frames=[list(map(B,x[4:])) for x in ls if x and x[0]=='GROWING_YOUNG_FRAME'];positive=[f for f in frames if f[-1]>f[-2]]
    q=[tuple(map(B,x[1:])) for x in ls if x and x[0]=='GROWING_YOUNG_SOURCE_RULE']
    flux=[tuple(map(B,x[1:])) for x in ls if x and x[0]=='GROWING_YOUNG_FLUX_RULE'];assert len(flux)==24
    ts=B((ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines()[0].split()[1])
    epoch=frames[0][0];width0=frames[0][-2];seed=gamma/Mref*smax/normal**alpha
    initial=seed*(ts-frames[0][2])**alpha*width0
    def clock(t):
        pay();v=initial*(t-epoch).sqrt()
        for f in positive:
            t0,t1,th0,th1=f[:4]
            if t<=t0:break
            span=t1-t0;elapsed=min(t,t1)-t0;width=(f[-1]-f[-2])*elapsed/span
            for x,w in q:
                pay();u=(x+1)/2;gap=ts-th0+((ts-th1)-(ts-th0))*elapsed/span*(1-u*u)
                v+=seed*width*w*u*gap**alpha*(t-min(t,t1)+elapsed*u*u).sqrt()
        return v
    dt=now-begin;Tind=clock(now);M=D(proof['global_clock_derivative_upper']);eps=D(2)**-52
    time_pad=8*eps*max(1,abs(now));clock_pad=128*eps/(1-128*eps)*abs(Tind)+M*time_pad
    speed=(wet-oldwet)/dt;cut=dt.sqrt()
    cut_margin=Dcoef*base-A*alpha*cut*M*d**(alpha-1);assert cut_margin>0
    edge=A*(d+Tind-clock(begin))**alpha-2*cut*Dcoef*(base+speed*dt)
    assert edge>4*A*alpha*(d-2*clock_pad)**(alpha-1)*clock_pad
    young=D(0)
    for x,w in flux:
        pay();u=cut*(x+1)/2;birth=max(begin,min(now,now-u*u));gap=d+Tind-clock(birth)
        G=A*gap**alpha-2*u*Dcoef*(base+speed*u*u);assert G>0
        young+=speed*cut*w*G/2
    young_error=speed*cut*A*alpha*(d-2*clock_pad)**(alpha-1)*2*clock_pad
    def inherited(Tvalue):
        phi=A*(d+Tvalue)**alpha/(2*(now-epoch).sqrt())
        e1=phi-Dcoef*(hp-h-width0);e0=e1-Dcoef*width0
        return width0*e0+Dcoef*width0**2/2 if e0>=0 else max(D(0),e1)**2/(2*Dcoef)
    initial_lo=inherited(Tind-clock_pad);initial_hi=inherited(Tind+clock_pad)
    W=sum(w for x,w in flux);WX=sum(w*x for x,w in flux);Qfac=max(D(1),(W+abs(WX))/2)*(1+512*eps)
    pay(len(flux))
    E=D('8e-15')+2*M*time_pad+256*eps*(abs(Tind)+D('8e-15'))
    g_upper=A*(d+M*dt+E)**alpha*(1+512*eps)
    g_lower=max(D(0),A*max(D(0),d-E)**alpha-2*cut*Dcoef*(base+speed*dt))
    lower_young=speed*cut*g_lower*min(D(1),W/2)*(1-512*eps)
    upper_young=speed*cut*g_upper*max(D(1),W/2)*(1+512*eps)
    assert lower_young<=young-young_error<=young+young_error<=upper_young
    proposed_mid=(lower_young+upper_young)/2;proposed_error=(upper_young-lower_young)/2
    combined_amount=dt*(values[4]+proposed_error)
    assert combined_amount<D('2e-15')

    past_upper=D(0);boxes=[]
    for f,envelope in zip(positive[:-1],proof['old_Darcy_envelopes']):
        pay()
        if envelope['strictly_Darcy']:continue
        span=f[1]-f[0];v=(f[-1]-f[-2])/span;extent=f[-1]-f[-2]
        upper_base=hp-h-f[-2]+2*v*time_pad+256*eps*(abs(hp)+abs(h)+abs(f[-1]))
        bound=(extent+2*v*time_pad)*(D(envelope['ratio_upper'])-1)*Dcoef*upper_base*Qfac*(1+512*eps)
        past_upper+=bound;boxes.append(dict(begin=str(f[0]),end=str(f[1]),upper_excess_rate=str(bound)))
    assert len(boxes)==2
    darcy=Dcoef*wet*(hp-h-wet/2)
    lower=darcy+initial_lo+young-young_error;upper=darcy+initial_hi+young+young_error+past_upper
    arithmetic=256*eps*max(abs(lower),abs(upper))
    assert values[0]-values[4]-arithmetic<=lower<=upper<=values[0]+values[4]+arithmetic
    assert abs(values[3]-young)<=young_error+arithmetic
    host=point['trial']['stdout'];assert '20001' in host and 'work-limit' in host
    assert 'FMR_SOURCE        20001           9 work-limit' in host
    assert point['initial_owner_sha256']==point['result_owner_sha256']
    assert point['capture_sha256']==unit['component_owner_sha256']
    elapsed=time.monotonic()-start;assert elapsed<20
    return dict(native_source=native,source_rate=str(values[0]),reported_rate_error=str(values[4]),
        error_amount_cm=str(dt*values[4]),independent_rate_interval=list(map(str,(lower,upper))),
        ordinary_fixed_input_arithmetic_allowance=str(arithmetic),young_rate=str(young),young_error=str(young_error),
        young_cut_margin=str(cut_margin),young_endpoint_positive_margin=str(edge),past_excess_upper=str(past_upper),boxes=boxes,
        whole_step_refusal='20001workafter9completed sources; exact accepted owner/no candidate',
        capture_sha256=point['capture_sha256'],young_enclosure=list(map(str,(lower_young,upper_young))),young_midpoint=str(proposed_mid),young_error_bound=str(proposed_error),combined_source_error_amount_cm=str(combined_amount),work=work,seconds=elapsed)

def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    result=dict(status='INDEPENDENT_CURRENT_BORN_RANGE_CONTRACT_CONTAINS_FULL_YOUNG_RULE_WITHIN_UNCHANGED_ROW_GATE',profiles=profiles,
        scope='Original exact captured nonlinear point, nonzero static initial seed, physical max law and frozen8/24rules. O0checked/trapped/O2exact, public module bytes exact. Whole-support Darcy proofs24, two positive excess boxes with explicit midpoint/outward uncertainty; inherited analytic primitive and young full-positive quadrature retained. Complete standalone source fits11874work; not a reset/pooling of host proposal budget.',
        oracle='Independent Decimal100chronological clock/envelope proof plus separate24node young integral and inherited analytic max bracket encloses complete source. Positive old quadrature at any cut is bounded by the widened support measure and max(1,(sumw+abs(sumw*x))/2); no omitted positive cohort, dropped flux or hidden uncertainty. Reported rate error plus separately stated ordinary fixed-input arithmetic allowance contains the independent source interval. Conditional arithmetic/library/frozen-source proof, not formalIEEE/globalODEadmission.',
        negative='Original private seed-only and coarse exact-cut source/host budget refusals retained. New host route progresses2->9completed sources but still refuses20001and preserves full native owner/no candidate. No accepted step14, time convergence or full application claim.',
        next='Implement only a private current-born range envelope after existing cache binding and current/old support proofs. Publish midpoint and full outward uncertainty only when combined amount fits original2e-15source gate; retain original young integration otherwise, all actual work charged. Validate native bounds/oracle, negative precision/age/weight/clock cases and whole coupled proposal before any integration/trajectory claim.',
        young_contract='For G(u)=A*gap(u)^alpha-2uD(base+speed*u**2), raw gap lies between d-E and d+Mdt+E over the complete current root-age support. Positive base/D/speed makes0..phiupper a universal positive-part enclosure. A strictly positive lower endpoint bound proves allGpositiveandfullcut, giving a corresponding full-measure lower integral. Otherwise use0lower. Arbitrary positive flux weights scale constant bounds by sumw/2, conservatively widened for continuous and actual quadrature targets. Do not waive current monotonicity/cache/source/physical phase gates, hide midpoint bias, drop flux or increase tolerance.',
        implementation_pending=True,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('work',a['work'],'combined_source_error_amount',a['combined_source_error_amount_cm'],'young_interval',a['young_enclosure'])

if __name__=='__main__':run()
