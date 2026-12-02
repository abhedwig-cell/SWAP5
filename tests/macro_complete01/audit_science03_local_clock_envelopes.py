"""Local source derivative bounds without repeated new birth-clock queries.

Both envelopes retain the physical max(Phi,Darcy) and the original source
identity. This fixed-time-rule diagnostic does not install a linear clock.
"""
import json
import math
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_fill_contact_partition import PartitionProbe
from science03_fill_clock_profile import FillClockProfile
from science03_flux_kink_control import ridders
from science03_native_interval import I
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'local-clock-envelopes';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    sampled=json.loads((PREVIOUS/(opt+'-result.json')).read_text())['event'];tau=sampled['duration']
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick);q=probe.geometry(tau);o=probe.o
    profile=FillClockProfile(probe,tau,4)
    envelopes=[('lower',None),('upper',None)]
    rows=[];totals={label:{8:0.,16:0.} for label,_ in envelopes}
    for index,(f,h,E,measure) in enumerate(probe.time_nodes):
        d=probe.d0*(1-f);elapsed=tau*f;maximum=math.sqrt(elapsed);speed=q/tau
        for label,L in envelopes:
            def scaled(v):
                tick();u=v*maximum;birth=f*(1-v*v)
                gap=d+profile.difference(label,birth,f)
                return o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/2-u*E*(-h+speed*u*u)
            knots=[math.sqrt(1-b/f) for b in profile.grid if 0<b<f]
            grid=sorted(set([0.,1.]+knots+[2.**(-k) for k in range(1,21)]+[k/64 for k in range(1,64)]))
            values=[scaled(v) for v in grid];cuts=[0.]
            for left,right,fl,fr in zip(grid,grid[1:],values,values[1:]):
                if fl*fr<0:
                    sign=1 if fl>0 else -1
                    cuts.append(ridders(lambda v:sign*scaled(v),left,right)[0])
            cuts=sorted(cuts+[1.]+knots);parts=[];integrals={8:0.,16:0.}
            for left,right in zip(cuts,cuts[1:]):
                positive=scaled((left+right)/2)>0
                parts.append(dict(left=left,right=right,kind='PHI' if positive else 'DARCY'))
                if positive:
                    for order in (8,16):
                        for node,w in gauss(order):
                            v=(left+right)/2+(right-left)*node/2
                            integrals[order]+=2*speed*maximum*(right-left)*w/2*max(scaled(v),0.)
            weighted={order:tau*measure*value for order,value in integrals.items()}
            for order,value in weighted.items():totals[label][order]+=value
            rows.append(dict(index=index,envelope=label,L=L,fraction=f,head=h,E=E,elapsed=elapsed,deficit=d,
                speed=speed,parts=parts,rate_integrals=integrals,inventory_integrals_cm=weighted))
    assert model.native(old)==payload
    result=dict(optimization=opt,status='LOCAL_NEW_CLOCK_ENVELOPE_NUMERICAL_DIAGNOSTIC',seconds=time.monotonic()-begin,
        work=used[0],source_native_sha256=sha(SOURCE/(opt+'-final.bin')),duration=tau,
        clock_profile=profile.record(),totals_cm=totals,rows=rows,
        sampled_new_excess_cm=sampled['new_excess'],host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        scope='Four local derivative blocks bound the unchanged finite common-clock difference. Numerical positive-part integrals of those bounds at the unchanged16time nodes, split at every profile knot. Root scan and Gauss convergence remain diagnostic. Outer time and material error remain open; no clock replaces original history.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','totals_cm','sampled_new_excess_cm')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
