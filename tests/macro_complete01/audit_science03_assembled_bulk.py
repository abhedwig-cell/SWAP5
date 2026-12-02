"""Check already-computed16/24whole-Darcy and boundary quadrature controls."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_assembled_fill import AssembledFill
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_assembled_root import RAW as ROOT
from run_science03 import RECORD,sha

RAW=ROOT.parent/'assembled-bulk';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((SOURCE/(opt+'-result.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,case['anchor_sha256'])
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();old=model.restore(payload)
    root_path=ROOT/(opt+'-16-body12-result.json');tau=json.loads(root_path.read_text())['event']['duration']
    used,tick=model.reference.budget(20000);probe=AssembledFill(model,old,tick);q=probe.geometry(tau)
    A=probe.coefficient_check['coefficients'];J24=tau*(A[0]+q*A[1]+q*q*A[2]);J16=probe.darcy(tau)
    boundary_difference=tau*(probe.coefficient_check['boundary_mean']-probe.B)
    assert abs(J24-J16)<2e-15 and abs(boundary_difference)<2e-15
    assert model.native(old)==payload
    result=dict(optimization=opt,status='WHOLE_DARCY_AND_BOUNDARY_TIME_CONTROLS_PASSED',seconds=time.monotonic()-begin,
        work=used[0],source_native_sha256=sha(SOURCE/(opt+'-final.bin')),root_result_sha256=sha(root_path),
        duration=tau,Darcy_time16_inventory_cm=J16,Darcy_time24_inventory_cm=J24,inventory_difference_cm=J24-J16,
        independent_analytic_boundary_difference_cm=boundary_difference,
        time16=probe.Darcy_coefficients,time24=probe.coefficient_check,host_native_unchanged=True,source_sha256=sha(Path(__file__)),
        scope='These16/24coefficients are both already prepared and charged in each assembled proposal. Separate assessor only reports their numerical difference and compares the boundary rule with its independent analytic log integral. No new work is transferred into the root budget; no formal quadrature or IEEE bound.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds','work','inventory_difference_cm','independent_analytic_boundary_difference_cm')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
