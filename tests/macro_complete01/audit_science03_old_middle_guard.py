"""Whole continuous old support is Darcy between startup and late contact.

An outward two-coordinate interval tree covers every original birth frame,
including rational prefix maps and nonlinear future-frame birth clocks.
No material endpoint samples stand in for the continuous support.
"""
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

RAW=SOURCE.parent/'old-middle-guard';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    tau=json.loads((EVENT/(opt+'-result.json')).read_text())['event']['duration']
    used,tick=model.reference.budget(20000);probe=PartitionProbe(model,old,tick);o=probe.o;q=I(probe.geometry(tau))
    material_owner=OldMaterial(probe);cohorts=material_owner.cohorts
    c=model.coefficients;a,ab=I(c[40]),I(c[41]);fmin=I('0.00001')/tau
    deficit_start=I(probe.d0)*(1-fmin);Hstart=deficit_start/(ab+a*deficit_start)
    Hmax=math.nextafter(float(Hstart.hi),math.inf);hydraulics={};tree={};visited=0
    def hydro(H):
        if H not in hydraulics:
            tick();u=Hstart if H==Hmax else I(H)
            deficit=ab*u/(1-a*u);f=1-deficit/probe.d0
            f=I(max(fmin.lo,f.lo),min(D(1),f.hi))
            E=I(.12*c[2])*(1-I(1-o.seed.calibration['factor'])*(deficit/o.seed.range)**decimal(o.seed.alpha))
            T=probe.theory_bound(tau,f)
            hydraulics[H]=(f,deficit,E,T)
        return hydraulics[H]
    queue=[(str(k),k,.1,Hmax,0.,1.) for k in range(len(cohorts))]
    try:
        while queue:
            key,k,Hlo,Hhi,rlo,rhi=queue.pop();visited+=1
            if visited>256:raise WorkLimit('Continuous middle box cap')
            lowf,highd,lowE,_=hydro(Hhi);_,_,_,highT=hydro(Hlo)
            _,_,Tb=material_owner.endpoint(k,rlo);latest,xmax,_=material_owner.endpoint(k,rhi)
            age=I(old.time)+I(tau)*I(lowf.lo)-latest
            if age.lo<=0:raise WorkLimit('Continuous middle nonpositive age')
            gap=I(highd.hi)+I(highT.hi)-I(Tb.lo)
            Phi=I(o.gamma)*o.seed.smax*(gap/o.seed.range)**decimal(o.seed.alpha)/(2*I(age.lo)**D('.5'))
            Darcy=I(lowE.lo)*(I(Hlo)+probe.z0+q*I(lowf.lo)-I(xmax.hi))
            row=dict(cohort=k,pressure=[Hlo,Hhi],material_fraction=[rlo,rhi],Phi_upper=str(Phi.hi),Darcy_lower=str(Darcy.lo))
            if Phi.hi<Darcy.lo:
                row['kind']='DARCY';tree[key]=row;continue
            axis='pressure' if Hhi>1.5*Hlo else 'material'
            if axis=='pressure':
                mid=(Hlo+Hhi)/2
                if mid==Hlo or mid==Hhi:raise WorkLimit('Continuous middle pressure resolution')
                children=[(key+'L',k,Hlo,mid,rlo,rhi),(key+'R',k,mid,Hhi,rlo,rhi)]
            else:
                mid=(rlo+rhi)/2
                if mid==rlo or mid==rhi:raise WorkLimit('Continuous middle material resolution')
                children=[(key+'L',k,Hlo,Hhi,rlo,mid),(key+'R',k,Hlo,Hhi,mid,rhi)]
            row.update(kind='SPLIT',axis=axis,cut=mid,children=[child[0] for child in children]);tree[key]=row;queue.extend(children)
        status='CONTINUOUS_OLD_MIDDLE_ALL_DARCY_CERTIFIED';reason=None
    except WorkLimit as exc:
        status='REFUSED';reason=str(exc)
    assert model.native(old)==payload
    result=dict(optimization=opt,status=status,reason=reason,seconds=time.monotonic()-begin,work=used[0],interval_boxes=visited,
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),duration=tau,pressure_range=[.1,Hmax],physical_pressure_maximum=Hstart.record(),
        future_elapsed_minimum_days='0.00001',cohorts=[dict(kind=kind,index=index) for kind,index,b in cohorts],tree=tree,
        unresolved_boxes=len(queue)+(1 if reason else 0),host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        scope='Outward frozen-real proof over continuous material and future time, from the end of the analytic startup window to pressure-0.1cm. All nonlinear source/birth histories retained. No late-contact integration, IEEE or full phase admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','reason','seconds','work','interval_boxes','unresolved_boxes')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
