"""Independent continuum rising-front/history benchmark with actual inflow."""
from dataclasses import dataclass, asdict
import hashlib
import json
import math
from pathlib import Path
import time

from science03_contact_memory import encoded
from run_science03_coupled_path import RAW, OUT


@dataclass(frozen=True)
class Physics:
    area: float=.2
    inflow: float=.05
    sorption: float=.12
    peak: float | None=None


@dataclass(frozen=True)
class State:
    times: tuple[float,...]=(0.,)
    rates: tuple[float,...]=()
    level: float=0.
    macro: float=0.
    matrix_gain: float=0.


def kernel(age,p):
    if p.peak is None:return p.sorption*math.sqrt(age)
    cross=(p.sorption/(2*p.peak))**2
    return p.peak*age if age<=cross else p.sorption*math.sqrt(age)-p.sorption**2/(4*p.peak)


def validate(state,p):
    if not all(math.isfinite(x) and x>0 for x in (p.area,p.inflow,p.sorption)):
        raise ValueError('Abel physical parameters')
    if p.peak is not None and not(math.isfinite(p.peak) and p.peak>0):
        raise ValueError('Abel peak')
    if len(state.times)!=len(state.rates)+1 or state.times[0]!=0.:
        raise ValueError('Abel history shape')
    if any(not math.isfinite(x) or x<0 for x in (*state.times,*state.rates,state.level,state.macro,state.matrix_gain)):
        raise ValueError('Abel state bounds')
    if any(b<=a for a,b in zip(state.times,state.times[1:])):
        raise ValueError('Abel time order')
    level=sum(v*(b-a) for v,a,b in zip(state.rates,state.times,state.times[1:]))
    if abs(state.level-level)>2e-14 or abs(state.macro-p.area*level)>2e-14:
        raise ValueError('Abel stock/history')
    if abs(state.matrix_gain+state.macro-p.inflow*state.times[-1])>2e-14:
        raise ValueError('Abel water ledger')


def advance(old,end,p,budget=4096):
    validate(old,p)
    if not math.isfinite(end) or end<=old.times[-1]:raise ValueError('Abel end time')
    if len(old.rates)+1>budget:raise RuntimeError('Declared Abel history-work limit')
    previous=sum(v*(kernel(end-a,p)-kernel(end-b,p)) for v,a,b in zip(old.rates,old.times,old.times[1:]))
    dt=end-old.times[-1]
    rate=(p.inflow-previous)/(p.area+kernel(dt,p))
    if rate<0:raise ValueError('Outside monotone rising-front scope')
    level=old.level+rate*dt
    macro=p.area*level
    state=State(old.times+(end,),old.rates+(rate,),level,macro,p.inflow*end-macro)
    validate(state,p)
    residual=p.area*rate+previous+rate*kernel(dt,p)-p.inflow
    if abs(residual)>2e-14:raise RuntimeError('Abel common-path balance residual')
    return state,residual


def analytic(t,p):
    if p.peak is not None:raise ValueError('Analytic reference is uncapped')
    b=p.sorption*math.sqrt(math.pi)/(2*p.area)
    erfcx=math.exp(b*b*t)*math.erfc(b*math.sqrt(t))
    level=p.inflow/p.area*(2*math.sqrt(t)/(b*math.sqrt(math.pi))+(erfcx-1)/(b*b))
    velocity=p.inflow/p.area*erfcx
    return level,velocity


def native(state,p):
    validate(state,p)
    body=encoded(dict(physics=asdict(p),state=asdict(state)))
    return b'S3A00001'+hashlib.sha256(body).digest()+body


def restore(payload,p):
    if len(payload)<40 or len(payload)>4000000 or payload[:8]!=b'S3A00001':raise ValueError('Abel format')
    if hashlib.sha256(payload[40:]).digest()!=payload[8:40]:raise ValueError('Abel checksum')
    d=json.loads(payload[40:])
    if d['physics']!=asdict(p):raise ValueError('Abel physics')
    s=d['state'];state=State(tuple(s['times']),tuple(s['rates']),s['level'],s['macro'],s['matrix_gain'])
    validate(state,p)
    return state


def run():
    start=time.monotonic();p=Physics();exact,velocity=analytic(1.,p);rows=[]
    for n in (8,16,32,64,128,256,512,1024,2048):
        state=State();residuals=[]
        for j in range(n):state,r=advance(state,(j+1)/n,p);residuals.append(abs(r))
        error=abs(state.level-exact)
        rows.append(dict(steps=n,level=state.level,analytic_level=exact,error=error,
                         final_rate=state.rates[-1],analytic_final_rate=velocity,
                         macro=state.macro,matrix_gain=state.matrix_gain,max_balance_residual=max(residuals)))
        (RAW/('abel-n'+str(n)+'.bin')).write_bytes(native(state,p))
    assert all(a['error']>b['error'] for a,b in zip(rows,rows[1:]))
    assert rows[-1]['error']<2e-5
    warm=State()
    for j in range(32):warm,_=advance(warm,(j+1)/64,p)
    checkpoint=native(warm,p);(RAW/'abel-checkpoint.bin').write_bytes(checkpoint)
    cold=restore(checkpoint,p);before=native(cold,p)
    try:advance(cold,.6,p,budget=1)
    except RuntimeError as error:refusal=str(error)
    else:raise AssertionError('Expected real history-work refusal')
    assert native(cold,p)==before
    retry,_=advance(cold,.51,p);direct,_=advance(restore(before,p),.51,p)
    assert native(retry,p)==native(direct,p)
    for label,s in [('before',cold),('refused',cold),('retry',retry),('direct',direct)]:
        (RAW/('abel-'+label+'.bin')).write_bytes(native(s,p))
    for j in range(32,64):warm,_=advance(warm,(j+1)/64,p);cold,_=advance(cold,(j+1)/64,p)
    assert native(warm,p)==native(cold,p)
    for label,s in [('warm',warm),('cold',cold)]: (RAW/('abel-'+label+'.bin')).write_bytes(native(s,p))
    capped=Physics(peak=1000.);state=State()
    for j in range(256):state,_=advance(state,(j+1)/256,capped)
    (RAW/'abel-capped.bin').write_bytes(native(state,capped))
    assert state.macro>0 and state.matrix_gain>0
    report=dict(scope='Continuous rising material wall and active external supply in an initially empty reservoir. Alpha0/zero Darcy analytical Volterra reference, not original SWAP qualification.',
                physics=asdict(p),refinement=rows,initial_total_absorption_rate=0.,
                exact_level=exact,exact_final_velocity=velocity,exact_total_absorption_rate=p.inflow-p.area*velocity,
                native_exact=True,real_work_refusal=refusal,direct_smaller_retry_exact=True,
                cap1000=dict(level=state.level,macro=state.macro,matrix_gain=state.matrix_gain),
                point_patch_capped_counterexample=dict(inflow=.05,patch_weight=1/128,cap=1000.,initial_new_patch_rate=1000/128,
                    finding='New point-patch rate7.8125 exceeds inflow0.05; do not extend the receding point-switch algorithm to rising fronts without a continuum/contact law.'),
                seconds=time.monotonic()-start)
    assert report['seconds']<20
    (OUT/'SCIENCE03_RISING_ABEL_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(exact_level=exact,last_error=rows[-1]['error'],native_exact=True,seconds=report['seconds'])))


if __name__=='__main__':run()
