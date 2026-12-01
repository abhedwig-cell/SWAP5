"""Read-only first saturation boundary of the qualified material-wall law.

No saturated continuation or inherited uniqueness certificate is asserted.
"""
from dataclasses import asdict
import json
import math
import sys
from science03_original_soil import Soil
from science03_unified_contact import Model,EventRequired
from science03_coupled_path import WorkLimit
from run_science03_common_contact_reference import SOILS
from run_science03_unified_contact import RAW as PREVIOUS
from run_science03 import RECORD,command

RAW=PREVIOUS.parent/'unified-saturation-boundary'


def child(opt):
    RAW.mkdir(exist_ok=True)
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=Model(soil,calibration,True,True,.001,((2.,.05),),'end_rate')
    old=model.initial();before=model.native(old);work=0;trace=[]
    def tick():
        nonlocal work
        work+=1
        if work>20000:raise WorkLimit('Selected saturation boundary audit work cap')
    # Water inventory alone bounds the h=0 event duration. No head epsilon,
    # no negative water clipping and no continuation of an unsupported phase.
    deficit=.95*soil.theta_s-old.matrix
    flow=.05+.001*.5
    lo=(deficit-old.macro)/flow
    hi=(deficit+old.capacity-old.macro)/flow
    while True:
        try:fl,_,_=model.candidate(old,lo,0.,tick);break
        except WorkLimit:raise
        except EventRequired:
            lo=math.nextafter(lo,hi)
    while True:
        try:fh,_,_=model.candidate(old,hi,0.,tick);break
        except WorkLimit:raise
        except EventRequired:
            hi=math.nextafter(hi,lo)
    assert fl>0>fh
    for iteration in range(64):
        t=(lo+hi)/2;r,state,info=model.candidate(old,t,0.,tick)
        trace.append(dict(time=t,residual=r,macro=state.macro,reference=state.reference))
        if abs(r)<=2e-15 and hi-lo<=1e-12:break
        if r>0:lo=t
        else:hi=t
    else:raise WorkLimit('Selected saturation boundary time bound')
    assert abs(r)<=2e-15 and 0<state.macro<.05
    assert model.native(old)==before
    # Same end-state wall support, actual retained birth theta/T profiles.
    # Diagnose the absorption left limit and the no-sorption Darcy branch
    # separately. Their difference is not a storage deficit or missing water.
    end=state.time;dt=end-old.time;z=state.level;C=state.capacity
    c=state.cohorts
    from science03_common_contact import GAUSS
    phi=0.;native_darcy=0.;common_darcy=0.
    F=.95;geometry=8*1.5/100
    for p in c:
        a=p.born(p.left);b=p.born(p.right)
        low=math.sqrt(max(0.,end-b));high=math.sqrt(max(0.,end-a));half=(high-low)/2
        for node,weight in GAUSS:
            tick();u=low+half*(1+node);born=end-u*u
            f=min(p.last,max(p.first,(born-p.begin)/(p.end-p.begin)))
            x=p.extent(f);dx=half*weight*2*u*p.speed(f)
            Tb=p.reference0+(p.reference1-p.reference0)*f
            Sact=calibration['smax']*((soil.theta_s+state.reference-Tb-soil.theta_s)/model.range)**calibration['alpha']
            ph=.4*math.sqrt(1-C)*Sact/(2*u)
            phi+=dx*ph
            common_darcy+=dx*geometry*F*soil.evaluate(0.)[1]*(z-x)
            native_darcy+=dx*geometry*soil.evaluate(0.)[1]*(z-x)
    assert phi>0 and abs(common_darcy/native_darcy-F)<2e-14
    record=dict(optimization=opt,status='SATURATION_LEFT_BOUNDARY_NUMERICALLY_LOCATED_NOT_COMMITTED',
        old_native_sha256=__import__('hashlib').sha256(before).hexdigest(),
        old=asdict(old),event=asdict(state),left_diagnostics=info,time_trace=trace,
        event_time_bracket=[lo,hi],event_balance_residual=r,work_evaluations=work,work_cap=20000,
        separate_inventories=dict(matrix=state.matrix-old.matrix-info['integrated_boundary']-info['integrated_exchange'],
            macro=state.macro-old.macro-dt*.05+info['integrated_exchange']),
        absorption_left_rate=phi,unsaturated_darcy_limit=common_darcy,
        source_saturated_darcy_conductance_limit=native_darcy,
        conductance_ratio=common_darcy/native_darcy,
        native_saturation_samples=[dict(head=h,theta=soil.evaluate(h)[0],k=soil.evaluate(h)[1],capacity=soil.evaluate(h)[2])
            for h in (-10.,-1.,-1e-8,0.,1e-8)],
        accepted_native_unchanged=True,production_changed=False,
        scope='Original-layer1 material-wall process control with continued R=.05 until2days. One h=0 left-boundary solve using the same unsaturated law. Not an original profile checkpoint, causal first-event proof, saturated continuation or global root count.',
        inference='At theta_s the pre-existing common-reference Philip contribution need not vanish. Saturation must be a located storage/pressure phase event, not an unqualified smooth continuation or an arbitrary flux interpolation. Also the literal SOILWATER/ABSORPTION and MACROINI/SATFLOW Darcy bases differ by fixed FrArMtrx; the original h_enpr gate already prevents interpreting this coefficient comparison as an actual literal h=0 flux jump.')
    (RAW/(opt+'.json')).write_text(json.dumps(record,indent=2)+'\n')
    (RAW/(opt+'-old.bin')).write_bytes(before)
    print(json.dumps({k:record[k] for k in ('optimization','event_time_bracket','event_balance_residual','absorption_left_rate','conductance_ratio','work_evaluations')}))


if __name__=='__main__':
    opt=sys.argv[1]
    if opt=='child':child(sys.argv[2])
    else:
        RAW.mkdir(exist_ok=True)
        row=command([sys.executable,'-B',__file__,'child',opt],RECORD.parents[1],20)
        (RAW/(opt+'-route.json')).write_text(json.dumps(row,indent=2)+'\n')
        print(json.dumps(row));assert row['returncode']==0
