"""Independent real128 closed clock and selected saturated time convergence."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03_closed_fill_phase import setup,RAW,PhaseSession
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-closed-phase-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    src=Path(__file__).with_name('science03_closed_phase_reference.f90')
    gauss=src.with_name('science03_reference_gauss.f90');exe=folder/'reference.exe'
    recipe=command([COMPILER,*flags,gauss,src,'-o',exe],folder)
    result=dict(recipe=recipe,source_sha256=sha(src),gauss_sha256=sha(gauss),compiler_sha256=sha(COMPILER),executable=str(exe))
    if recipe['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-reference-build.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert recipe['returncode']==0,result


def child(opt):
    begin=time.monotonic();owner,_=setup(opt);native=RAW/(opt+'-fill-direct.bin');state=owner.restore(native.read_bytes())
    hist=state.closed.history;a=hist.anchor;identity=owner.reference.identity();seed=owner.reference.seed
    rows=[(state.time,a.time,a.reference,owner.reference.gamma,seed.smax,seed.alpha,seed.range,.405,owner.E,state.macro/.05,1/1024),
        (len(a.cohorts),len(hist.future),len(identity['old_source_quadrature']),len(identity['quadrature']))]
    keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
    rows+=[tuple(getattr(b,k) for k in keys) for b in a.cohorts]
    rows+=[tuple(getattr(b,k) for k in ('begin','end','theta0','theta1','left','right')) for b in hist.future]
    rows+=list(identity['old_source_quadrature'])+list(identity['quadrature'])
    def number(x):return str(Decimal.from_float(x)) if isinstance(x,float) else str(x)
    path=RAW/(opt+'-reference-input.txt');path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    build=json.loads((RAW/(opt+'-reference-build.json')).read_text());assert sha(build['executable'])==build['executable_sha256']
    process=subprocess.run([build['executable'],str(path)],capture_output=True,text=True,timeout=20)
    output=dict(optimization=opt,returncode=process.returncode,stdout=process.stdout,stderr=process.stderr,
        source_native_sha256=sha(native),source_sha256=sha(Path(__file__)))
    (RAW/(opt+'-reference-result.json')).write_text(json.dumps(output,indent=2)+'\n')
    assert process.returncode==0,output
    values=list(map(Decimal,process.stdout.split()));assert len(values)==17
    closed,ode=values[:2];avf=values[2:6];errors=values[6:10];time_error=values[10:12];ratios=values[12:15]
    assert abs(closed-Decimal.from_float(state.closed.theory))<Decimal('1e-18')
    assert all(Decimal('3.9')<r<Decimal('4.1') for r in ratios)
    assert max(map(abs,time_error))<Decimal('1e-21')
    assert values[-2]==128 and values[-1]<=20000
    own=[]
    for n in (1,2,4,8):
        session=PhaseSession(owner,state);work=[]
        for step in range(1,n+1):
            proposal=session.propose(state.time+(1/1024)*step/n);work.append(proposal[1]['work']);session.commit(proposal)
        own.append(dict(steps=n,macro=session.state.macro,work=work,
            difference_from_native_avf=str(Decimal.from_float(session.state.macro)-avf[len(own)]),
            physical_wet_frames=len(session.state.wet_saturated),closed_epoch_unchanged=session.state.closed==state.closed))
        assert abs(Decimal(own[-1]['difference_from_native_avf']))<Decimal('2e-14')
    output.update(status='SELECTED_CLOSED_CLOCK_AND_SATURATED_REFERENCE_PASSED',seconds=time.monotonic()-begin,
        closed_counter_difference=str(closed-Decimal.from_float(state.closed.theory)),continuous_macro=str(ode),
        avf_macros=list(map(str,avf)),avf_errors_from_continuous_cm=list(map(str,errors)),error_ratios=list(map(str,ratios)),
        exact_travel_quadrature_errors_days=list(map(str,time_error)),work=int(values[-1]),source_visits=int(values[-2]),
        own_refinement=own,source_native_counter=state.closed.theory,
        scope='Independent real128 original finite-source closed counter, analytic continuous saturated travel time checked against native16/32Gauss, and AVF1/2/4/8 refinement. Saturated subphase only; no unsaturated/source/grid/full-field convergence claim.')
    (RAW/(opt+'-reference-result.json')).write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:output[k] for k in ('optimization','status','seconds','work','closed_counter_difference','avf_errors_from_continuous_cm','error_ratios')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            build(opt);begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-reference-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
