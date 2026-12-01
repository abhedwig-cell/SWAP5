"""Old finite-wall time diagnostic using common-clock derivative envelopes.

No new clock law is installed. Uniform clock bounds enclose the original
reference; two numerical envelope integrals isolate time-cut sampling error.
Root topology and quadrature remain numerical controls, not admission proofs.
"""
import json
import math
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_fill_contact_partition import PartitionProbe
from science03_flux_kink_control import ridders
from science03_native_interval import I
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'old-contact-time';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    sampled=json.loads((PREVIOUS/(opt+'-result.json')).read_text())['event'];tau=sampled['duration']
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick);q=probe.geometry(tau);o=probe.o
    S0=o.seed.smax*(probe.d0/o.seed.range)**o.seed.alpha
    moment=sum((I(w)*I((x+1)/2)**2 for x,w in o.nodes),I(0))
    Lhi=probe.oracle.completed.derivative_at_origin+I(1.5)*o.gamma/.95*(q/tau)*math.sqrt(tau)*S0*moment
    Llo=probe.completed_derivative_lower(tau);Tend=probe.theory_bound(tau,I(1))
    # T(1)-tau*Lhi*(1-f) <= T(f) <= T(1)-tau*Llo*(1-f).
    envelopes=[('lower',math.nextafter(float(Tend.lo),-math.inf),math.nextafter(float(Lhi.hi),math.inf)),
        ('upper',math.nextafter(float(Tend.hi),math.inf),math.nextafter(float(Llo.lo),-math.inf))]
    grid=[math.sqrt(-old.head)*i/64 for i in range(65)];results=[]
    for label,T1,L in envelopes:
        totals={8:0.,12:0.};points=[]
        for point in probe.old_table:
            def excess(s):
                tick();f,h,E,measure=probe.at_pressure(s)
                d=probe.d0*(1-f);gap=d+T1-L*tau*(1-f)-point['reference']
                assert gap>0
                Phi=o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/(2*math.sqrt(point['age']+tau*f))
                return Phi-E*(probe.z0+q*f-h-point['x'])
            values=[excess(s) for s in grid]
            changes=[(a,b) for a,b,fa,fb in zip(grid,grid[1:],values,values[1:]) if fa*fb<0]
            assert values[0]>0 and values[-1]<0 and len(changes)==1
            cut,_=ridders(excess,*changes[0]);partial={}
            for order in (8,12):
                value=0.
                for node,w in gauss(order):
                    s=cut*(node+1)/2;_,_,_,measure=probe.at_pressure(s)
                    value+=tau*point['dx']*cut*w/2*measure*max(excess(s),0.)
                totals[order]+=value;partial[order]=value
            points.append(dict(kind=point['kind'],frame=point['frame'],x=point['x'],dx=point['dx'],age=point['age'],
                reference=point['reference'],sampled_cut_count=len(changes),cut_head=-cut*cut,integrals_cm=partial))
        results.append(dict(envelope=label,clock_at_fill=T1,clock_derivative=L,integrals_cm=totals,points=points))
    assert model.native(old)==payload
    result=dict(optimization=opt,status='FINITE_OLD_WALL_TIME_DIAGNOSTIC_NOT_ADMITTED',seconds=time.monotonic()-begin,
        work=used[0],source_native_sha256=sha(SOURCE/(opt+'-final.bin')),duration=tau,
        lower_clock_derivative=Llo.record(),upper_clock_derivative=Lhi.record(),clock_at_fill=Tend.record(),
        sampled_time_four_old_excess_cm=sampled['old_excess'],envelopes=results,host_native_unchanged=True,
        source_sha256=sha(Path(__file__)),limitations=[
            'Clock derivative bounds are frozen-real bounds from the existing finite source identity. Floating point evaluations of envelope integrals are numerical controls.',
            'Only original finite old material nodes are assessed. No material quadrature convergence follows.',
            'A 64-panel root scan observes one crossing per point; it is not a proof excluding additional crossings.',
            'No new-wall contribution, complete event residual, phase commit or production change is inferred.'])
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','sampled_time_four_old_excess_cm')}))
    print(json.dumps([dict(envelope=r['envelope'],integrals_cm=r['integrals_cm']) for r in results]))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
