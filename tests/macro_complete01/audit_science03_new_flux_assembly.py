"""Assemble all new-wall pressure panels in one unchanged work budget.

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
from science03_fast_clock_flux import FastClockFlux
from science03_flux_kink_control import ridders
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'new-flux-assembly';RAW.mkdir(exist_ok=True)


def child(opt,time_order):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    sampled=json.loads((PREVIOUS/(opt+'-result.json')).read_text())['event'];tau=sampled['duration']
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick)
    profile=FillClockProfile(probe,tau,4);flux=FastClockFlux(probe,profile,tau)
    rows=[];totals={label:{4:0.,8:0.} for label in ('lower','upper')};cuts={}
    for label in ('lower','upper'):
        cut,_=ridders(lambda s:flux.endpoint(s,label),0.,math.sqrt(.1));cuts[label]=-cut*cut
        outer=[0.,cut]+list(probe.pressure_cuts[1:])
        for panel,(left,right) in enumerate(zip(outer,outer[1:])):
            for node,w in gauss(time_order if panel<2 else 4):
                s=(left+right)/2+(right-left)*node/2
                rates,row=flux.rate(s,label);weight=tau*row['measure']*(right-left)*w/2
                weighted={order:weight*value for order,value in rates.items()}
                for order,value in weighted.items():totals[label][order]+=value
                rows.append(dict(envelope=label,panel=panel,time_weight_days=weight,rate_integrals=rates,inventory_integrals_cm=weighted,**row))
    assert model.native(old)==payload
    result=dict(optimization=opt,status='ALL_NEW_WALL_PANELS_ASSEMBLED_NUMERICAL_DIAGNOSTIC',seconds=time.monotonic()-begin,
        work=used[0],source_native_sha256=sha(SOURCE/(opt+'-final.bin')),duration=tau,
        clock_profile=profile.record(),totals_cm=totals,rows=rows,endpoint_contact_head_cm=cuts,
        late_time_order_per_subpanel=time_order,other_time_order=4,pressure_range_cm=[0.,-old.head],host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        kernel_sha256=sha(Path(__file__).with_name('science03_fast_clock_flux.py')),
        scope='All original new-wall pressure panels under one shared budget, with late contact alignment and whole-support young-tail guards where valid. Remaining general scans are numerical controls. No old-wall contribution, complete event residual, formal outer quadrature or native phase admission.')
    (RAW/(f'{opt}-{time_order}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','totals_cm','endpoint_contact_head_cm')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):
            for order in (4,):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(order)],capture_output=True,text=True,timeout=20)
                (RAW/(f'{opt}-{order}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
