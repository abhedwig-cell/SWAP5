"""Align one outer time panel with its new-oldest-contact boundary event.

Each bound has its own pressure cut. This is a fixed-duration component
assessor; no complete root, inventory or native phase is published.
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
from science03_fill_clock_flux import ClockBoundFlux
from science03_flux_kink_control import ridders
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'aligned-clock-time';RAW.mkdir(exist_ok=True)


def child(opt,time_order):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    sampled=json.loads((PREVIOUS/(opt+'-result.json')).read_text())['event'];tau=sampled['duration']
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick)
    profile=FillClockProfile(probe,tau,4);flux=ClockBoundFlux(probe,profile,tau)
    rows=[];totals={label:{8:0.,16:0.} for label in ('lower','upper')};cuts={}
    for label in ('lower','upper'):
        cut,_=ridders(lambda s:flux.endpoint(s,label),0.,math.sqrt(.1));cuts[label]=-cut*cut
        for left,right in zip((0.,cut),(cut,math.sqrt(.1))):
            for node,w in gauss(time_order):
                s=(left+right)/2+(right-left)*node/2
                rates,row=flux.rate(s,label);weight=tau*row['measure']*(right-left)*w/2
                weighted={order:weight*value for order,value in rates.items()}
                for order,value in weighted.items():totals[label][order]+=value
                rows.append(dict(envelope=label,time_weight_days=weight,rate_integrals=rates,inventory_integrals_cm=weighted,**row))
    assert model.native(old)==payload
    result=dict(optimization=opt,status='CONTACT_ALIGNED_LOCAL_CLOCK_TIME_PANEL_NUMERICAL_DIAGNOSTIC',seconds=time.monotonic()-begin,
        work=used[0],source_native_sha256=sha(SOURCE/(opt+'-final.bin')),duration=tau,
        clock_profile=profile.record(),totals_cm=totals,rows=rows,endpoint_contact_head_cm=cuts,
        time_order_per_subpanel=time_order,pressure_range_cm=[0.,.1],host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_fill_clock_flux.py')),
        scope='One pressure panel split where g(oldest new age)=0 for each derived clock bound. Positive age supports and profile knots integrated separately. Roots and flow/time quadrature are numerical controls; no full event, formal outer topology or quadrature admission.')
    (RAW/(f'{opt}-{time_order}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','totals_cm','endpoint_contact_head_cm')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):
            for order in (4,8):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(order)],capture_output=True,text=True,timeout=20)
                (RAW/(f'{opt}-{order}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
