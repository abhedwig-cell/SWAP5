"""Selected continuum fill-duration sign bounds from the qualified seventh state.

No saturation step is solved or committed. This distinguishes a physical phase
gate from an absent root and does not inherit the older end-rate cubic proof.
"""
import json
import math
from pathlib import Path
import subprocess
import sys
import time
from science03_split_time_water import SplitTimeWater
from science03_centered_sources import CenteredSources
from science03_native_interval import I,D,decimal
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'fill-event-bounds';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(PREVIOUS/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    assert model.coefficients[8]<old.head<0 and old.theta>.385
    used,tick=model.reference.budget(20000);c=model.coefficients
    deficit=I(.405)-old.theta;need=.95*deficit;a=I(c[40]);ab=I(c[41])
    # Native rational theta(h) throughout the whole selected old->theta_s path.
    average_h=-(1-(ab/(a*deficit))*(1+a*deficit/ab).log())/a
    B=.001*(.5-average_h);P=I(.05)+B;neutral=need/P
    upper=I(.00390625);z0=I(old.macro)/.05
    assert neutral.lo>0 and neutral.hi<upper.lo
    Emax=I(.12)*c[2]
    Emin=Emax*(1-(1-model.reference.seed.calibration['factor'])*(deficit/model.reference.seed.range)**decimal(model.reference.seed.alpha))
    geometry=z0*z0/2-z0*average_h
    Darcy_upper=Emax*geometry;Darcy_lower=Emin*geometry
    # No new wet support at durations<=neutral. Keeping every original source
    # active gives a common-counter upper bound for any clipped old support.
    horizon=math.nextafter(old.time+float(neutral.hi),math.inf)
    sources=CenteredSources(model.reference,old,horizon,tick)
    Tupper=sources.enclosure(model.reference,old.history,I(old.time)+neutral,tick)
    past=model.source_cache
    model.prepare_step(old,horizon,tick);cache=model.source_cache
    Phi=I(0);rows=[]
    for kind,b in [('prefix',b) for b in old.history.anchor.cohorts]+[('future',f) for f in old.history.future]:
        tick();birth_left=b.born(b.left);birth_right=b.born(b.right)
        if kind=='prefix':
            Tb=I(b.reference0)+(b.reference1-b.reference0)*I(b.fraction(b.left))
            denominator=I(b.c0)+I(b.dc)*I(b.first,b.last)
            if denominator.lo<=0:raise ValueError('Prefix physical capacity denominator')
            speed=(I(b.dw)*b.c0-I(b.w0)*b.dc)/((I(b.end)-b.begin)*denominator*denominator)
        else:
            Tb=model.reference.enclosure(old.history,I(birth_left),tick,cache)
            speed=(I(b.right)-b.left)/(I(b.end)-b.begin)
        if birth_right>old.time or birth_left>=old.time:raise ValueError('Old material birth outside represented support')
        age0=I(0) if birth_right==old.time else I(old.time)-birth_right
        age1=I(old.time)-birth_left
        gap=deficit+Tupper-Tb
        maximum_sorption=model.reference.seed.smax*(gap/model.reference.seed.range)**decimal(model.reference.seed.alpha)
        integrated_kernel=I(2)/3*speed*((age1+neutral)**D('1.5')-(age0+neutral)**D('1.5')-age1**D('1.5')+age0**D('1.5'))
        term=model.reference.gamma*maximum_sorption*integrated_kernel
        assert term.lo>=0;Phi+=term
        rows.append(dict(kind=kind,birth=[birth_left,birth_right],speed_upper=str(speed.hi),
            birth_reference=Tb.record(),Phi_time_integral_upper=str(term.hi)))
    earlier_lower=need-neutral*B-neutral*Darcy_upper-Phi
    later_upper=need-upper*B-upper*Darcy_lower
    stock_upper=I(old.macro)-need+P*upper
    assert earlier_lower.lo>0 and later_upper.hi<0 and stock_upper.lo>0 and stock_upper.hi<.05
    assert model.native(old)==payload
    model.source_cache=past
    result=dict(optimization=opt,seconds=time.monotonic()-begin,work=used[0],source_native_sha256=sha(PREVIOUS/(opt+'-final.bin')),
        old_time=old.time,old_head=old.head,old_theta=old.theta,need=need.record(),average_rational_head=average_h.record(),
        boundary_rate=B.record(),neutral_duration=neutral.record(),selected_upper_duration=upper.record(),
        Darcy_average_upper=Darcy_upper.record(),Darcy_average_lower=Darcy_lower.record(),
        held_old_counter_upper=Tupper.record(),Phi_earlier_integral_upper=Phi.record(),old_support_bounds=rows,
        entire_earlier_domain_event_residual_lower=earlier_lower.record(),upper_duration_event_residual_upper=later_upper.record(),
        upper_duration_macro_stock=stock_upper.record(),host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        classification='ROOT_EXISTS_NOT_REACHED_FOR_SELECTED_CONTINUUM_FILL_DURATION_ONLY',
        interpretation='At tau<=neutral, old support can only shrink. max(Phi,D)<=Phi+D, full old support bounds Phi, and z<=zold bounds Darcy. All positive upper integrals increase with tau, so the positive bound at neutral excludes that whole earlier domain. At the selected growing upper duration, max(Phi,D)>=D and z>=zold give a strictly negative residual. Continuity of the integrable max law on the growth interval gives at least one fill-duration root.',
        limitations=['Selected same-state linear-theta/linear-level time-integrated continuum event only; no uniqueness, localized event, discrete-quadrature root or accepted phase state.',
            'Source counter is the retained finite material source rule with outward real bounds; no formal IEEE/libm enclosure claim.',
            'Zero new width at neutral is a limiting contact geometry, not an accepted zero-width FutureMaterial native frame.',
            'No original day66 root or full-field implication; no saturation epoch closure, saturated continuation or desaturation inherited from the older end-rate prototype.'])
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','seconds','work','neutral_duration','entire_earlier_domain_event_residual_lower','upper_duration_event_residual_upper')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
