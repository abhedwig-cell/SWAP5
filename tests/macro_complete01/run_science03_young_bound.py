"""Frozen-source clock proof at the actual shorter FMR refusal; no field run."""
import json
import math
import os
import shutil
import sys
from decimal import Decimal as D, localcontext
from pathlib import Path
import run_science03_arrival_cold as cold
from run_science03 import REPO, sha,COMPILER,command
from run_science03_geometry import RES

RAW=cold.RAW.parent/'young-bound-diagnostic'


def freeze():
    dest=RAW/'before';dest.mkdir(exist_ok=False)
    source=REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90'
    shutil.copyfile(source,dest/source.name)
    for opt in ('O0','O2'):
        build=json.loads((RAW/(opt+'-build.json')).read_text())
        shutil.copyfile(build['executable'],dest/(opt+'.exe'))
        assert sha(dest/(opt+'.exe'))==build['executable_sha256']
        for suffix in ('build','result','progress'):
            shutil.copyfile(RAW/(opt+'-'+suffix+'.json'),dest/(opt+'-'+suffix+'.json'))


def audit():
    out={};diagnostics=[]
    with localcontext() as ctx:
        ctx.prec=80
        B=lambda x:D.from_float(float(x))
        for opt in ('O0','O2'):
            result=json.loads((RAW/'before'/(opt+'-result.json')).read_text())
            rows=[s.split() for r in result['runs'] for s in r['stderr'].splitlines()]
            lines=[s for s in rows if s and s[0].startswith('GROWING_YOUNG')]
            diagnostics.append(lines)
            assert next(s[1] for s in lines if s[0]=='GROWING_YOUNG_REFUSAL')=='clock-monotonicity'
            v=list(map(B,next(s[6:] for s in lines if s[0]=='GROWING_YOUNG_INPUT')))
            rule=[tuple(map(B,s[1:])) for s in lines if s[0]=='GROWING_YOUNG_SOURCE_RULE']
            d0,d,alpha=v[6:9];delta=d-d0
            assert 0<d<d0 and 0<alpha<=1
            q0=sum(w*((x+1)/2)**2*D('1.5')*d0**alpha for x,w in rule)
            terms=[]
            for x,w in rule:
                u=(x+1)/2;q=1-u*u;z=d0+delta*q
                terms.append(w*u*u*(D('1.5')*z**alpha+alpha*delta*q*z**(alpha-1)))
            q1=sum(terms)
            allowance=128*B(sys.float_info.epsilon)*(abs(q0)+sum(map(abs,terms)))
            assert q1>allowance and q0>q1
            # Q'(r)=sum w*u²*alpha*delta*q*z^(alpha-2)*
            # [2.5*d0+(alpha+1.5)*delta*r*q]. The bracket is positive
            # on all r in [0,1] for 0<alpha<=1 and d0,d>0. Thus the
            # endpoint bounds follow algebraically, not from sampled r.
            lower_bracket=min(D('2.5')*d0+(alpha+D('1.5'))*delta*(1-((x+1)/2)**2) for x,w in rule)
            assert lower_bracket>0
            dt=v[3]-v[2]
            young_upper=v[10]/v[23]*((v[5]-v[4])/dt)*dt.sqrt()*v[27]/v[9]**alpha*(q0+allowance)
            cut=v[12]*v[13]-v[11]*alpha*dt.sqrt()*(v[15]+young_upper)*d**(alpha-1)
            assert v[19]<0 and cut>0
            out[opt]=dict(deficit_begin=str(d0),deficit_end=str(d),old_margin=str(v[19]),
                shape_lower=str(q1-allowance),shape_upper=str(q0+allowance),
                positive_derivative_bracket=str(lower_bracket),young_clock_upper=str(young_upper),cut_margin=str(cut),
                invocation_seconds=[r['seconds'] for r in result['runs']])
    assert diagnostics[0]==diagnostics[1]
    result=dict(status='ACTUAL_REFUSAL_IS_OVERLY_COARSE_CLOCK_BOUND',profiles=out,
        diagnostic_profiles_exact=True,
        source_law='Tyoung(t)=C*v_growth*t^(3/2)*sum(w*u²*(d0+(d1-d0)*(t/dt)*(1-u²))^alpha)',
        proof_scope='Frozen positive source rule, positive endpoint deficits, 0<alpha<=1. Algebraic monotonicity plus Decimal80 endpoint check; not a global IEEE/libm or physical quadrature certificate.',
        original_periods_launched=0,full_macro_goal_achieved=False)
    (RAW/'bound-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])


def replay(opt):
    result=json.loads((RAW/'before'/(opt+'-result.json')).read_text())
    rows=[s.split() for r in result['runs'] for s in r['stderr'].splitlines()]
    v=next(s[6:] for s in rows if s and s[0]=='GROWING_YOUNG_INPUT')
    frames=[s[4:] for s in rows if s and s[0]=='GROWING_YOUNG_FRAME']
    source=[s[1:] for s in rows if s and s[0]=='GROWING_YOUNG_SOURCE_RULE']
    flux=[s[1:] for s in rows if s and s[0]=='GROWING_YOUNG_FLUX_RULE']
    folder=Path(RES[opt]['path'])/'worker-science03-young-bound';folder.mkdir(exist_ok=True)
    probe=Path(__file__).with_name('science03_young_bound_probe.f90')
    sources=[REPO/'src/runtime/mod_macropore_continuation_state.f90',
        REPO/'src/process/macropore/mod_macropore_material_reference.f90',
        REPO/'src/process/macropore/mod_macropore_history_reference.f90',
        REPO/'src/process/macropore/mod_macropore_material_age_cache.f90',
        REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90',probe]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'replay.exe'
    compiled=command([COMPILER,*flags,*sources,'-o',exe],folder)
    record=dict(compile=compiled,source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources})
    (RAW/(opt+'-replay-build.json')).write_text(json.dumps(record,indent=2)+'\n')
    assert compiled['returncode']==0,compiled
    # Original captured values; theta_s/r from the literal original fixture.
    head=[v[3],'0',v[14],v[20],v[21],v[23],repr(.405),repr(.055),v[27],v[8],'1']
    data=[[str(len(frames)),str(len(source)),str(len(flux))],head,[v[0],v[1],v[24],v[25],v[26]],*source,*frames,*flux]
    path=RAW/(opt+'-replay-input.txt');path.write_text('\n'.join(' '.join(r) for r in data)+'\n')
    run=command([exe,path],folder)
    record.update(native=run,executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(path))
    (RAW/(opt+'-replay-result.json')).write_text(json.dumps(record,indent=2)+'\n')
    assert run['returncode']==0,run
    print(run['stdout'])


def oracle(opt):
    before=json.loads((RAW/'before'/(opt+'-result.json')).read_text())
    rows=[s.split() for r in before['runs'] for s in r['stderr'].splitlines()]
    v=next(s[6:] for s in rows if s and s[0]=='GROWING_YOUNG_INPUT')
    frames=[s[4:] for s in rows if s and s[0]=='GROWING_YOUNG_FRAME']
    source=[s[1:] for s in rows if s and s[0]=='GROWING_YOUNG_SOURCE_RULE']
    flux=[s[1:] for s in rows if s and s[0]=='GROWING_YOUNG_FLUX_RULE']
    after=json.loads((RAW/'after'/(opt+'-result.json')).read_text())
    trials=[s.split() for r in after['runs'] for s in r['stderr'].splitlines() if s.startswith('MATERIAL_INTERVAL_DIAGNOSTIC')]
    unsat=[s for s in trials if s[1]=='0' and float(s[9])<0]
    assert len(unsat)==1,unsat
    native=json.loads((RAW/(opt+'-replay-result.json')).read_text())
    replay_values=native['native']['stdout'].splitlines()[0].split()
    # Prefix of the replay record is followed by the five reported reals.
    expected_trial=D(replay_values[-2])
    folder=Path(RES[opt]['path'])/'worker-science03-young-bound'
    exe=folder/'oracle.exe'
    sources=[Path(__file__).with_name('science03_reference_gauss.f90'),Path(__file__).with_name('science03_growing_exchange_oracle.f90')]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    compiled=command([COMPILER,*flags,*sources,'-o',exe],folder)
    assert compiled['returncode']==0,compiled
    cases={}
    for label in ('refused-trial','successful-first-half'):
        head=[v[3],'0',v[14],v[20],v[21],v[23],repr(.405),repr(.055),v[27],v[8],'1']
        f=[list(r) for r in frames]
        flow=[v[0],v[1],v[24],v[25],v[26],'0','0','0','0','0','0',repr(float(v[3])-float(v[2]))]
        expected=expected_trial
        if label=='successful-first-half':
            a=list(map(float,unsat[0][3:]))
            assert a[0]==float(v[2]) and a[1]==float(v[3])
            head[0]=repr(a[1]);f[-1][3]=repr(a[8]);f[-1][9]=repr(a[12]/.05)
            flow[0]=repr(a[6]);flow[1]=f[-1][9];expected=D(unsat[0][17])
        data=[['1',str(len(f)),str(len(source)),'0'],head,['1'],*source]
        for frame in f:data.extend([frame[:4],[frame[4],frame[5],frame[8],frame[9]]])
        data.extend([flow,[str(len(flux))],*flux])
        path=RAW/(opt+'-'+label+'-oracle-input.txt');path.write_text('\n'.join(' '.join(r) for r in data)+'\n')
        run=command([exe,path],folder)
        assert run['returncode']==0,run
        tok=run['stdout'].split();assert len(tok)==10,tok
        error=abs(D(tok[7])-expected)
        fp_allowance=8*D.from_float(math.ulp(float(expected)))
        assert error<fp_allowance,(label,error,tok,expected)
        if label=='refused-trial':
            assert abs(D(tok[6])-D(replay_values[-1]))<D('2e-20')
        cases[label]=dict(native=run,source_work=int(tok[0]),cut_iterations=int(tok[1]),rate_error=str(error),
            expected_rate=str(expected),eight_ulp_rate_allowance=str(fp_allowance),input_sha256=sha(path),scope='Independent real128 source/cut only, eight-ULP binary64 rate comparison. Original native residual gates unchanged; oracle dummy row balances are not convergence evidence.')
    result=dict(compile=compiled,source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources},
        executable=str(exe),executable_sha256=sha(exe),cases=cases)
    (RAW/(opt+'-oracle-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,'REAL128_ACTUAL_TRIAL_AND_SUCCESSFUL_HALF_SOURCE_PASS')


if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze();audit()
    elif sys.argv[1]=='replay':replay(sys.argv[2])
    elif sys.argv[1]=='oracle':oracle(sys.argv[2])
    else:
        opt=sys.argv[1];cold.RAW=RAW/'after';cold.RAW.mkdir(exist_ok=True)
        os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
        cold.build(opt);cold.route(opt)
