"""Check the continuous youngest old material missed by a frozen eight rule.

This is the original last birth frame and its nonlinear reference, at the same
input state. Point ratios and the positive-age asymptote are not a full flux
integral or a claim that the material quadrature meets an error quota.
"""
import json
import math
from pathlib import Path
import subprocess
import sys
import time
from science03_fill_contact_partition import PartitionProbe
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03 import RECORD,sha

RAW=SOURCE.parent/'old-young-contact';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick);o=probe.o
    b=old.history.future[-1];assert b.end==old.time and b.right==probe.z0
    speed=(b.right-b.left)/(b.end-b.begin);H=-old.head
    E=.12*model.coefficients[2]*(1-(1-o.seed.calibration['factor'])*(probe.d0/o.seed.range)**o.seed.alpha)
    def ratio(age,x,Tbirth):
        tick();gap=probe.d0+old.reference-Tbirth
        Phi=o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/(2*math.sqrt(age))
        Darcy=E*(probe.z0+H-x)
        return dict(age=age,x=x,birth_reference=Tbirth,gap=gap,Phi=Phi,Darcy=Darcy,ratio=Phi/Darcy)
    finite=[ratio(p['age'],p['x'],p['reference']) for p in probe.old_table]
    curve=probe.oracle.curves[-1];rows=[]
    for requested in (1e-12,1e-10,1e-8,1e-7,1e-6):
        birth=old.time-requested;age=old.time-birth
        x=b.left+speed*(birth-b.begin);Tbirth=curve.value(birth,tick)
        rows.append(dict(requested_age=requested,birth=birth,**ratio(age,x,Tbirth)))
    assert max(r['ratio'] for r in finite)<1 and rows[2]['ratio']>1
    A=o.gamma*o.seed.smax*(probe.d0/o.seed.range)**o.seed.alpha/2
    critical=(A/(E*H))**2;assert critical<b.end-b.begin
    assert model.native(old)==payload
    result=dict(optimization=opt,status='CONTINUOUS_YOUNG_OLD_PHI_BAND_MISSED_BY_FROZEN_MATERIAL_NODES',
        seconds=time.monotonic()-begin,work=used[0],source_native_sha256=sha(SOURCE/(opt+'-final.bin')),
        old_time=old.time,head=old.head,theta=old.theta,reference=old.reference,last_frame_speed=speed,
        frozen_nodes=len(finite),frozen_min_age=min(r['age'] for r in finite),frozen_max_Phi_Darcy_ratio=max(r['ratio'] for r in finite),
        actual_last_frame_points=rows,young_Phi_leading_coefficient=A,young_Darcy_limit=E*H,
        leading_crossover_age_estimate=critical,
        host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        finding='All frozen old quadrature points are Darcy at the input time, but actual material in the original newest frame is Phi-dominant. As age->0 the retained nonzero deficit gives Phi~A/sqrt(age), whereas Darcy remains finite. A complete flux needs this continuous material support.',
        next='Use a current-age coordinate and contact-aware quadrature for the newest old frame, including the initial-time corner. Do not infer continuous old-wall topology from the72frozen nodes. Preserve the existing nonlinear birth curve and source identity.',
        limitations=['One-sided initial-time point discriminator only. No duration or integrated inventory error of the missed band is asserted.',
            'The leading crossover estimate freezes the asymptotic coefficients; it is not a rigorously localized actual contact root.'])
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','frozen_max_Phi_Darcy_ratio','leading_crossover_age_estimate')}))
    print(json.dumps(rows))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
