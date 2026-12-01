"""Finite-difference control of the split predictor including moving time cuts."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_split_time_water import SplitTimeWater
from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
from run_science03_split_time_water import RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'split-time-derivative';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    build=json.loads((BUILDS/(opt+'-build.json')).read_text())
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=SplitTimeWater(StableSoil(build,1),cal,case['anchor_sha256'])
    old=model.restore((PREVIOUS/(opt+'-initial.bin')).read_bytes());used,tick=model.reference.budget(20000)
    rows=[]
    for head in (case['info']['root_trace'][0]['head'],case['final']['head']):
        dual=model.basis_derivative(old,.53515625,head,tick);slope=float((dual.lo+dual.hi)/2)
        controls=[]
        for delta in (1e-3,3e-4,1e-4):
            left,_=model.basis(old,.53515625,head-delta,tick);right,_=model.basis(old,.53515625,head+delta,tick)
            finite=(right-left)/(2*delta);error=abs(finite-slope)
            assert error<(2e-10 if delta==1e-3 else 2e-11),(head,delta,finite,slope,error)
            controls.append(dict(delta=delta,finite_difference=finite,absolute_difference=error))
        assert dual.lo>0
        rows.append(dict(head=head,derivative=dual.record(),controls=controls))
    result=dict(optimization=opt,seconds=time.monotonic()-begin,work=used[0],rows=rows,
        source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_split_time_water.py')),
        source_native_sha256=sha(PREVIOUS/(opt+'-initial.bin')),
        scope='Actual split whole-Darcy predictor and moving constitutive time cuts at the same two heads. No independent full-exchange Jacobian, arbitrary branch/global root or production admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],work=used[0],max_fine_difference=max(c['absolute_difference'] for r in rows for c in r['controls'] if c['delta']==1e-4))))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
