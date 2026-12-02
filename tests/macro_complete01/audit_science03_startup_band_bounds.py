"""Bound the actual old-wall startup excess by an analytic corner integral.

On a tiny original age/time rectangle, bound A/sqrt(age+elapsed)-D using
unchanged nonlinear clock derivative and stock-path bounds. The positive part
has a closed triangular-support double integral speed*A^4/(6*D^3).
"""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_fill_contact_partition import PartitionProbe
from science03_fill_clock_profile import FillClockProfile
from science03_native_interval import I,D,decimal
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as EVENT
from audit_science03_old_contact_topology import RAW as OLD_PROOF
from run_science03 import RECORD,sha

RAW=SOURCE.parent/'startup-band-bounds';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    tau=json.loads((EVENT/(opt+'-result.json')).read_text())['event']['duration']
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick);profile=FillClockProfile(probe,tau,4)
    o=probe.o;b=old.history.future[-1];curve=probe.oracle.curves[-1];assert b.end==old.time and b.right==probe.z0
    assert b.theta1>b.theta0 and probe.oracle.source_time_positive.lo>0
    duration=I(b.end)-b.begin;speed=(I(b.right)-b.left)/duration
    age_max=I('0.000001');elapsed_max=I('0.00001');assert age_max.hi<duration.lo and elapsed_max.hi<decimal(tau)
    past_end=curve.enclosure(I(b.end),tick);offset=probe.oracle.completed.base-past_end
    Lfuture=max(x.hi for x in profile.bounds);Lpast=curve.derivative_upper.hi
    deficit=I(probe.d0)*(1-I(0,elapsed_max.hi)/tau)
    gap=I(deficit.lo+offset.lo,deficit.hi+offset.hi+Lfuture*elapsed_max.hi+Lpast*age_max.hi)
    assert gap.lo>0
    a,ab=I(probe.a),I(probe.ab);Hlo=I(deficit.lo)/(ab+a*deficit.lo);Hhi=I(deficit.hi)/(ab+a*deficit.hi)
    alpha=decimal(o.seed.alpha);assert D('.5')<alpha<1
    E=I(.12*model.coefficients[2])*(1-I(1-o.seed.calibration['factor'])*(deficit/o.seed.range)**alpha)
    q=I(probe.geometry(tau));length=I(Hlo.lo,Hhi.hi)+I(0,q.hi)*elapsed_max/tau+speed*I(0,age_max.hi)
    Darcy=E*length;assert Darcy.lo>0
    C=I(o.gamma)*o.seed.smax/(2*I(o.seed.range)**alpha);A=C*gap**alpha
    cutoff_upper=(I(A.hi)/Darcy.lo)**2
    assert cutoff_upper.hi<min(age_max.lo,elapsed_max.lo)
    lower=speed*I(A.lo)**4/(6*I(Darcy.hi)**3)
    upper=speed*I(A.hi)**4/(6*I(Darcy.lo)**3)
    assert 0<lower.lo<upper.hi
    # Outside the rectangle's age extent, subadditivity supplies a global tail.
    Abar=C*I(deficit.hi+offset.hi+Lfuture*elapsed_max.hi)**alpha
    tail=Abar/age_max**D('.5')+C*I(Lpast)**alpha*duration**(alpha-D('.5'))
    assert tail.hi<Darcy.lo
    min_birth=min([old.history.anchor.reference]+[min(c.reference0,c.reference1) for c in old.history.anchor.cohorts])
    assert min_birth>=0
    old_upper_clock=probe.oracle.completed.base+I(0,Lfuture*elapsed_max.hi)
    older_Phi=C*I(deficit.hi+old_upper_clock.hi-decimal(min_birth))**alpha/duration**D('.5')
    assert older_Phi.hi<Darcy.lo
    proof=json.loads((OLD_PROOF/(opt+'-result.json')).read_text());threshold=1-elapsed_max/decimal(tau)
    assert proof['source_native_sha256']==sha(SOURCE/(opt+'-final.bin'))
    upper_cases=[r for r in proof['rows'] if r['envelope']=='upper'];assert len(upper_cases)==72
    assert all(r['segments'][-1]['kind']=='DARCY' and decimal(r['segments'][-1]['left'])<=threshold.lo for r in upper_cases)
    assert model.native(old)==payload
    result=dict(optimization=opt,status='CONTINUOUS_OLD_STARTUP_EXCESS_BOUNDED_FROZEN_RULE_MISSES_IT',
        seconds=time.monotonic()-begin,work=used[0],source_native_sha256=sha(SOURCE/(opt+'-final.bin')),
        duration=tau,old_material_age_extent_days=age_max.record(),future_elapsed_extent_days=elapsed_max.record(),
        startup_excess_inventory_cm=[str(lower.lo),str(upper.hi)],inventory_bound_width_cm=str(upper.hi-lower.lo),
        Phi_age_coefficient=A.record(),Darcy_bounds=Darcy.record(),maximum_positive_total_age_days=cutoff_upper.record(),
        last_frame_older_age_Phi_upper=tail.record(),earlier_frames_Phi_upper=older_Phi.record(),
        end_clock_offset=offset.record(),past_derivative_upper=str(Lpast),future_derivative_upper=str(Lfuture),
        frozen_rule_excess_on_same_window_cm=0,frozen_rule_proof_sha256=sha(OLD_PROOF/(opt+'-result.json')),
        host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        derivation='For0<=a<=age_max and0<=s<=elapsed_max, monotone old/future clocks and their derivative bounds enclose d(s)+T_future(s)-T_birth(a). Thus Phi lies between A_lower/sqrt(a+s) and A_upper/sqrt(a+s); Darcy has positive uniform bounds. Both positive supports fit inside the rectangle. Changing r=a+s gives integral_0^(A/D)^2 r*(A/sqrt(r)-D)dr=A^4/(6*D^3). Multiply by original last-frame material speed. Subadditivity bounds all older last-frame ages; a separate nonnegative-birth-clock bound excludes every earlier frame. Prior upper-envelope topology proves all72frozen nodes Darcy over the same future window.',
        limitations=['Outward frozen-real analytic component enclosure with original source/clock identities. No IEEE/libm proof.',
            'Only the initial elapsed window of this unchanged fixed fill duration. No bound for subsequent old-wall material quadrature or complete event admission.',
            'Separate component proofs do not contribute work units to an admitted proposal. No native state committed.'])
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','startup_excess_inventory_cm','inventory_bound_width_cm')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
