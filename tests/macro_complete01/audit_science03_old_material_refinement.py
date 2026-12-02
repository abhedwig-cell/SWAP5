"""Contact-aligned late old-wall integrals with three material resolutions.

Each route keeps both original clock envelopes and the nonlinear birth maps.
The initial corner is excluded here and already has a separate analytic bound.
No sum of assessor work is an admitted root proposal.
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
from science03_coupled_path import WorkLimit
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'old-material-refinement';RAW.mkdir(exist_ok=True)


def child(opt,wall_order):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    tau=json.loads((PREVIOUS/(opt+'-result.json')).read_text())['event']['duration']
    used,tick=model.reference.budget(20000);results=[];probe=None
    try:
        probe=PartitionProbe(model,old,tick,wall_order=wall_order);q=probe.geometry(tau);o=probe.o
        S0=o.seed.smax*(probe.d0/o.seed.range)**o.seed.alpha
        moment=sum((I(w)*I((x+1)/2)**2 for x,w in o.nodes),I(0))
        Lhi=probe.oracle.completed.derivative_at_origin+I(1.5)*o.gamma/.95*(q/tau)*math.sqrt(tau)*S0*moment
        Llo=probe.completed_derivative_lower(tau);Tend=probe.theory_bound(tau,I(1))
        envelopes=[('lower',math.nextafter(float(Tend.lo),-math.inf),math.nextafter(float(Lhi.hi),math.inf)),
            ('upper',math.nextafter(float(Tend.hi),math.inf),math.nextafter(float(Llo.lo),-math.inf))]
        for label,T1,L in envelopes:
            totals={4:0.,8:0.};points=[]
            for point in probe.old_table:
                cache={}
                def excess(s):
                    if s not in cache:
                        tick();f,h,E,measure=probe.at_pressure(s)
                        d=probe.d0*(1-f);gap=d+T1-L*tau*(1-f)-point['reference']
                        if gap<=0:raise WorkLimit('Old material envelope deficit')
                        Phi=o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/(2*math.sqrt(point['age']+tau*f))
                        cache[s]=Phi-E*(probe.z0+q*f-h-point['x'])
                    return cache[s]
                if not excess(0.)>0>excess(math.sqrt(.1)):raise WorkLimit('Old late contact bracket unavailable')
                cut,_=ridders(excess,0.,math.sqrt(.1));partial={}
                for order in (4,8):
                    value=0.
                    for node,w in gauss(order):
                        s=cut*(node+1)/2;_,_,_,measure=probe.at_pressure(s)
                        value+=tau*point['dx']*cut*w/2*measure*max(excess(s),0.)
                    totals[order]+=value;partial[order]=value
                points.append(dict(kind=point['kind'],frame=point['frame'],x=point['x'],dx=point['dx'],age=point['age'],
                    reference=point['reference'],cut_head=-cut*cut,integrals_cm=partial))
            results.append(dict(envelope=label,clock_at_fill=T1,clock_derivative=L,integrals_cm=totals,points=points))
        result=dict(status='LATE_OLD_MATERIAL_REFINEMENT_EVALUATED_NOT_ADMITTED',envelopes=results)
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),completed_envelopes=results)
    assert model.native(old)==payload
    result.update(optimization=opt,wall_order=wall_order,seconds=time.monotonic()-begin,work=used[0],
        pressure_range_cm=[0.,.1],duration=tau,host_native_unchanged=True,source_native_sha256=sha(SOURCE/(opt+'-final.bin')),
        source_sha256=sha(Path(__file__)),oracle=probe.oracle.record() if probe is not None else None,
        scope='Original continuous old birth frames sampled at this material resolution; time integration on each late Phi contact cut with4/8Gauss controls. Root scan is replaced by a direct bracket, not an inherited continuous-material topology proof. Initial corner and all other pressure ranges are excluded. No fill/native phase admission.')
    (RAW/(f'{opt}-{wall_order}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','wall_order','status','seconds','work','reason')}))
    if 'envelopes' in result:print(json.dumps([dict(envelope=r['envelope'],integrals_cm=r['integrals_cm']) for r in results]))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):
            for order in (8,16,24):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(order)],capture_output=True,text=True,timeout=20)
                (RAW/(f'{opt}-{order}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
