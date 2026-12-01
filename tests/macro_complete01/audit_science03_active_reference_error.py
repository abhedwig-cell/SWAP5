"""Read retained routes; distinguish time-step from fixed-state quadrature error.

Higher quadrature is a diagnostic only, never committed as accepted physics.
"""
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import science03_unified_contact as kernel
from science03_original_soil import Soil
from science03_active_reference_cycle import ActiveCycleModel
from science03_absorption_epoch import core
from run_science03_active_reference_cycle import RAW
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

OUT=RAW.parent/'active-reference-error'
OUT.mkdir(exist_ok=True)


def gauss(n):
    result=[]
    for i in range(1,n+1):
        z=math.cos(math.pi*(i-.25)/(n+.5))
        for _ in range(20):
            a,b=1.,0.
            for j in range(1,n+1):a,b=((2*j-1)*z*a-(j-1)*b)/j,a
            derivative=n*(z*a-b)/(z*z-1)
            new=z-a/derivative
            if abs(new-z)<2e-15:
                z=new;break
            z=new
        else:raise ValueError('Diagnostic Gaussian node iteration cap')
        # Refresh the derivative at the retained node.
        a,b=1.,0.
        for j in range(1,n+1):a,b=((2*j-1)*z*a-(j-1)*b)/j,a
        derivative=n*(z*a-b)/(z*z-1)
        result.append((z,2/((1-z*z)*derivative*derivative)))
    return tuple(sorted(result))


def child(opt):
    begin=time.monotonic()
    model=ActiveCycleModel(Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1),
        json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0])
    payload=(RAW/(opt+'-youngs-prefix.bin')).read_bytes();old=core(model.restore(payload))
    original=kernel.GAUSS;queries=0;rows=[];events=[]
    def tick():
        nonlocal queries
        queries+=1
        if queries>20000:raise ValueError('Diagnostic work cap')
    try:
        for order in (8,16,32):
            kernel.GAUSS=original if order==8 else gauss(order)
            for n in (2,4,8,16,32,64):
                step=json.loads((RAW/('refinement-'+str(n)+'.json')).read_text())['steps'][0]['segments'][0]
                end=step['end'];dt=end-old.time
                h=.5-step['integrated_boundary']/(dt*.001)
                residual,state,info=model.seed.candidate(old,end,h,tick)
                diff=info['integrated_exchange']-step['integrated_exchange']
                if order==8:assert abs(diff)<2e-14 and abs(residual)<2e-14
                rows.append(dict(order=order,n=n,dt=dt,head=h,residual=residual,
                    exchange=info['integrated_exchange'],exchange_difference=diff,
                    theoretical_increment=info['theoretical_increment'],
                    theory_difference=info['theoretical_increment']-step['theoretical_increment']))
            # Fixed exact native prefix, h_end=0; comparison roots only. The
            # proof for order8 is not transferred to diagnostic16/32 equations.
            lo=.05;hi=.8
            for _ in range(64):
                duration=(lo+hi)/2
                residual,state,info=model.seed.candidate(old,old.time+duration,0.,tick)
                if abs(residual)<=2e-15:break
                if residual>0:lo=duration
                else:hi=duration
            else:raise ValueError('Diagnostic scalar iteration cap')
            events.append(dict(order=order,time=old.time+duration,residual=residual,
                reference=state.reference,exchange=info['integrated_exchange'],
                global_root_count='Only order8 has the separate interval certificate'))
    finally:kernel.GAUSS=original
    result=dict(optimization=opt,rows=rows,events=events,queries=queries,seconds=time.monotonic()-begin,
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(kernel.__file__)),prefix_sha256=sha(RAW/(opt+'-youngs-prefix.bin')),
        scope='Fixed known native prefix and retained first-step heads inferred from boundary ledger; original8replay checked within2e-14. Diagnostic quadrature values/roots only, no accepted state/history change, no higher-order root proof.')
    (OUT/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],queries=queries,events=events)))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            t=time.monotonic()
            r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (OUT/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True)
            assert r.returncode==0
