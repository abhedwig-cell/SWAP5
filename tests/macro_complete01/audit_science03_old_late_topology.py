"""Parametric single late time cut over every continuous old birth frame."""
import json
import math
from pathlib import Path
import subprocess
import sys
import time
from science03_fill_contact_partition import PartitionProbe
from science03_old_material import OldMaterial
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_fill_contact_partition import RAW as EVENT
from run_science03 import RECORD,sha

RAW=SOURCE.parent/'old-late-topology';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    tau=json.loads((EVENT/(opt+'-result.json')).read_text())['event']['duration']
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick);material=OldMaterial(probe);o=probe.o
    q=I(probe.geometry(tau));a,ab=I(probe.a),I(probe.ab);alpha=decimal(o.seed.alpha)
    assert a.lo>=0 and ab.lo>0 and (1-a*I('.1')).lo>0
    C=I(o.gamma)*o.seed.smax/(2*I(o.seed.range)**alpha);E0=I(.12*model.coefficients[2]);factor=I(1-o.seed.calibration['factor'])
    S0=o.seed.smax*(probe.d0/o.seed.range)**o.seed.alpha
    moment=sum((I(w)*I((x+1)/2)**2 for x,w in o.nodes),I(0))
    Lhi=probe.oracle.completed.derivative_at_origin+I(1.5)*o.gamma/.95*(q/tau)*math.sqrt(tau)*S0*moment
    Llo=probe.completed_derivative_lower(tau);Tend=probe.theory_bound(tau,I(1))
    envelopes=[('lower',I(math.nextafter(float(Tend.lo),-math.inf)),I(math.nextafter(float(Lhi.hi),math.inf))),
        ('upper',I(math.nextafter(float(Tend.hi),math.inf)),I(math.nextafter(float(Llo.lo),-math.inf)))]
    epsilon=I('.001');Hmax=I('.1');H=I(epsilon.lo,Hmax.hi);capacity=ab/(1-a*H)**2
    assert (1-q*capacity/probe.d0).lo>0
    def hydraulic(H):
        d=ab*H/(1-a*H);f=1-d/probe.d0;E=E0*(1-factor*(d/o.seed.range)**alpha)
        return d,f,E
    de,fe,Ee=hydraulic(epsilon);dm,fm,Em=hydraulic(Hmax);dh,fh,Eh=hydraulic(H)
    queue=[(str(j)+'-'+str(k),j,k,0.,1.) for j in range(2) for k in range(len(material.cohorts))]
    tree={};visited=0
    try:
        while queue:
            key,j,k,left,right=queue.pop();visited+=1
            if visited>256:raise WorkLimit('Continuous late material box cap')
            tick();label,T1,L=envelopes[j];born,x,Tb=material.enclosure(k,left,right);gap0=T1-Tb
            m=1-L*tau/probe.d0;assert gap0.lo>0 and m.lo>0
            age0=I(old.time)-born
            minPhi=C*I(gap0.lo)**alpha/(I(age0.hi)+tau)**D('.5')
            maxDarcy=E0*(probe.z0+q*fe+epsilon-I(x.lo));positive=minPhi-maxDarcy
            gapmax=gap0+m*dm;agemax=age0+tau*fm
            maxPhi=C*I(gapmax.hi)**alpha/I(agemax.lo)**D('.5')
            minDarcy=Em*(probe.z0+q*fm+Hmax-I(x.hi));negative=maxPhi-minDarcy
            gap=gap0+m*dh;age=age0+tau*fh
            Phi=C*gap**alpha/age**D('.5');length=probe.z0+q*fh+H-x
            Eprime=-E0*factor*alpha/o.seed.range*(dh/o.seed.range)**(alpha-1)*capacity
            derivative=Phi*(alpha*m*capacity/gap+I(tau)*capacity/(2*probe.d0*age))-(Eprime*length+Eh*(1-q*capacity/probe.d0))
            row=dict(envelope=label,cohort=k,material_fraction=[left,right],positive_margin=positive.record(),
                negative_margin=negative.record(),late_derivative=derivative.record())
            if positive.lo>0 and negative.hi<0 and derivative.hi<0:row['kind']='ONE_CROSSING';tree[key]=row;continue
            mid=(left+right)/2
            if mid==left or mid==right:raise WorkLimit('Continuous late unresolved material endpoint')
            row.update(kind='SPLIT',cut=mid,children=[key+'L',key+'R']);tree[key]=row
            queue.append((key+'L',j,k,left,mid));queue.append((key+'R',j,k,mid,right))
        status='CONTINUOUS_OLD_LATE_SINGLE_CUT_CERTIFIED';reason=None
    except WorkLimit as exc:
        status='REFUSED';reason=str(exc)
    assert model.native(old)==payload
    result=dict(optimization=opt,status=status,reason=reason,seconds=time.monotonic()-begin,work=used[0],interval_boxes=visited,
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),duration=tau,pressure_range=['0','0.1'],positive_range=['0','0.001'],
        monotone_crossing_range=['0.001','0.1'],tree=tree,cohort_count=len(material.cohorts),
        unresolved_boxes=len(queue)+(1 if reason else 0),host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        scope='Outward frozen-real parametric proof over continuous original material for both enclosing clock curves. Every material point is Phi on0..0.001cm and crosses exactly once to Darcy before0.1cm, with strictly negative time-cut derivative thereafter. No material quadrature, IEEE or complete phase admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','reason','seconds','work','interval_boxes','unresolved_boxes')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
