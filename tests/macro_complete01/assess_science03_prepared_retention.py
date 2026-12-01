"""Bound the next retention seam; no proposal across the closed branch gate."""
import json
import math
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_prepared_history import PreparedHistoryWater
from science03_native_interval import I,V,decimal,Equations
from science03_coupled_path import WorkLimit
from run_science03_prepared_retention_gate import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'prepared-retention-contract';RAW.mkdir(exist_ok=True)
ORIGINAL=Path('C:/Users/Veldh012/SWAP5-work/01a1d419-6607-7c12-b0dc-f8ae427e8330-3bef53d8/macro-complete01-O2/original-worker-reference/build/swap-selected/MOD_MvG_functions.f90')
MANUAL=Path('C:/Users/Veldh012/swap431-contract06-work/sources/full_manual.txt')


def child(opt):
    begin=time.monotonic();native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
    assert sha(ORIGINAL)==native['original_source_sha256']
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    from run_science03_prepared_history import RAW as FORWARD
    anchor_hash=json.loads((FORWARD/(opt+'-result.json')).read_text())['anchor_sha256']
    soil=Soil(native,1);model=PreparedHistoryWater(soil,cal,anchor_hash)
    payload=(PREVIOUS/(opt+'-sixth.bin')).read_bytes();old=model.restore(payload);end=.53515625
    used,tick=model.reference.budget(20000)
    try:model.structure(old,end,tick)
    except WorkLimit as exc:gate=str(exc)
    else:raise AssertionError('Expected native retention seam gate')
    assert gate=='Structural proof reaches native retention seam' and model.native(old)==payload
    c=model.coefficients;eq=Equations(c,old.matrix,old.macro/.05,end-old.time,.33)
    rows=[];heads=sorted(set([math.nextafter(model.dry_head,-math.inf),model.dry_head,
        math.nextafter(model.dry_head,math.inf),math.nextafter(c[8],-math.inf),c[8],math.nextafter(c[8],math.inf)]+
        [model.dry_head+(0-model.dry_head)*i/16 for i in range(16)]))
    for head in heads:
        tick();actual=soil.evaluate(head)
        region='DRY' if head<model.dry_head else ('POLYNOMIAL' if head<c[8] else 'WET')
        theta,k=eq.curves(V(I(head),1),region)
        mid=lambda curve:float((curve.lo+curve.hi)/2)
        errors=[abs(mid(theta.v)-actual[0]),abs(mid(k.v)-actual[1]),abs(mid(theta.d)-actual[2])]
        assert errors[0]<2e-14 and errors[1]<2e-12 and errors[2]<2e-13,(head,actual,errors)
        inverse=None;raw_inverse=None
        if head>=model.dry_head:
            delta=actual[0]-c[1];raw_inverse=delta/(c[41]-c[40]*delta)
            inverse=max(model.dry_head,min(0.,raw_inverse))
            tick();check=soil.evaluate(inverse)
            assert abs(check[0]-actual[0])<2e-14 and abs(inverse-head)<2e-10
        rows.append(dict(head=head,region=region,native=actual,reconstruction_errors=errors,
            raw_rational_inverse_head=raw_inverse,branch_clamped_inverse_head=inverse))
    denominator=I(c[41])-c[40]*(I(model.dry_theta,.405)-.405)
    capacity=I(c[41])/(1+I(c[40])*I(model.dry_head,0))**2
    assert denominator.lo>0 and capacity.lo>0
    # Do not silently assume the native coefficient fit is exactly C1. The
    # original expanded square in b loses significant digits near saturation.
    dry_theta,dry_k=eq.curves(V(I(model.dry_head),1),'DRY')
    wet_theta,wet_k=eq.curves(V(I(model.dry_head),1),'POLYNOMIAL')
    tick();right_theta=soil.evaluate(model.dry_head)[0]
    tick();left_theta=soil.evaluate(math.nextafter(model.dry_head,-math.inf))[0]
    native_jump=right_theta-left_theta
    defect=wet_theta.v-dry_theta.v
    assert defect.hi<0 and abs(native_jump)>2e-14
    h0=I(model.dry_head);difference=dry_theta.v-c[1];C0=dry_theta.d
    stable_a=(difference-C0*h0)/(C0*h0*h0)
    stable_ab=difference*difference/(C0*h0*h0)
    stable_theta=I(c[1])+stable_ab*h0/(1+stable_a*h0)
    stable_capacity=stable_ab/(1+stable_a*h0)**2
    assert stable_theta.lo<=dry_theta.v.hi and stable_theta.hi>=dry_theta.v.lo
    assert stable_capacity.lo<=C0.hi and stable_capacity.hi>=C0.lo
    result=dict(optimization=opt,seconds=time.monotonic()-begin,work=used[0],source_native_sha256=sha(PREVIOUS/(opt+'-sixth.bin')),
        old_time=old.time,old_head=old.head,selected_next_end=end,closed_gate=gate,native_unchanged=True,
        original_source_sha256=sha(ORIGINAL),manual_text_sha256=sha(MANUAL),native_rows=rows,
        rational_inverse_denominator=denominator.record(),rational_capacity=capacity.record(),
        native_one_sided_theta_jump=native_jump,frozen_coefficient_theta_jump=defect.record(),
        stable_equivalent_a=stable_a.record(),stable_equivalent_ab=stable_ab.record(),
        native_a=c[40],native_ab=c[41],stable_theta_at_seam=stable_theta.record(),stable_capacity_at_seam=stable_capacity.record(),
        source_sha256=sha(Path(__file__)),scope='Constitutive reconstruction and next structural refusal only. No full-flux solve across the native seam, no seventh own step or phase admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','seconds','work','old_head','closed_gate')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
